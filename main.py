"""Main entry point for annotation analysis."""

import argparse
import json
import sys
from pathlib import Path
from src.analyzer import AnnotationAnalyzer


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Analyze annotation conflicts and suggest resolved labels"
    )
    parser.add_argument(
        "input_file",
        help="Path to input JSONL file with annotations"
    )
    parser.add_argument(
        "-o", "--output",
        help="Path to save output JSONL with analysis",
        default="output/analyzed_annotations.jsonl"
    )
    parser.add_argument(
        "-r", "--report",
        help="Path to save detailed conflict report",
        default="output/conflict_report.json"
    )
    parser.add_argument(
        "-l", "--resolved",
        help="Path to save resolved labels",
        default="output/resolved_labels.jsonl"
    )
    parser.add_argument(
        "-s", "--summary",
        help="Path to save conflict summary",
        default="output/conflict_summary.json"
    )
    
    args = parser.parse_args()
    
    # Verify input file exists
    if not Path(args.input_file).exists():
        print(f"Error: Input file not found: {args.input_file}")
        sys.exit(1)
    
    print(f"📊 Analyzing annotations from: {args.input_file}")
    
    try:
        # Run analysis
        analyzer = AnnotationAnalyzer()
        results = analyzer.analyze_file(args.input_file, args.output)
        
        # Save additional outputs
        analyzer.export_conflict_analysis_report(args.report)
        analyzer.export_resolved_labels(args.resolved)
        
        # Save summary
        summary = analyzer.get_conflict_summary()
        Path(args.summary).parent.mkdir(parents=True, exist_ok=True)
        with open(args.summary, "w") as f:
            json.dump(summary, f, indent=2)
        
        # Print results
        print(f"\n✅ Analysis complete!")
        print(f"📁 Output files created:")
        print(f"   - Full analysis: {args.output}")
        print(f"   - Conflict report: {args.report}")
        print(f"   - Resolved labels: {args.resolved}")
        print(f"   - Summary: {args.summary}")
        print(f"\n📈 Conflict Summary:")
        print(f"   Total samples: {summary['total_samples']}")
        print(f"   Conflict samples: {summary['conflict_samples']} ({summary['conflict_percentage']}%)")
        print(f"   Conflict types: {summary['conflict_types']}")
        
        return 0
        
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
