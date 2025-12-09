import argparse
import json
from src.processor import load_jsonl, extract_conflicts
from src.reasoner import Reasoner


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()

    samples = load_jsonl(args.input)
    reasoner = Reasoner()
    conflicts = extract_conflicts(samples, reasoner)

    with open(args.output, 'w', encoding='utf-8') as f:
        for c in conflicts:
            f.write(json.dumps(c, ensure_ascii=False) + '\n')

    print(f'Found {len(conflicts)} conflict samples. Output written to {args.output}')


if __name__ == '__main__':
    main()
