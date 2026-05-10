import argparse
from pathlib import Path

from algorithms.apriori import get_min_support_count
from experiments.run_experiments import (
    get_selected_algorithms,
    load_transactions_with_limit,
    parse_positive_integer,
    print_experiment_row,
    run_repeated_algorithm_experiment,
)
from experiments.run_final_experiments import (
    DEFAULT_TIMEOUT_SECONDS,
    FinalExperimentTimeoutError,
    build_status_row,
    parse_positive_float,
    run_with_timeout,
    save_final_rows_to_csv,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "results" / "connect_safe_results.csv"
DEFAULT_RUNS = 3
MAX_SAFE_FREQUENT_SINGLE_ITEMS = 18

CONNECT_SAFE_PLAN = [
    "datasets/connect_50.dat",
    "datasets/connect_100.dat",
    "datasets/connect_200.dat",
]
MIN_SUP_VALUES = [1.0, 0.998, 0.995]


def dataset_exists(dataset_path):
    """Check whether a planned Connect sample exists."""
    return (PROJECT_ROOT / dataset_path).exists()


def count_frequent_single_items(transactions, min_sup_count):
    """Count how many single items already meet minimum support."""
    item_counts = {}

    for transaction in transactions:
        for item in transaction:
            item_counts[item] = item_counts.get(item, 0) + 1

    return sum(1 for support in item_counts.values() if support >= min_sup_count)


def should_skip_candidate_explosion(frequent_single_items):
    """
    Detect unsafe Connect cases before running all algorithms.

    Connect samples have many items shared by almost every transaction. If too
    many single items are already frequent, Apriori-style candidate generation
    can grow exponentially even on small samples.
    """
    return frequent_single_items > MAX_SAFE_FREQUENT_SINGLE_ITEMS


def run_connect_safe_experiments(
    runs=DEFAULT_RUNS,
    timeout_seconds=DEFAULT_TIMEOUT_SECONDS,
    output_path=str(DEFAULT_OUTPUT_PATH),
):
    """Run safe Connect experiments on small samples with timeout rows."""
    rows = []
    selected_algorithms = get_selected_algorithms("all")

    for dataset_path in CONNECT_SAFE_PLAN:
        if not dataset_exists(dataset_path):
            print(f"Skipping missing dataset: {dataset_path}")
            continue

        transactions = load_transactions_with_limit(dataset_path)
        used_transactions = len(transactions)

        print(f"\nRunning dataset: {dataset_path}")
        print(f"Used transactions: {used_transactions}")
        print(
            "Running min_sup values: "
            + ", ".join(str(min_sup) for min_sup in MIN_SUP_VALUES)
        )

        for min_sup in MIN_SUP_VALUES:
            min_sup_count = get_min_support_count(min_sup, used_transactions)
            frequent_single_items = count_frequent_single_items(
                transactions, min_sup_count
            )

            if should_skip_candidate_explosion(frequent_single_items):
                print(
                    f"min_sup={min_sup} has {frequent_single_items} frequent "
                    f"single items; recording skipped_timeout rows to avoid "
                    "candidate explosion."
                )

                for algorithm_name, algorithm_function in selected_algorithms:
                    row = build_status_row(
                        algorithm_name,
                        dataset_path,
                        used_transactions,
                        min_sup,
                        min_sup_count,
                        runs,
                        "skipped_timeout",
                    )
                    rows.append(row)
                    print(
                        f"{algorithm_name} | min_sup={min_sup} | "
                        "skipped_timeout before run"
                    )

                continue

            for algorithm_name, algorithm_function in selected_algorithms:
                def run_case():
                    return run_repeated_algorithm_experiment(
                        algorithm_name,
                        algorithm_function,
                        dataset_path,
                        min_sup,
                        runs=runs,
                    )

                try:
                    row, first_result = run_with_timeout(run_case, timeout_seconds)
                    row["status"] = "completed"
                    rows.append(row)
                    print_experiment_row(row, min_sup)
                except FinalExperimentTimeoutError:
                    row = build_status_row(
                        algorithm_name,
                        dataset_path,
                        used_transactions,
                        min_sup,
                        min_sup_count,
                        runs,
                        "skipped_timeout",
                    )
                    rows.append(row)
                    print(
                        f"{algorithm_name} | min_sup={min_sup} | "
                        f"runs={runs} | skipped_timeout after "
                        f"{timeout_seconds:g} sec"
                    )
                except Exception as error:
                    row = build_status_row(
                        algorithm_name,
                        dataset_path,
                        used_transactions,
                        min_sup,
                        min_sup_count,
                        runs,
                        "failed",
                    )
                    rows.append(row)
                    print(
                        f"{algorithm_name} | min_sup={min_sup} | "
                        f"runs={runs} | failed: {error}"
                    )

    if not rows:
        print("No Connect sample datasets found. Run scripts/create_connect_small_samples.py first.")
        return rows

    save_final_rows_to_csv(rows, output_path)
    print(f"\nSaved Connect safe results to: {output_path}")

    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Run safe Connect experiments on small samples."
    )
    parser.add_argument(
        "--runs",
        default=DEFAULT_RUNS,
        type=parse_positive_integer,
        help="Number of repeated runs per algorithm/min_sup. Default: 3.",
    )
    parser.add_argument(
        "--timeout",
        default=DEFAULT_TIMEOUT_SECONDS,
        type=parse_positive_float,
        help="Safety timeout in seconds per algorithm/min_sup. Default: 10.",
    )
    parser.add_argument(
        "--output",
        default=str(DEFAULT_OUTPUT_PATH),
        help="Path where Connect safe results should be saved.",
    )

    args = parser.parse_args()
    run_connect_safe_experiments(
        runs=args.runs,
        timeout_seconds=args.timeout,
        output_path=args.output,
    )


if __name__ == "__main__":
    main()
