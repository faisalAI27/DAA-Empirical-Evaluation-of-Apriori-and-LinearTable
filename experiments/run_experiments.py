import argparse
import csv
import json
import os

from algorithms.apriori import apriori, get_min_support_count, load_transactions
from algorithms.linear_table import linear_table_fim
from algorithms.optimized_early_stop_apriori import optimized_early_stop_apriori
from algorithms.optimized_reduced_apriori import optimized_reduced_apriori
from algorithms.optimized_vertical_apriori import optimized_vertical_apriori
from experiments.metrics import measure_peak_memory
from experiments.validation import compare_outputs


CSV_COLUMNS = [
    "algorithm",
    "dataset",
    "used_transactions",
    "min_sup",
    "min_sup_count",
    "runs",
    "avg_execution_time_sec",
    "avg_peak_memory_mb",
    "total_candidates_generated",
    "total_frequent_itemsets",
    "candidate_counts_by_level",
    "frequent_counts_by_level",
]

DEFAULT_RUNS = 3
ALGORITHMS = {
    "apriori": ("Apriori", apriori),
    "linear_table": ("LinearTable", linear_table_fim),
    "vertical_apriori": ("VerticalApriori", optimized_vertical_apriori),
    "reduced_apriori": ("ReducedApriori", optimized_reduced_apriori),
    "early_stop_apriori": ("EarlyStopApriori", optimized_early_stop_apriori),
}


def parse_min_support(value):
    """Parse minimum support as int support count or float support fraction."""
    try:
        if "." in value:
            return float(value)

        return int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "min_sup must be an integer count or a float between 0 and 1"
        ) from error


def parse_positive_integer(value):
    """Parse a positive integer for repeat counts."""
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("runs must be a positive integer") from error

    if number < 1:
        raise argparse.ArgumentTypeError("runs must be a positive integer")

    return number


def load_transactions_with_limit(dataset_path, max_transactions=None):
    """Load all transactions, or only the first max_transactions if provided."""
    transactions = load_transactions(dataset_path)

    if max_transactions is None:
        return transactions

    return transactions[:max_transactions]


def get_frequent_counts_by_level(frequent_itemsets_by_level):
    """Return only the number of frequent itemsets found at each level."""
    return {
        level: len(itemsets)
        for level, itemsets in sorted(frequent_itemsets_by_level.items())
    }


def build_result_row(
    algorithm_name,
    dataset_path,
    transactions,
    min_sup,
    min_sup_count,
    runs,
    result,
    avg_execution_time,
    avg_peak_memory_mb,
):
    """Convert one experiment into a CSV-friendly dictionary."""
    frequent_counts_by_level = get_frequent_counts_by_level(
        result["frequent_itemsets_by_level"]
    )

    return {
        "algorithm": algorithm_name,
        "dataset": dataset_path,
        "used_transactions": len(transactions),
        "min_sup": min_sup,
        "min_sup_count": min_sup_count,
        "runs": runs,
        "avg_execution_time_sec": f"{avg_execution_time:.6f}",
        "avg_peak_memory_mb": f"{avg_peak_memory_mb:.6f}",
        "total_candidates_generated": result["total_candidates_generated"],
        "total_frequent_itemsets": result["total_frequent_itemsets"],
        "candidate_counts_by_level": json.dumps(
            result["candidate_counts_by_level"], sort_keys=True
        ),
        "frequent_counts_by_level": json.dumps(
            frequent_counts_by_level, sort_keys=True
        ),
    }


def save_rows_to_csv(rows, output_csv_path):
    """Save experiment rows using the shared CSV column format."""
    output_directory = os.path.dirname(output_csv_path)

    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    with open(output_csv_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def run_single_apriori_experiment(dataset_path, min_sup):
    """Run Apriori once and return one averaged-format result row."""
    row, result = run_repeated_algorithm_experiment(
        "Apriori", apriori, dataset_path, min_sup, runs=1
    )

    return row


def run_repeated_apriori_experiment(dataset_path, min_sup, runs=DEFAULT_RUNS):
    """Run Apriori multiple times for one minimum support value."""
    row, result = run_repeated_algorithm_experiment(
        "Apriori", apriori, dataset_path, min_sup, runs
    )

    return row


def run_repeated_algorithm_experiment(
    algorithm_name,
    algorithm_function,
    dataset_path,
    min_sup,
    runs=DEFAULT_RUNS,
    max_transactions=None,
):
    """Run one mining algorithm multiple times for one minimum support value."""
    transactions = load_transactions_with_limit(dataset_path, max_transactions)
    min_sup_count = get_min_support_count(min_sup, len(transactions))
    execution_times = []
    peak_memory_values = []
    first_result = None

    for run_number in range(runs):
        result, execution_time, peak_memory_mb = measure_peak_memory(
            algorithm_function, transactions, min_sup
        )

        if run_number == 0:
            first_result = result

        execution_times.append(execution_time)
        peak_memory_values.append(peak_memory_mb)

    avg_execution_time = sum(execution_times) / runs
    avg_peak_memory_mb = sum(peak_memory_values) / runs

    row = build_result_row(
        algorithm_name,
        dataset_path,
        transactions,
        min_sup,
        min_sup_count,
        runs,
        first_result,
        avg_execution_time,
        avg_peak_memory_mb,
    )

    return row, first_result


def get_selected_algorithms(algorithm):
    """Return algorithm display names and functions for a CLI selection."""
    if algorithm == "both":
        return [ALGORITHMS["apriori"], ALGORITHMS["linear_table"]]

    if algorithm == "all":
        return [
            ALGORITHMS["apriori"],
            ALGORITHMS["linear_table"],
            ALGORITHMS["vertical_apriori"],
            ALGORITHMS["reduced_apriori"],
            ALGORITHMS["early_stop_apriori"],
        ]

    return [ALGORITHMS[algorithm]]


def print_experiment_row(row, min_sup):
    """Print one concise experiment summary line."""
    print(
        f"{row['algorithm']} | "
        f"min_sup={min_sup} | "
        f"runs={row['runs']} | "
        f"avg_time={row['avg_execution_time_sec']} sec | "
        f"avg_peak_memory={row['avg_peak_memory_mb']} MB | "
        f"frequent_itemsets={row['total_frequent_itemsets']}"
    )


def run_apriori_experiments(
    dataset_path,
    min_sup_values,
    output_csv_path,
    runs=DEFAULT_RUNS,
    max_transactions=None,
):
    """
    Run Apriori on one dataset for multiple minimum support values.

    Results are saved to CSV and also returned as a list of dictionaries.
    """
    return run_experiments(
        dataset_path,
        min_sup_values,
        output_csv_path,
        runs=runs,
        algorithm="apriori",
        max_transactions=max_transactions,
    )


def run_experiments(
    dataset_path,
    min_sup_values,
    output_csv_path,
    runs=DEFAULT_RUNS,
    algorithm="apriori",
    validate=False,
    max_transactions=None,
):
    """
    Run selected algorithms on one dataset for multiple minimum support values.

    Results are saved to CSV and also returned as a list of dictionaries.
    """
    rows = []
    selected_algorithms = get_selected_algorithms(algorithm)

    if validate and algorithm not in {"both", "all"}:
        print("Validation requires --algorithm both or --algorithm all; skipping validation.")

    for min_sup in min_sup_values:
        first_results_by_algorithm = {}

        for algorithm_name, algorithm_function in selected_algorithms:
            row, first_result = run_repeated_algorithm_experiment(
                algorithm_name,
                algorithm_function,
                dataset_path,
                min_sup,
                runs,
                max_transactions=max_transactions,
            )
            rows.append(row)
            first_results_by_algorithm[algorithm_name] = first_result
            print_experiment_row(row, min_sup)

        if validate and algorithm in {"both", "all"}:
            apriori_result = first_results_by_algorithm["Apriori"]

            for algorithm_name, algorithm_result in first_results_by_algorithm.items():
                if algorithm_name == "Apriori":
                    continue

                is_same, differences = compare_outputs(apriori_result, algorithm_result)

                if is_same:
                    print(
                        f"Validation passed for min_sup={min_sup}: "
                        f"{algorithm_name} matched Apriori."
                    )
                else:
                    print(
                        f"Validation failed for min_sup={min_sup}: "
                        f"{algorithm_name} does not match Apriori."
                    )

                    for difference in differences:
                        print(f"  - {difference}")

    save_rows_to_csv(rows, output_csv_path)
    print(f"\nSaved averaged results to: {output_csv_path}")

    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Run frequent itemset mining experiments."
    )
    parser.add_argument(
        "--algorithm",
        choices=[
            "apriori",
            "linear_table",
            "vertical_apriori",
            "reduced_apriori",
            "early_stop_apriori",
            "both",
            "all",
        ],
        default="apriori",
        help="Algorithm to run. Default: apriori.",
    )
    parser.add_argument(
        "--dataset",
        required=True,
        help="Path to a FIMI-style transaction dataset.",
    )
    parser.add_argument(
        "--min_sups",
        nargs="+",
        required=True,
        type=parse_min_support,
        help="One or more minimum support values.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path where the experiment CSV should be saved.",
    )
    parser.add_argument(
        "--runs",
        default=DEFAULT_RUNS,
        type=parse_positive_integer,
        help="Number of times to repeat each experiment. Default: 3.",
    )
    parser.add_argument(
        "--max_transactions",
        type=parse_positive_integer,
        help="Use only the first N transactions from the dataset.",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate Apriori and LinearTable outputs when --algorithm both is used.",
    )

    args = parser.parse_args()
    run_experiments(
        args.dataset,
        args.min_sups,
        args.output,
        runs=args.runs,
        algorithm=args.algorithm,
        validate=args.validate,
        max_transactions=args.max_transactions,
    )


if __name__ == "__main__":
    main()
