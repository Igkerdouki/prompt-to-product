"""
Manual quality evaluation script.

After running benchmark.py, use this to score the outputs.
Tracks scores over iterations to measure improvement.
"""

import json
from pathlib import Path
from datetime import datetime


def load_latest_benchmark(category: str = "basic") -> dict:
    """Load the most recent benchmark results."""
    experiments_dir = Path(__file__).parent / "experiments"

    files = list(experiments_dir.glob(f"benchmark_{category}_*.json"))
    if not files:
        print(f"No benchmark results found for category: {category}")
        return None

    latest = max(files, key=lambda f: f.stat().st_mtime)

    with open(latest) as f:
        return json.load(f)


def score_results(results: dict) -> dict:
    """Interactively score each generated model."""
    scored_results = results.copy()
    scored_results["scores"] = []

    print("\n" + "="*60)
    print("Quality Evaluation")
    print("Score each model 1-10 (or 's' to skip)")
    print("="*60 + "\n")

    for i, result in enumerate(results["results"]):
        if result["status"] != "success":
            print(f"[{i+1}] SKIPPED (generation failed)")
            continue

        print(f"\n[{i+1}] Prompt: {result['prompt']}")
        if result.get("model_url"):
            print(f"    Model URL: {result['model_url']}")
        if result.get("thumbnail_url"):
            print(f"    Thumbnail: {result['thumbnail_url']}")

        print("\nCriteria:")
        print("  - Does it match the prompt? (accuracy)")
        print("  - Is the geometry clean? (quality)")
        print("  - Is it 3D printable? (manufacturability)")

        while True:
            score_input = input("\nScore (1-10, s=skip): ").strip().lower()

            if score_input == 's':
                scored_results["scores"].append({
                    "prompt": result["prompt"],
                    "skipped": True
                })
                break

            try:
                score = int(score_input)
                if 1 <= score <= 10:
                    notes = input("Notes (optional): ").strip()
                    scored_results["scores"].append({
                        "prompt": result["prompt"],
                        "score": score,
                        "notes": notes,
                        "printable": input("Printable? (y/n): ").lower() == 'y'
                    })
                    break
                else:
                    print("Please enter 1-10")
            except ValueError:
                print("Invalid input")

    # Summary
    valid_scores = [s["score"] for s in scored_results["scores"] if "score" in s]
    if valid_scores:
        avg_score = sum(valid_scores) / len(valid_scores)
        printable_count = sum(1 for s in scored_results["scores"] if s.get("printable"))

        print("\n" + "="*60)
        print(f"Average Quality Score: {avg_score:.1f}/10")
        print(f"Printable: {printable_count}/{len(valid_scores)}")
        print("="*60)

        scored_results["summary"] = {
            "average_score": round(avg_score, 2),
            "printable_ratio": f"{printable_count}/{len(valid_scores)}",
            "evaluated_at": datetime.now().isoformat()
        }

    # Save
    output_dir = Path(__file__).parent / "experiments"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"evaluation_{results['category']}_{timestamp}.json"

    with open(output_file, "w") as f:
        json.dump(scored_results, f, indent=2)

    print(f"\nEvaluation saved to: {output_file}")
    return scored_results


if __name__ == "__main__":
    import sys

    category = sys.argv[1] if len(sys.argv) > 1 else "basic"
    results = load_latest_benchmark(category)

    if results:
        score_results(results)
