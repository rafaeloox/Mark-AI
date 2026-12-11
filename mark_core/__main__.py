"""Inspect the offline foundation without starting inference or training."""
import argparse
import json
from .contracts import MODELS
from .neural.tokenizer import ByteTokenizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("models")
    encode = commands.add_parser("tokenize")
    encode.add_argument("text")
    args = parser.parse_args()
    if args.command == "models":
        print(json.dumps([{"name": m.name, "specialty": m.specialty,
                           "individual": m.individual, "max_effort": m.max_effort.name,
                           "status": "untrained"} for m in MODELS.values()], indent=2))
    else:
        try:
            print(json.dumps(ByteTokenizer().encode(args.text)))
        except (ValueError, UnicodeError) as exc:
            parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
