"""Trusted, in-process laboratory harness; not a public inference API."""
from .contracts import Audience, Principal, Request, authorize
from .control import StopSupervisor
from .decoder import SyntheticDecoder


class DevelopmentRuntime:
    def __init__(self, decoder: SyntheticDecoder, supervisor: StopSupervisor):
        self._decoder = decoder
        self._supervisor = supervisor

    def inspect_logits(self, principal: Principal, request: Request, ids, *, task_id: str):
        decision = authorize(principal, request)
        if not decision.allowed:
            raise PermissionError(decision.reason)
        if (principal.audience is not Audience.INTERNAL or principal.laboratory is not True
                or request.model != "Neko" or request.capability != "general"):
            raise PermissionError("Synthetic decoder is restricted to the internal laboratory.")
        token = self._supervisor.admit(task_id)
        try:
            result = self._decoder.forward(ids, token=token)
            token.checkpoint()
            return result
        finally:
            self._supervisor.stop_task(task_id)
