import argparse
import csv
import os
from pathlib import Path


GRAPH_FILES = {
    "runtime_by_algorithm.csv": ["dataset", "min_sup", "algorithm", "runtime_sec"],
    "speedup_by_algorithm.csv": [
        "dataset",
        "min_sup",
        "algorithm",
        "speedup_vs_apriori",
    ],
    "memory_by_algorithm.csv": ["dataset", "min_sup", "algorithm", "memory_mb"],
}


def is_number(value):
    """Return True if a CSV value can be used as a numeric graph value."""
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def read_summary_rows(input_path):
    """Read final summary CSV rows."""
    with open(input_path, "r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def write_csv(path, fieldnames, rows):
    """Write one graph-data CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def prepare_graph_data(input_path):
    """Create simple CSV files that can be used for plotting later."""
    summary_rows = read_summary_rows(input_path)
    output_directory = Path("results") / "graphs_data"
    os.makedirs(output_directory, exist_ok=True)

    runtime_rows = []
    speedup_rows = []
    memory_rows = []

    for row in summary_rows:
        if row["status"] != "completed":
            continue

        base = {
            "dataset": row["dataset"],
            "min_sup": row["min_sup"],
            "algorithm": row["algorithm"],
        }

        if is_number(row["algorithm_time"]):
            runtime_row = dict(base)
            runtime_row["runtime_sec"] = row["algorithm_time"]
            runtime_rows.append(runtime_row)

        if is_number(row["speedup_vs_apriori"]):
            speedup_row = dict(base)
            speedup_row["speedup_vs_apriori"] = row["speedup_vs_apriori"]
            speedup_rows.append(speedup_row)

        if is_number(row["algorithm_memory"]):
            memory_row = dict(base)
            memory_row["memory_mb"] = row["algorithm_memory"]
            memory_rows.append(memory_row)

    outputs = {
        "runtime_by_algorithm.csv": runtime_rows,
        "speedup_by_algorithm.csv": speedup_rows,
        "memory_by_algorithm.csv": memory_rows,
    }

    for filename, rows in outputs.items():
        write_csv(output_directory / filename, GRAPH_FILES[filename], rows)

    print(f"Saved runtime data to: {output_directory / 'runtime_by_algorithm.csv'}")
    print(f"Saved speedup data to: {output_directory / 'speedup_by_algorithm.csv'}")
    print(f"Saved memory data to: {output_directory / 'memory_by_algorithm.csv'}")


def main():
    parser = argparse.ArgumentParser(
        description="Prepare graph-friendly CSV files from final summary results."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to results/final_summary.csv.",
    )

    args = parser.parse_args()
    prepare_graph_data(args.input)


if __name__ == "__main__":
    main()
