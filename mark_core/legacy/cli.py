"""Offline math tools and historical media fixtures for Mark-AI."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from .media import FORMATS, generate
from ..science.exact_math import modexp, double_point, hkdf_blocks
import time


def ask(port, model, question, mode, *, benchmark=False):
    """Keep the historical interface for mocked regression tests only."""
    raise ValueError("Legacy external inference is disabled. Mark-AI requires its own weights.")


def score(case, port, model, mode):
    start = time.monotonic()
    answer = ask(port, model, case["input"], mode, benchmark=True)
    return {"case": case["id"], "model": model, "mode": mode,
            "exact_match": answer == case["expected"],
            "seconds": round(time.monotonic() - start, 3)}


def read_cases(suite):
    path = Path(__file__).resolve().parents[2] / "evaluation" / suite
    for line in path.read_text(encoding="utf-8").splitlines():
        yield json.loads(line)


def evaluate(args):
    failures = 0
    for case in read_cases(args.suite):
        result = score(case, args.port, args.model, args.mode)
        failures += int(not result["exact_match"])
        print(json.dumps(result))
    return int(failures > 0)


def compare(args):
    """Run paired development cases and flag every loss, even if total accuracy rises."""
    counts = dict(gained=0, regressed=0, both_passed=0, both_failed=0)
    for case in read_cases("cryptography.jsonl"):
        baseline = score(case, args.baseline_port, args.baseline, args.baseline_mode)
        candidate = score(case, args.candidate_port, args.candidate, args.candidate_mode)
        outcomes = {(True, True): "both_passed", (True, False): "regressed",
                    (False, True): "gained", (False, False): "both_failed"}
        outcome = outcomes[baseline["exact_match"], candidate["exact_match"]]
        counts[outcome] += 1
        print(json.dumps({"case": case["id"], "baseline": baseline,
                          "candidate": candidate, "outcome": outcome}))
    print(json.dumps({"summary": counts}))
    return int(counts["regressed"] > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    def math_commands(group):
        power = group.add_parser("modexp", help="Compute a modular power.")
        curve = group.add_parser("double", help="Double a point on a short Weierstrass curve.")
        for command, names in ((power, ("base", "exponent", "modulus")), (curve, ("p", "a", "b", "x", "y"))):
            for name in names:
                command.add_argument(name, type=int)
        hkdf = group.add_parser("hkdf", help="Count expansion blocks for a requested byte length.")
        hkdf.add_argument("algorithm", choices=("sha256", "sha384"))
        hkdf.add_argument("length", type=int)

    math_commands(commands)
    isaac = commands.add_parser("isaac", help="Run Isaac's exact math tools.")
    math_commands(isaac.add_subparsers(dest="math_operation", required=True))
    media = commands.add_parser("generate", help="Generate a historical procedural media fixture (not a Cats Model).")
    media.add_argument("name", type=str.lower, choices=sorted(FORMATS))
    media.add_argument("output")
    media.add_argument("--seed", type=int, default=0)
    bench = commands.add_parser("evaluate", help="Disabled historical inference command.")
    chat = commands.add_parser("ask", help="Disabled historical inference command.")
    chat.add_argument("question")
    for command in (chat, bench):
        command.add_argument("--model", required=True)
        command.add_argument("--port", type=int, default=8000)
        command.add_argument("--mode", choices=("default", "on", "off"), default="default")
    bench.add_argument("--suite", choices=("cryptography.jsonl", "heldout.jsonl"), default="cryptography.jsonl")
    paired = commands.add_parser("compare", help="Disabled historical inference command.")
    for role in ("baseline", "candidate"):
        paired.add_argument(f"--{role}", required=True, metavar="MODEL")
        paired.add_argument(f"--{role}-port", type=int, default=8000)
        paired.add_argument(f"--{role}-mode", choices=("default", "on", "off"), default="default")
    args = parser.parse_args()
    try:
        if args.operation == "generate":
            generate(args.name, args.output, args.seed)
            print(args.output)
            return 0
        if args.operation == "isaac":
            args.operation = args.math_operation
        if args.operation in ("compare", "ask", "evaluate"):
            raise ValueError("Legacy external inference is disabled. Mark-AI requires its own weights.")
        if args.operation == "modexp":
            result = modexp(args.base, args.exponent, args.modulus)
        elif args.operation == "double":
            result = double_point(args.p, args.a, args.b, args.x, args.y)
        else:
            result = hkdf_blocks(args.algorithm, args.length)
        print(result)
        return 0
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
