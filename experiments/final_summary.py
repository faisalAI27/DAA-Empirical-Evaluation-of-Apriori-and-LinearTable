import argparse
import csv
import os
from collections import defaultdict


SUMMARY_COLUMNS = [
    "dataset",
    "min_sup",
    "algorithm",
    "status",
    "apriori_time",
    "algorithm_time",
    "speedup_vs_apriori",
    "apriori_memory",
    "algorithm_memory",
    "total_frequent_itemsets",
    "total_candidates_generated",
]

ALGORITHM_ORDER = [
    "Apriori",
    "LinearTable",
    "VerticalApriori",
    "ReducedApriori",
    "EarlyStopApriori",
]


def parse_float(value):
    """Return float value, or None for non-numeric CSV cells."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def is_completed(row):
    """Check whether a final experiment row finished successfully."""
    return row.get("status") == "completed"


def format_decimal(value, digits=6):
    """Format numeric report values consistently."""
    if value is None:
        return "NA"

    return f"{value:.{digits}f}"


def load_rows(input_path):
    """Read final experiment CSV rows."""
    with open(input_path, "r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def group_rows(rows):
    """Group result rows by dataset and min_sup."""
    grouped = defaultdict(dict)

    for row in rows:
        key = (row["dataset"], row["min_sup"])
        grouped[key][row["algorithm"]] = row

    return grouped


def build_summary_rows(rows):
    """Build report-friendly summary rows from final experiment results."""
    summary_rows = []
    grouped = group_rows(rows)

    for key in sorted(grouped):
        dataset, min_sup = key
        rows_by_algorithm = grouped[key]
        apriori_row = rows_by_algorithm.get("Apriori")

        apriori_completed = apriori_row is not None and is_completed(apriori_row)
        apriori_time = (
            parse_float(apriori_row["avg_execution_time_sec"])
            if apriori_completed
            else None
        )
        apriori_memory = (
            parse_float(apriori_row["avg_peak_memory_mb"])
            if apriori_completed
            else None
        )

        ordered_algorithms = [
            algorithm
            for algorithm in ALGORITHM_ORDER
            if algorithm in rows_by_algorithm
        ]

        for algorithm in rows_by_algorithm:
            if algorithm not in ordered_algorithms:
                ordered_algorithms.append(algorithm)

        for algorithm in ordered_algorithms:
            row = rows_by_algorithm[algorithm]
            completed = is_completed(row)
            algorithm_time = (
                parse_float(row["avg_execution_time_sec"]) if completed else None
            )
            algorithm_memory = (
                parse_float(row["avg_peak_memory_mb"]) if completed else None
            )

            if not apriori_completed or not completed or algorithm_time == 0:
                speedup = None
            elif algorithm == "Apriori":
                speedup = 1.0
            else:
                speedup = apriori_time / algorithm_time

            summary_rows.append(
                {
                    "dataset": dataset,
                    "min_sup": min_sup,
                    "algorithm": algorithm,
                    "status": row["status"],
                    "apriori_time": format_decimal(apriori_time),
                    "algorithm_time": format_decimal(algorithm_time),
                    "speedup_vs_apriori": format_decimal(speedup, digits=3),
                    "apriori_memory": format_decimal(apriori_memory),
                    "algorithm_memory": format_decimal(algorithm_memory),
                    "total_frequent_itemsets": (
                        row["total_frequent_itemsets"] if completed else "NA"
                    ),
                    "total_candidates_generated": (
                        row["total_candidates_generated"] if completed else "NA"
                    ),
                }
            )

    return summary_rows


def save_summary_rows(rows, output_path):
    """Write summary rows to CSV."""
    output_directory = os.path.dirname(output_path)

    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=SUMMARY_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def print_summary_table(rows):
    """Print a compact terminal table for quick report review."""
    headers = [
        "dataset",
        "min_sup",
        "algorithm",
        "status",
        "apriori_time",
        "algorithm_time",
        "speedup",
        "apriori_mem",
        "algorithm_mem",
        "itemsets",
        "candidates",
    ]
    table_rows = [
        [
            row["dataset"],
            row["min_sup"],
            row["algorithm"],
            row["status"],
            row["apriori_time"],
            row["algorithm_time"],
            row["speedup_vs_apriori"],
            row["apriori_memory"],
            row["algorithm_memory"],
            row["total_frequent_itemsets"],
            row["total_candidates_generated"],
        ]
        for row in rows
    ]
    widths = [
        max(len(str(value)) for value in [header] + [row[index] for row in table_rows])
        for index, header in enumerate(headers)
    ]

    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))

    for row in table_rows:
        print(
            " | ".join(
                str(value).ljust(widths[index]) for index, value in enumerate(row)
            )
        )


def create_final_summary(input_path, output_path):
    """Create final summary CSV and print its terminal table."""
    rows = load_rows(input_path)
    summary_rows = build_summary_rows(rows)
    save_summary_rows(summary_rows, output_path)
    print_summary_table(summary_rows)
    print(f"\nSaved final summary to: {output_path}")

    return summary_rows


def main():
    parser = argparse.ArgumentParser(
        description="Summarize final benchmark experiment results."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to results/final_experiment_results.csv.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path where the final summary CSV should be saved.",
    )

    args = parser.parse_args()
    create_final_summary(args.input, args.output)


if __name__ == "__main__":
    main()
