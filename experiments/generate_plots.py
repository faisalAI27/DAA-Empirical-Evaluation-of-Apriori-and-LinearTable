import argparse
import csv
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


DEFAULT_INPUT_PATH = "results/final_summary_merged.csv"
DEFAULT_OUTPUT_DIR = "results/plots"

ALGORITHMS = [
    "Apriori",
    "LinearTable",
    "VerticalApriori",
    "ReducedApriori",
    "EarlyStopApriori",
]
COMPARISON_ALGORITHMS = [
    "LinearTable",
    "VerticalApriori",
    "ReducedApriori",
    "EarlyStopApriori",
]


def parse_float(value):
    """Return a float, or None for NA values."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def read_rows(input_path):
    """Read merged summary rows."""
    with open(input_path, "r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def make_label(row):
    """Create a compact x-axis label from dataset and min_sup."""
    dataset_name = Path(row["dataset"]).stem
    return f"{dataset_name}\nsup={row['min_sup']}"


def group_completed_values(rows, value_column, algorithms):
    """Group completed numeric values by dataset/min_sup label and algorithm."""
    grouped = {}

    for row in rows:
        if row["status"] != "completed" or row["algorithm"] not in algorithms:
            continue

        value = parse_float(row[value_column])
        if value is None:
            continue

        key = (row["dataset"], row["min_sup"])
        label = make_label(row)
        grouped.setdefault(key, {"label": label, "values": {}})
        grouped[key]["values"][row["algorithm"]] = value

    ordered_items = sorted(grouped.items(), key=lambda item: item[0])
    labels = [item[1]["label"] for item in ordered_items]
    values_by_algorithm = {
        algorithm: [item[1]["values"].get(algorithm) for item in ordered_items]
        for algorithm in algorithms
    }

    return labels, values_by_algorithm


def plot_grouped_bars(labels, values_by_algorithm, ylabel, title, output_path):
    """Plot grouped bars while skipping missing values."""
    algorithms = list(values_by_algorithm)
    x_positions = list(range(len(labels)))
    bar_width = 0.8 / max(len(algorithms), 1)
    figure_width = max(12, len(labels) * 0.75)

    plt.figure(figsize=(figure_width, 6))

    for algorithm_index, algorithm in enumerate(algorithms):
        offsets = []
        values = []

        for label_index, value in enumerate(values_by_algorithm[algorithm]):
            if value is None:
                continue

            offset = (
                x_positions[label_index]
                + (algorithm_index - (len(algorithms) - 1) / 2) * bar_width
            )
            offsets.append(offset)
            values.append(value)

        if values:
            plt.bar(offsets, values, width=bar_width, label=algorithm)

    plt.title(title)
    plt.ylabel(ylabel)
    plt.xticks(x_positions, labels, rotation=60, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()


def generate_plots(input_path=DEFAULT_INPUT_PATH, output_dir=DEFAULT_OUTPUT_DIR):
    """Generate report-ready comparison plots as PNG files."""
    rows = read_rows(input_path)
    output_path = Path(output_dir)
    os.makedirs(output_path, exist_ok=True)

    labels, runtime_values = group_completed_values(
        rows, "algorithm_time", ALGORITHMS
    )
    plot_grouped_bars(
        labels,
        runtime_values,
        "Runtime (seconds)",
        "Runtime Comparison",
        output_path / "runtime_comparison.png",
    )

    labels, speedup_values = group_completed_values(
        rows, "speedup_vs_apriori", COMPARISON_ALGORITHMS
    )
    plot_grouped_bars(
        labels,
        speedup_values,
        "Speedup vs Apriori",
        "Speedup Comparison",
        output_path / "speedup_comparison.png",
    )

    labels, memory_values = group_completed_values(
        rows, "algorithm_memory", ALGORITHMS
    )
    plot_grouped_bars(
        labels,
        memory_values,
        "Peak Memory (MB)",
        "Memory Comparison",
        output_path / "memory_comparison.png",
    )

    labels, vertical_values = group_completed_values(
        rows, "speedup_vs_apriori", ["VerticalApriori"]
    )
    plot_grouped_bars(
        labels,
        vertical_values,
        "Speedup vs Apriori",
        "VerticalApriori Speedup",
        output_path / "vertical_speedup_only.png",
    )

    print(f"Saved plot: {output_path / 'runtime_comparison.png'}")
    print(f"Saved plot: {output_path / 'speedup_comparison.png'}")
    print(f"Saved plot: {output_path / 'memory_comparison.png'}")
    print(f"Saved plot: {output_path / 'vertical_speedup_only.png'}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate report-ready plots from merged summary results."
    )
    parser.add_argument(
        "--input",
        default=DEFAULT_INPUT_PATH,
        help="Path to merged final summary CSV.",
    )
    parser.add_argument(
        "--output_dir",
        default=DEFAULT_OUTPUT_DIR,
        help="Folder where plot PNG files should be saved.",
    )

    args = parser.parse_args()
    generate_plots(args.input, args.output_dir)


if __name__ == "__main__":
    main()
