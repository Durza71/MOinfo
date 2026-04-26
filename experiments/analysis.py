import json
import math
import argparse
from collections import defaultdict

def compute_stats(values):
    n = len(values)
    if n == 0:
        return 0, 0

    mean = sum(values) / n
    variance = sum((x - mean) ** 2 for x in values) / n
    std_dev = math.sqrt(variance)

    return mean, std_dev


def analyze_jaeger_file(file_path):
    with open(file_path, "r") as f:
        data = json.load(f)

    traces = data.get("data", [])
    operation_durations = defaultdict(list)

    for trace in traces:
        spans = trace.get("spans", [])

        for span in spans:
            operation = span.get("operationName", "unknown")
            duration = span.get("duration", 0)  # microseconds

            operation_durations[operation].append(duration)

    results = {}
    for operation, durations in operation_durations.items():
        avg, std = compute_stats(durations)
        results[operation] = {
            "count": len(durations),
            "average_duration_us": avg,
            "std_dev_us": std
        }

    return results


def main():
    parser = argparse.ArgumentParser(description="Analyze Jaeger trace JSON")
    parser.add_argument("file", help="Path to Jaeger JSON file")

    args = parser.parse_args()

    stats = analyze_jaeger_file(args.file)

    for op, s in stats.items():
        print(f"Operation: {op}")
        print(f"  Count: {s['count']}")
        print(f"  Avg Duration (us): {s['average_duration_us']:.2f}")
        print(f"  Std Dev (us): {s['std_dev_us']:.2f}")
        print()


if __name__ == "__main__":
    main()