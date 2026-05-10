import argparse
import csv


def calculate_speedup(apriori_time, algorithm_time):
    """Return Apriori time divided by another algorithm's time."""
    if algorithm_time == 0:
        return None

    return apriori_time / algorithm_time


def load_rows(csv_path):
    """Load experiment rows from a CSV file."""
    with open(csv_path, "r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def group_rows(rows):
    """Group rows by dataset and minimum support."""
    grouped = {}

    for row in rows:
        key = (row["dataset"], row["min_sup"])
        grouped.setdefault(key, {})[row["algorithm"]] = row

    return grouped


def format_float(value, digits=6):
    """Format a float for compact table output."""
    return f"{value:.{digits}f}"


def print_summary_table(rows):
    """Print a comparison table using Apriori as the baseline."""
    grouped = group_rows(rows)
    headers = [
        "dataset",
        "min_sup",
        "algorithm",
        "apriori_time",
        "algorithm_time",
        "speedup_vs_apriori",
        "apriori_memory",
        "algorithm_memory",
        "frequent_itemsets",
    ]
    table_rows = []

    for key in sorted(grouped):
        dataset, min_sup = key
        algorithms = grouped[key]

        if "Apriori" not in algorithms:
            continue

        apriori_row = algorithms["Apriori"]
        apriori_time = float(apriori_row["avg_execution_time_sec"])
        apriori_memory = float(apriori_row["avg_peak_memory_mb"])

        for algorithm_name in sorted(algorithms):
            algorithm_row = algorithms[algorithm_name]
            algorithm_time = float(algorithm_row["avg_execution_time_sec"])
            algorithm_memory = float(algorithm_row["avg_peak_memory_mb"])
            speedup = calculate_speedup(apriori_time, algorithm_time)

            table_rows.append(
                [
                    dataset,
                    min_sup,
                    algorithm_name,
                    format_float(apriori_time),
                    format_float(algorithm_time),
                    "N/A" if speedup is None else format_float(speedup, digits=3),
                    format_float(apriori_memory),
                    format_float(algorithm_memory),
                    apriori_row["total_frequent_itemsets"],
                ]
            )

    if not table_rows:
        print("No rows with Apriori baseline found.")
        return

    column_widths = [
        max(len(str(row[index])) for row in [headers] + table_rows)
        for index in range(len(headers))
    ]

    header_line = " | ".join(
        headers[index].ljust(column_widths[index])
        for index in range(len(headers))
    )
    separator = "-+-".join("-" * width for width in column_widths)

    print(header_line)
    print(separator)

    for row in table_rows:
        print(
            " | ".join(
                str(row[index]).ljust(column_widths[index])
                for index in range(len(headers))
            )
        )


def main():
    parser = argparse.ArgumentParser(
        description="Summarize frequent itemset mining CSV results."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to the benchmark comparison CSV file.",
    )

    args = parser.parse_args()
    rows = load_rows(args.input)
    print_summary_table(rows)


if __name__ == "__main__":
    main()
