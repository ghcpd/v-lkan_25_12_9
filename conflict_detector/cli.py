import argparse
from .detector import load_jsonl, detect_conflicts
import json


def main():
    parser = argparse.ArgumentParser(description="Detect annotation conflicts in a JSONL dataset")
    parser.add_argument("input", help="input JSONL file")
    parser.add_argument("output", help="output JSONL file for results")
    args = parser.parse_args()

    samples = load_jsonl(args.input)
    results = detect_conflicts(samples)
    with open(args.output, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(results)} results to {args.output}")


if __name__ == "__main__":
    main()
