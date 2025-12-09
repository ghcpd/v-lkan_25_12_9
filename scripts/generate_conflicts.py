import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from conflict_detector.cli import main

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()
    # emulate CLI invocation
    main_args = [args.input, args.output]
    # Set sys.argv for the module
    sys.argv = [sys.argv[0]] + main_args
    main()
