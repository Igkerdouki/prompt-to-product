"""
Benchmark script for PromptToProduct.

Tests multiple prompts and logs:
- Generation time
- Success rate
- Quality scores (manual)
- Model download URLs

Similar to WildSafe evaluation loop - iterate and improve prompts.
"""

import os
import json
import time
import httpx
from datetime import datetime
from pathlib import Path

API_URL = "http://localhost:8001"

# Test prompts - start simple, iterate to improve
TEST_PROMPTS = {
    "basic": [
        "a phone stand",
        "a coffee mug",
        "a keychain",
        "a pen holder",
        "a coaster",
    ],
    "detailed": [
        "a minimalist phone stand with cable slot, 70 degree angle, solid base",
        "a coffee mug with ergonomic handle, 350ml capacity",
        "a keychain shaped like a guitar pick",
        "a hexagonal pen holder with 6 slots",
        "a coaster with geometric pattern, 10cm diameter",
    ],
    "manufacturing_optimized": [
        "a 3D printable phone stand, no overhangs, flat base, minimalist design",
        "a 3D printable mug, thick walls for strength, simple handle geometry",
        "a 3D printable keychain, flat design, hole for ring attachment",
        "a 3D printable pen holder, cylindrical shape, stable base",
        "a 3D printable coaster, circular with raised edges",
    ]
}


def generate_and_wait(prompt: str, style: str = "realistic", timeout: int = 300) -> dict:
    """Generate a 3D model and wait for completion."""
    start_time = time.time()

    # Start generation
    response = httpx.post(
        f"{API_URL}/generate",
        json={"prompt": prompt, "art_style": style},
        timeout=30.0
    )

    if response.status_code != 200:
        return {
            "prompt": prompt,
            "status": "failed",
            "error": response.text,
            "time_seconds": 0
        }

    task_id = response.json()["task_id"]

    # Poll for completion
    while time.time() - start_time < timeout:
        status_response = httpx.get(f"{API_URL}/status/{task_id}", timeout=30.0)
        data = status_response.json()

        if data["status"] == "SUCCEEDED":
            return {
                "prompt": prompt,
                "task_id": task_id,
                "status": "success",
                "model_url": data.get("model_url"),
                "thumbnail_url": data.get("thumbnail_url"),
                "time_seconds": round(time.time() - start_time, 2)
            }
        elif data["status"] == "FAILED":
            return {
                "prompt": prompt,
                "task_id": task_id,
                "status": "failed",
                "error": "Generation failed",
                "time_seconds": round(time.time() - start_time, 2)
            }

        time.sleep(5)

    return {
        "prompt": prompt,
        "task_id": task_id,
        "status": "timeout",
        "time_seconds": timeout
    }


def run_benchmark(prompt_category: str = "basic"):
    """Run benchmark for a category of prompts."""
    prompts = TEST_PROMPTS.get(prompt_category, TEST_PROMPTS["basic"])

    results = {
        "category": prompt_category,
        "timestamp": datetime.now().isoformat(),
        "results": []
    }

    print(f"\n{'='*60}")
    print(f"Running benchmark: {prompt_category}")
    print(f"{'='*60}\n")

    for i, prompt in enumerate(prompts):
        print(f"[{i+1}/{len(prompts)}] Testing: {prompt[:50]}...")
        result = generate_and_wait(prompt)
        results["results"].append(result)

        status_icon = "✓" if result["status"] == "success" else "✗"
        print(f"  {status_icon} {result['status']} in {result['time_seconds']}s")

        if result["status"] == "success" and result.get("model_url"):
            print(f"  → Model: {result['model_url'][:60]}...")

    # Summary
    successful = sum(1 for r in results["results"] if r["status"] == "success")
    avg_time = sum(r["time_seconds"] for r in results["results"]) / len(results["results"])

    print(f"\n{'='*60}")
    print(f"Results: {successful}/{len(prompts)} successful")
    print(f"Average time: {avg_time:.1f}s")
    print(f"{'='*60}\n")

    # Save results
    output_dir = Path(__file__).parent / "experiments"
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"benchmark_{prompt_category}_{timestamp}.json"

    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)

    print(f"Results saved to: {output_file}")
    return results


if __name__ == "__main__":
    import sys

    category = sys.argv[1] if len(sys.argv) > 1 else "basic"

    if category not in TEST_PROMPTS:
        print(f"Available categories: {list(TEST_PROMPTS.keys())}")
        sys.exit(1)

    run_benchmark(category)
