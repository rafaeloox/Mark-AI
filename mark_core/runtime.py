"""Trusted, in-process laboratory harness; not a public inference API."""
from dataclasses import dataclass
import math
import json
import os
from functools import partial
import sys
from pathlib import Path
from time import perf_counter_ns
from types import MappingProxyType

from .cognition.intent import Evidence, Gate, Intent, assess, assess_delivery
from .compute.backend import CPUBackend, BudgetExceeded, WorkStats
from .contracts import Audience, Effort, Principal, Request, authorize
from .security.control import StopSupervisor
from .neural.decoder import DecoderConfig, SyntheticDecoder
from .neural.incremental import IncrementalDecoder
from .neural.sampling import SamplingConfig, TokenResult, generate_tokens, validate_prompt
from .neural.worker import decode_object
from .security.operator import require_operator
from .security.persistent import PersistentStopSupervisor
from .security.process import ProcessSupervisor
from .neural.tokenizer import ByteTokenizer

# Temporary CPU-lab caps, not semantic reasoning quality or production quotas.
LIMITS = MappingProxyType({Effort.LOW: (32, 100_000), Effort.MEDIUM: (48, 1_000_000),
                           Effort.HIGH: (64, 32_000_000)})


@dataclass(frozen=True)
class Inspection:
    logits: list
    work: WorkStats
    elapsed_ns: int
    input_tokens: int
    output_values: int
    logical_output_bytes: int
    energy_joules: float | None = None


@dataclass(frozen=True)
class VerifiedInspection:
    gate: Gate
    inspection: Inspection | None = None


class DevelopmentRuntime:
    def __init__(self, decoder: SyntheticDecoder, supervisor: StopSupervisor):
        self._decoder = decoder
        self._supervisor = supervisor

    def inspect_logits(self, principal: Principal, request: Request, ids, *, task_id: str):
        return self.inspect_profile(principal, request, ids, task_id=task_id).logits

    def inspect_profile(self, principal: Principal, request: Request, ids, *, task_id: str,
                        last_only: bool = False, incremental: bool = False):
        self._authorize(principal, request)
        token = self._supervisor.admit(task_id)
        try:
            token.checkpoint()
            max_tokens, max_work = LIMITS[request.effort]
            if isinstance(ids, (list, tuple)) and len(ids) > max_tokens:
                raise BudgetExceeded("Input token budget exceeded.")
            backend = CPUBackend(max_work)
            start = perf_counter_ns()
            if type(incremental) is not bool or type(last_only) is not bool:
                raise ValueError("Invalid inference mode.")
            if incremental:
                if not isinstance(ids, (list, tuple)) or not 1 <= len(ids) <= self._decoder.config.context:
                    raise ValueError("Invalid token sequence.")
                session = IncrementalDecoder(self._decoder, backend=backend, token=token)
                try:
                    result = []
                    for i, token_id in enumerate(ids):
                        row = session.step(token_id, output=not last_only or i == len(ids)-1)
                        if row is not None:
                            result.append(row)
                finally:
                    session.close()
            else:
                result = self._decoder.forward(ids, token=token, backend=backend, last_only=last_only)
            elapsed = perf_counter_ns() - start
            values = sum(map(len, result))
            token.checkpoint()
            return Inspection(result, backend.stats(), elapsed, len(ids), values, values*8)
        finally:
            self._supervisor.stop_task(task_id)

    @staticmethod
    def _authorize(principal, request):
        decision = authorize(principal, request)
        if not decision.allowed:
            raise PermissionError(decision.reason)
        if (principal.audience is not Audience.INTERNAL or principal.laboratory is not True
                or request.model != "Neko" or request.capability != "general"):
            raise PermissionError("Synthetic decoder is restricted to the internal laboratory.")

    def sample_tokens(self, principal, request, ids, *, task_id, max_new_tokens, config=SamplingConfig()):
        self._authorize(principal, request)
        token = self._supervisor.admit(task_id)
        try:
            token.checkpoint()
            max_tokens, max_work = LIMITS[request.effort]
            if (not isinstance(ids, (list, tuple)) or type(max_new_tokens) is not int
                    or max_new_tokens < 1):
                raise ValueError("Invalid generation request.")
            if len(ids)+max_new_tokens > max_tokens:
                raise BudgetExceeded("Combined token budget exceeded.")
            return generate_tokens(self._decoder, ids, max_new_tokens=max_new_tokens,
                                   config=config, backend=CPUBackend(max_work), token=token)
        finally:
            self._supervisor.stop_task(task_id)

    def inspect_verified(self, principal, request, ids, *, task_id, intent: Intent,
                         last_only=False, incremental=False):
        """Guarded structured lab entry point; not a semantic or public API."""
        self._authorize(principal, request)
        gate = assess(intent)
        if gate is not Gate.READY:
            return VerifiedInspection(gate)
        result = self.inspect_profile(principal, request, ids, task_id=task_id,
                                      last_only=last_only, incremental=incremental)
        expected = 1 if last_only else len(ids)
        rows = result.logits
        shape = (isinstance(rows, (list, tuple)) and len(rows) == expected
                 and all(isinstance(row, (list, tuple)) and len(row) == ByteTokenizer.vocab_size
                         for row in rows))
        finite = shape and all(type(v) in (int, float) and -1e6 <= v <= 1e6 and math.isfinite(v)
                               for row in rows for v in row)
        checks = {"shape": Evidence.PASS if shape else Evidence.FAIL,
                  "finite": Evidence.PASS if finite else Evidence.FAIL}
        gate = assess_delivery(("shape", "finite"), checks)
        return VerifiedInspection(gate, result if gate is Gate.DELIVER else None)


@dataclass(frozen=True)
class VerifiedTokens:
    gate: Gate
    result: TokenResult | None = None


class SupervisedRuntime:
    """Trusted synthetic sampling entry point; no caller-selected executable."""
    def __init__(self, controller: PersistentStopSupervisor, *, operator_socket, operator_uid):
        if sys.platform != "linux":
            raise NotImplementedError("Supervised neural worker currently requires Linux.")
        root = str(Path(__file__).resolve().parents[1])
        bootstrap = ("import sys; sys.path.insert(0, sys.argv[1]); "
                     "from mark_core.security.limits import bind_worker_lifetime; "
                     "bind_worker_lifetime(int(sys.argv[2])); "
                     "from mark_core.neural.worker import main; main()")
        liveness = partial(require_operator, Path(operator_socket).absolute(),
                           server_uid=operator_uid, epoch=controller.epoch)
        self._runner = ProcessSupervisor(controller, (sys.executable, "-I", "-S", "-B", "-c", bootstrap, root, str(os.getpid())),
                                         timeout=5.0, max_bytes=4096, clean_environment=True, cwd=root, liveness=liveness)

    def sample_verified(self, principal, request, ids, *, task_id, intent: Intent,
                        max_new_tokens, config=SamplingConfig()):
        DevelopmentRuntime._authorize(principal, request)
        gate = assess(intent)
        if gate is not Gate.READY:
            return VerifiedTokens(gate)
        if not isinstance(ids, (list, tuple)) or not 1 <= len(ids) <= 32:
            raise ValueError("Invalid bounded prompt.")
        ids = tuple(ids)
        if not isinstance(config, SamplingConfig):
            raise ValueError("Invalid sampling configuration.")
        max_tokens, work = LIMITS[request.effort]
        validate_prompt(ids, max_new_tokens, context=DecoderConfig().context)
        if len(ids)+max_new_tokens > max_tokens:
            raise BudgetExceeded("Combined token budget exceeded.")
        payload = json.dumps({"version": 1, "ids": ids, "max_new_tokens": max_new_tokens,
                              "temperature": config.temperature, "top_k": config.top_k,
                              "seed": config.seed, "work": work}, separators=(",", ":")).encode()
        result = None

        def verify(raw):
            nonlocal result
            try:
                obj = decode_object(raw, ("version", "token_ids", "stop_reason"))
            except (ValueError, RecursionError):
                return False
            values, reason = obj["token_ids"], obj["stop_reason"]
            valid = (type(obj["version"]) is int and obj["version"] == 1
                     and type(values) is list and 1 <= len(values) <= max_new_tokens
                     and all(type(i) is int and (0 <= i < 256 or i == ByteTokenizer.EOS) for i in values)
                     and ByteTokenizer.EOS not in values[:-1]
                     and ((reason == "eos" and values[-1] == ByteTokenizer.EOS)
                          or (reason == "limit" and len(values) == max_new_tokens
                              and values[-1] != ByteTokenizer.EOS)))
            gate = assess_delivery(("token_sequence",), {"token_sequence": Evidence.PASS if valid else Evidence.FAIL})
            if gate is Gate.DELIVER:
                result = TokenResult(tuple(values), reason)
                return True
            return False

        self._runner.run(task_id, verify=verify, input_data=payload)
        return VerifiedTokens(Gate.DELIVER, result)
