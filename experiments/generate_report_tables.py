import argparse
import csv
from collections import defaultdict
from pathlib import Path

from algorithms.apriori import load_transactions


DEFAULT_INPUT_PATH = "results/final_summary_merged.csv"
DEFAULT_OUTPUT_PATH = "results/report_tables.md"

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
DATASET_STATS_PATHS = [
    "datasets/accidents_500.dat",
    "datasets/accidents_1000.dat",
    "datasets/chess_500.dat",
    "datasets/chess_1000.dat",
    "datasets/connect_50.dat",
    "datasets/connect_100.dat",
    "datasets/connect_200.dat",
]


def parse_float(value):
    """Return a float, or None for NA values."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def format_number(value, digits=6):
    """Format numeric values for Markdown tables."""
    if value is None:
        return "NA"

    return f"{value:.{digits}f}"


def format_speedup(value):
    """Format speedup values for Markdown tables."""
    if value is None:
        return "NA"

    return f"{value:.3f}"


def read_rows(input_path):
    """Read merged summary rows."""
    with open(input_path, "r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def dataset_label(dataset_path):
    """Return a short dataset label."""
    return Path(dataset_path).stem


def markdown_table(headers, rows):
    """Create a GitHub-flavored Markdown table."""
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")

    for row in rows:
        lines.append("| " + " | ".join(str(value) for value in row) + " |")

    return "\n".join(lines)


def compute_dataset_stats():
    """Compute basic dataset statistics for report datasets."""
    rows = []

    for dataset_path in DATASET_STATS_PATHS:
        path = Path(dataset_path)

        if not path.exists():
            continue

        transactions = load_transactions(dataset_path)
        unique_items = set()
        total_length = 0

        for transaction in transactions:
            unique_items.update(transaction)
            total_length += len(transaction)

        avg_length = total_length / len(transactions) if transactions else 0
        rows.append(
            [
                dataset_label(dataset_path),
                len(transactions),
                len(unique_items),
                f"{avg_length:.2f}",
            ]
        )

    return rows


def group_by_dataset_min_sup(rows):
    """Group summary rows by dataset and min_sup."""
    grouped = defaultdict(dict)

    for row in rows:
        key = (row["dataset"], row["min_sup"])
        grouped[key][row["algorithm"]] = row

    return grouped


def build_runtime_rows(summary_rows):
    """Build the main runtime comparison rows."""
    table_rows = []
    grouped = group_by_dataset_min_sup(summary_rows)

    for key in sorted(grouped):
        dataset, min_sup = key
        rows_by_algorithm = grouped[key]
        row = [dataset_label(dataset), min_sup]

        for algorithm in ALGORITHMS:
            algorithm_row = rows_by_algorithm.get(algorithm)

            if algorithm_row and algorithm_row["status"] == "completed":
                row.append(algorithm_row["algorithm_time"])
            else:
                row.append("NA")

        if any(value != "NA" for value in row[2:]):
            table_rows.append(row)

    return table_rows


def build_speedup_rows(summary_rows):
    """Build speedup comparison rows."""
    table_rows = []
    grouped = group_by_dataset_min_sup(summary_rows)

    for key in sorted(grouped):
        dataset, min_sup = key
        rows_by_algorithm = grouped[key]
        row = [dataset_label(dataset), min_sup]

        for algorithm in COMPARISON_ALGORITHMS:
            algorithm_row = rows_by_algorithm.get(algorithm)

            if algorithm_row and algorithm_row["status"] == "completed":
                row.append(algorithm_row["speedup_vs_apriori"])
            else:
                row.append("NA")

        if any(value != "NA" for value in row[2:]):
            table_rows.append(row)

    return table_rows


def build_memory_rows(summary_rows):
    """Build memory comparison rows."""
    table_rows = []
    grouped = group_by_dataset_min_sup(summary_rows)

    for key in sorted(grouped):
        dataset, min_sup = key
        rows_by_algorithm = grouped[key]
        row = [dataset_label(dataset), min_sup]

        for algorithm in ALGORITHMS:
            algorithm_row = rows_by_algorithm.get(algorithm)

            if algorithm_row and algorithm_row["status"] == "completed":
                row.append(algorithm_row["algorithm_memory"])
            else:
                row.append("NA")

        if any(value != "NA" for value in row[2:]):
            table_rows.append(row)

    return table_rows


def build_timeout_rows(summary_rows):
    """Build rows for skipped timeout cases."""
    rows = []

    for row in summary_rows:
        if row["status"] == "skipped_timeout":
            rows.append([dataset_label(row["dataset"]), row["min_sup"], row["algorithm"]])

    return rows


def average_speedups(summary_rows):
    """Return average speedup per non-baseline algorithm."""
    speedups = defaultdict(list)

    for row in summary_rows:
        if row["algorithm"] == "Apriori" or row["status"] != "completed":
            continue

        speedup = parse_float(row["speedup_vs_apriori"])

        if speedup is not None:
            speedups[row["algorithm"]].append(speedup)

    return {
        algorithm: sum(values) / len(values)
        for algorithm, values in speedups.items()
        if values
    }


def build_key_findings(summary_rows):
    """Create short automatic findings based on measured results."""
    findings = []
    avg_speedups = average_speedups(summary_rows)

    if avg_speedups:
        best_algorithm, best_average = max(
            avg_speedups.items(), key=lambda item: item[1]
        )
        findings.append(
            f"- Best average speedup: {best_algorithm} with "
            f"{format_speedup(best_average)}x versus Apriori."
        )

    vertical_rows = [
        row
        for row in summary_rows
        if row["algorithm"] == "VerticalApriori"
        and row["status"] == "completed"
        and parse_float(row["speedup_vs_apriori"]) is not None
    ]

    if vertical_rows:
        best_vertical = max(
            vertical_rows,
            key=lambda row: parse_float(row["speedup_vs_apriori"]),
        )
        findings.append(
            "- VerticalApriori performed best on "
            f"{dataset_label(best_vertical['dataset'])} at min_sup="
            f"{best_vertical['min_sup']} with "
            f"{best_vertical['speedup_vs_apriori']}x speedup."
        )

    slower_algorithms = [
        algorithm
        for algorithm, average in sorted(avg_speedups.items())
        if average < 1
    ]

    if slower_algorithms:
        findings.append(
            "- Correct but slower on average: "
            + ", ".join(slower_algorithms)
            + ". Their Python-level overhead was higher than their pruning benefit."
        )

    connect_timeouts = [
        row
        for row in summary_rows
        if "connect" in row["dataset"] and row["status"] == "skipped_timeout"
    ]

    if connect_timeouts:
        findings.append(
            "- Connect caused timeout cases because dense transactions can generate "
            "a very large candidate search space even at high min_sup."
        )

    return findings


def generate_report_tables(
    input_path=DEFAULT_INPUT_PATH,
    output_path=DEFAULT_OUTPUT_PATH,
):
    """Generate report-ready Markdown tables."""
    summary_rows = read_rows(input_path)
    sections = []

    sections.append("# Report Tables")

    sections.append("\n## Dataset Statistics")
    sections.append(
        markdown_table(
            ["dataset", "transactions", "unique_items", "avg_transaction_length"],
            compute_dataset_stats(),
        )
    )

    sections.append("\n## Main Runtime Comparison")
    sections.append(
        markdown_table(
            [
                "dataset",
                "min_sup",
                "Apriori time",
                "LinearTable time",
                "VerticalApriori time",
                "ReducedApriori time",
                "EarlyStopApriori time",
            ],
            build_runtime_rows(summary_rows),
        )
    )

    sections.append("\n## Speedup vs Apriori")
    sections.append(
        markdown_table(
            [
                "dataset",
                "min_sup",
                "LinearTable",
                "VerticalApriori",
                "ReducedApriori",
                "EarlyStopApriori",
            ],
            build_speedup_rows(summary_rows),
        )
    )

    sections.append("\n## Memory Comparison")
    sections.append(
        markdown_table(
            [
                "dataset",
                "min_sup",
                "Apriori memory",
                "LinearTable memory",
                "VerticalApriori memory",
                "ReducedApriori memory",
                "EarlyStopApriori memory",
            ],
            build_memory_rows(summary_rows),
        )
    )

    sections.append("\n## Timeout Cases")
    timeout_rows = build_timeout_rows(summary_rows)

    if timeout_rows:
        sections.append(markdown_table(["dataset", "min_sup", "algorithm"], timeout_rows))
    else:
        sections.append("No timeout cases were recorded.")

    sections.append("\n## Key Findings")
    sections.extend(build_key_findings(summary_rows))

    output = "\n\n".join(sections) + "\n"
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(output, encoding="utf-8")
    print(f"Saved report tables to: {output_path}")

    return output


def main():
    parser = argparse.ArgumentParser(
        description="Generate report-ready Markdown tables."
    )
    parser.add_argument(
        "--input",
        default=DEFAULT_INPUT_PATH,
        help="Path to merged final summary CSV.",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT_PATH,
        help="Path where Markdown report tables should be saved.",
    )

    args = parser.parse_args()
    generate_report_tables(args.input, args.output)


if __name__ == "__main__":
    main()
