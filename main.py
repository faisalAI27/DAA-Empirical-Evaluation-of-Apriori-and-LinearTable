import argparse

from algorithms.apriori import apriori, get_min_support_count
from algorithms.linear_table import linear_table_fim
from algorithms.optimized_early_stop_apriori import optimized_early_stop_apriori
from algorithms.optimized_reduced_apriori import optimized_reduced_apriori
from algorithms.optimized_vertical_apriori import optimized_vertical_apriori
from experiments.metrics import measure_peak_memory
from experiments.run_experiments import (
    build_result_row,
    load_transactions_with_limit,
    save_rows_to_csv,
)


ALGORITHMS = {
    "apriori": ("Apriori", apriori),
    "linear_table": ("LinearTable", linear_table_fim),
    "vertical_apriori": ("VerticalApriori", optimized_vertical_apriori),
    "reduced_apriori": ("ReducedApriori", optimized_reduced_apriori),
    "early_stop_apriori": ("EarlyStopApriori", optimized_early_stop_apriori),
}


def parse_min_support(value):
    """Parse CLI minimum support as int support count or float support fraction."""
    try:
        if "." in value:
            return float(value)

        return int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "min_sup must be an integer count or a float between 0 and 1"
        ) from error


def parse_positive_integer(value):
    """Parse a positive integer for transaction limits."""
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "max_transactions must be a positive integer"
        ) from error

    if number < 1:
        raise argparse.ArgumentTypeError("max_transactions must be a positive integer")

    return number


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


def format_itemset(itemset):
    """Format a frozenset deterministically, such as {1, 2, 3}."""
    sorted_items = sorted(itemset)
    return "{" + ", ".join(str(item) for item in sorted_items) + "}"


def print_frequent_itemsets(frequent_itemsets_by_level):
    """Print frequent itemsets grouped by itemset size."""
    if not frequent_itemsets_by_level:
        print("No frequent itemsets found.")
        return

    max_level = max(frequent_itemsets_by_level)

    for level in range(1, max_level + 2):
        print(f"\nFrequent {level}-itemsets:")

        itemsets = frequent_itemsets_by_level.get(level, {})

        if not itemsets:
            print("No frequent itemsets found.")
            break

        for itemset, support in sorted(itemsets.items(), key=lambda pair: sorted(pair[0])):
            print(f"{format_itemset(itemset)}: {support}")


def main():
    parser = argparse.ArgumentParser(
        description="Run a frequent itemset mining algorithm."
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
        "--min_sup",
        required=True,
        type=parse_min_support,
        help="Minimum support as an integer count, or a fraction between 0 and 1.",
    )
    parser.add_argument(
        "--save_results",
        help="Optional path to save this single run as a CSV file.",
    )
    parser.add_argument(
        "--max_transactions",
        type=parse_positive_integer,
        help="Use only the first N transactions from the dataset.",
    )

    args = parser.parse_args()
    selected_algorithms = get_selected_algorithms(args.algorithm)

    transactions = load_transactions_with_limit(args.dataset, args.max_transactions)
    min_sup_count = get_min_support_count(args.min_sup, len(transactions))
    rows = []

    for index, (algorithm_name, algorithm_function) in enumerate(selected_algorithms):
        result, elapsed_time, peak_memory_mb = measure_peak_memory(
            algorithm_function, transactions, args.min_sup
        )

        if index > 0:
            print()

        print(f"Algorithm: {algorithm_name}")
        print(f"Dataset: {args.dataset}")
        print(f"Used transactions: {len(transactions)}")
        print(f"Minimum support count: {min_sup_count}")

        print_frequent_itemsets(result["frequent_itemsets_by_level"])

        print("\nSummary:")
        print(f"Execution time: {elapsed_time:.6f} seconds")
        print(f"Peak memory: {peak_memory_mb:.6f} MB")
        print(f"Total candidates generated: {result['total_candidates_generated']}")
        print(f"Total frequent itemsets: {result['total_frequent_itemsets']}")

        row = build_result_row(
            algorithm_name,
            args.dataset,
            transactions,
            args.min_sup,
            min_sup_count,
            1,
            result,
            elapsed_time,
            peak_memory_mb,
        )
        rows.append(row)

    if args.save_results:
        save_rows_to_csv(rows, args.save_results)
        print(f"Saved results to: {args.save_results}")


if __name__ == "__main__":
    main()
