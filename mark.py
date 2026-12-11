"""Offline math tools and a loopback-only model evaluation client for Mark-AI."""
import argparse
import hashlib
import http.client
import json
import math
from pathlib import Path
import subprocess
import sys

from media_models import FORMATS, generate
import time


def modexp(base, exponent, modulus):
    if exponent < 0 or modulus < 2:
        raise ValueError("Use a nonnegative exponent and a modulus of at least 2.")
    if max(n.bit_length() for n in (base, exponent, modulus)) > 4096:
        raise ValueError("Operands must fit in 4096 bits.")
    return str(pow(base, exponent, modulus))


def double_point(p, a, b, x, y):
    if not 3 < p <= 65535 or any(p % d == 0 for d in range(2, math.isqrt(p) + 1)):
        raise ValueError("Use a prime field between 5 and 65535 for this teaching tool.")
    if (4 * pow(a, 3, p) + 27 * pow(b, 2, p)) % p == 0:
        raise ValueError("The curve is singular.")
    if (y*y - x**3 - a*x - b) % p:
        raise ValueError("The point is outside the curve.")
    if y % p == 0:
        return "Vertical tangent. 2P is the point at infinity."
    slope = (3*x*x + a) * pow(2*y, -1, p) % p
    u = (slope*slope - 2*x) % p
    v = (slope*(x-u) - y) % p
    return f"Slope = {slope}. 2P = ({u}, {v})."


def hkdf_blocks(algorithm, length):
    size = hashlib.new(algorithm).digest_size
    if not 0 <= length <= 255 * size:
        raise ValueError("Length exceeds the HKDF range for this hash.")
    if length == 0:
        return "0 blocks. No output bytes."
    blocks = (length + size - 1) // size
    unit = "block" if blocks == 1 else "blocks"
    return f"{blocks} {unit}, including {length - (blocks - 1)*size} bytes from the final block."


def ask(port, model, question, mode, *, benchmark=False):
    if not question.strip() or len(question.encode()) > 8192:
        raise ValueError("Enter a question between 1 and 8192 bytes.")
    instructions = ("Answer in US English. Give only the final result. For modular powers, "
                    "give the decimal integer. For point doubling, use 'Slope = S. 2P = (X, Y).'. "
                    "For HKDF, use 'N blocks, including B bytes from the final block.'")
    if not benchmark:
        instructions = ("Answer the math question in US English. Give the result and a concise "
                        "method the user can use to check it.")
    if mode != "default":
        instructions += " " + {"on": "/think", "off": "/no_think"}[mode]
    payload = {"model": model, "messages": [{"role": "system", "content": instructions},
                                            {"role": "user", "content": question}],
               "max_tokens": 2048, "stream": False}
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        connection.request("POST", "/v1/chat/completions", json.dumps(payload),
                           {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"Local inference server returned HTTP {response.status}.")
        body = response.read(131073)
        if len(body) > 131072:
            raise ValueError("Model response exceeds 128 KiB.")
        try:
            choice = json.loads(body)["choices"][0]
            answer = choice["message"]["content"]
            if not isinstance(answer, str) or choice.get("finish_reason") != "stop":
                raise ValueError("Incomplete model response.")
            final = answer.rsplit("</think>", 1)[-1].strip()
            if not final or "<think>" in final:
                raise ValueError("Model did not provide a final answer.")
            return final
        except (KeyError, IndexError, TypeError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError("Invalid local inference response.") from exc
    finally:
        connection.close()


def score(case, port, model, mode):
    start = time.monotonic()
    answer = ask(port, model, case["input"], mode, benchmark=True)
    return {"case": case["id"], "model": model, "mode": mode,
            "exact_match": answer == case["expected"],
            "seconds": round(time.monotonic() - start, 3)}


def read_cases(suite):
    path = Path(__file__).resolve().parent / "evaluation" / suite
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
    media = commands.add_parser("generate", help="Generate a local media sample.")
    media.add_argument("name", type=str.lower, choices=sorted(FORMATS))
    media.add_argument("output")
    media.add_argument("--seed", type=int, default=0)
    bench = commands.add_parser("evaluate", help="Score a local model on exact output format.")
    chat = commands.add_parser("ask", help="Ask a local model a math question.")
    chat.add_argument("question")
    for command in (chat, bench):
        command.add_argument("--model", required=True)
        command.add_argument("--port", type=int, default=8000)
        command.add_argument("--mode", choices=("default", "on", "off"), default="default")
    bench.add_argument("--suite", choices=("cryptography.jsonl", "heldout.jsonl"), default="cryptography.jsonl")
    paired = commands.add_parser("compare", help="Compare two local model configurations on development cases.")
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
        if args.operation == "compare":
            if not all(1 <= port <= 65535 for port in (args.baseline_port, args.candidate_port)):
                raise ValueError("Invalid port.")
            return compare(args)
        if args.operation in ("ask", "evaluate"):
            if not 1 <= args.port <= 65535:
                raise ValueError("Invalid port.")
            if args.operation == "evaluate":
                return evaluate(args)
            answer = ask(args.port, args.model, args.question, args.mode)
            print("Model answer (unverified):")
            print("".join(c for c in answer if c.isprintable() or c == "\n"))
            return 0
        if args.operation == "modexp":
            result = modexp(args.base, args.exponent, args.modulus)
        elif args.operation == "double":
            result = double_point(args.p, args.a, args.b, args.x, args.y)
        else:
            result = hkdf_blocks(args.algorithm, args.length)
        print(result)
        return 0
    except (ValueError, OSError, subprocess.SubprocessError, http.client.HTTPException) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
