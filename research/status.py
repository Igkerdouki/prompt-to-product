"""
Project status overview.

Summarizes:
- Benchmark results
- Quality scores over time
- Improvement trends
"""

import json
from pathlib import Path
from datetime import datetime


def get_all_experiments():
    """Load all experiment results."""
    experiments_dir = Path(__file__).parent / "experiments"

    benchmarks = []
    evaluations = []

    for f in experiments_dir.glob("benchmark_*.json"):
        with open(f) as file:
            data = json.load(file)
            data["filename"] = f.name
            benchmarks.append(data)

    for f in experiments_dir.glob("evaluation_*.json"):
        with open(f) as file:
            data = json.load(file)
            data["filename"] = f.name
            evaluations.append(data)

    return benchmarks, evaluations


def print_status():
    """Print current project status."""
    benchmarks, evaluations = get_all_experiments()

    print("\n" + "="*60)
    print("PromptToProduct - Project Status")
    print("="*60)

    print(f"\nBenchmarks run: {len(benchmarks)}")
    print(f"Evaluations completed: {len(evaluations)}")

    if benchmarks:
        print("\n--- Recent Benchmarks ---")
        for b in sorted(benchmarks, key=lambda x: x.get("timestamp", ""), reverse=True)[:3]:
            successful = sum(1 for r in b["results"] if r["status"] == "success")
            total = len(b["results"])
            print(f"  {b['category']}: {successful}/{total} successful ({b['filename']})")

    if evaluations:
        print("\n--- Quality Scores Over Time ---")
        for e in sorted(evaluations, key=lambda x: x.get("timestamp", ""), reverse=True)[:5]:
            if "summary" in e:
                print(f"  {e['category']}: {e['summary']['average_score']}/10 avg")

        # Show improvement trend
        if len(evaluations) >= 2:
            scores = [e["summary"]["average_score"] for e in evaluations if "summary" in e]
            if len(scores) >= 2:
                trend = scores[-1] - scores[0]
                trend_icon = "↑" if trend > 0 else "↓" if trend < 0 else "→"
                print(f"\nTrend: {trend_icon} {abs(trend):.1f} points")

    print("\n--- Next Steps ---")
    if not benchmarks:
        print("  1. Get Meshy API key")
        print("  2. Run: python research/benchmark.py basic")
    elif not evaluations:
        print("  1. Run: python research/evaluate_quality.py")
        print("  2. Score the generated models")
    else:
        print("  1. Review lowest-scoring prompts")
        print("  2. Improve prompts in prompt_templates.json")
        print("  3. Re-run benchmark with 'detailed' category")

    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    print_status()
