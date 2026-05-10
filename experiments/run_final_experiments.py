import argparse
import csv
import os
import signal
from pathlib import Path

from algorithms.apriori import get_min_support_count
from experiments.run_experiments import (
    CSV_COLUMNS,
    get_selected_algorithms,
    load_transactions_with_limit,
    parse_positive_integer,
    print_experiment_row,
    run_repeated_algorithm_experiment,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "results" / "final_experiment_results.csv"
DEFAULT_RUNS = 3
DEFAULT_TIMEOUT_SECONDS = 10

FINAL_CSV_COLUMNS = CSV_COLUMNS + ["status"]

FINAL_EXPERIMENT_PLAN = [
    {
        "dataset": "datasets/accidents_1000.dat",
        "min_sups": [0.8, 0.9, 0.95],
    },
    {
        "dataset": "datasets/accidents_500.dat",
        "min_sups": [0.8, 0.9, 0.95],
    },
    {
        "dataset": "datasets/chess_1000.dat",
        "min_sups": [0.995, 0.998, 1.0],
    },
    {
        "dataset": "datasets/chess_500.dat",
        "min_sups": [0.998, 1.0],
    },
    {
        "dataset": "datasets/connect_500.dat",
        "min_sups": [0.995, 0.998, 1.0],
    },
]


class FinalExperimentTimeoutError(Exception):
    """Raised when one final experiment case exceeds the safety timeout."""


def parse_positive_float(value):
    """Parse a positive float for timeout seconds."""
    try:
        number = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("timeout must be a positive number") from error

    if number <= 0:
        raise argparse.ArgumentTypeError("timeout must be a positive number")

    return number


def handle_timeout(signum, frame):
    """Raise a Python exception when the timer expires."""
    raise FinalExperimentTimeoutError


def run_with_timeout(function, timeout_seconds):
    """Run one experiment case with a simple POSIX timer."""
    previous_handler = signal.signal(signal.SIGALRM, handle_timeout)
    signal.setitimer(signal.ITIMER_REAL, timeout_seconds)

    try:
        return function()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)


def dataset_exists(dataset_path):
    """Check whether the planned sample dataset exists."""
    return (PROJECT_ROOT / dataset_path).exists()


def build_status_row(
    algorithm_name,
    dataset_path,
    used_transactions,
    min_sup,
    min_sup_count,
    runs,
    status,
):
    """Build a CSV row for skipped or failed experiment cases."""
    return {
        "algorithm": algorithm_name,
        "dataset": dataset_path,
        "used_transactions": used_transactions,
        "min_sup": min_sup,
        "min_sup_count": min_sup_count,
        "runs": runs,
        "avg_execution_time_sec": "NA",
        "avg_peak_memory_mb": "NA",
        "total_candidates_generated": "NA",
        "total_frequent_itemsets": "NA",
        "candidate_counts_by_level": "NA",
        "frequent_counts_by_level": "NA",
        "status": status,
    }


def save_final_rows_to_csv(rows, output_path):
    """Save final experiment rows with an added status column."""
    output_directory = os.path.dirname(output_path)

    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FINAL_CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def run_final_experiments(
    runs=DEFAULT_RUNS,
    timeout_seconds=DEFAULT_TIMEOUT_SECONDS,
    output_path=str(DEFAULT_OUTPUT_PATH),
):
    """Run safe final report experiments and write status-aware CSV rows."""
    rows = []
    selected_algorithms = get_selected_algorithms("all")

    for plan_item in FINAL_EXPERIMENT_PLAN:
        dataset_path = plan_item["dataset"]

        if not dataset_exists(dataset_path):
            print(f"Skipping missing dataset: {dataset_path}")
            continue

        transactions = load_transactions_with_limit(dataset_path)
        used_transactions = len(transactions)

        print(f"\nRunning dataset: {dataset_path}")
        print(f"Used transactions: {used_transactions}")
        print(
            "Running min_sup values: "
            + ", ".join(str(min_sup) for min_sup in plan_item["min_sups"])
        )

        for min_sup in plan_item["min_sups"]:
            min_sup_count = get_min_support_count(min_sup, used_transactions)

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
        print("No final experiment datasets found. Create benchmark samples first.")
        return rows

    save_final_rows_to_csv(rows, output_path)
    print(f"\nSaved final experiment results to: {output_path}")

    return rows


def main():
    parser = argparse.ArgumentParser(
        description="Run final safe benchmark experiments for report writing."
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
        help="Path where final experiment results should be saved.",
    )

    args = parser.parse_args()
    run_final_experiments(
        runs=args.runs,
        timeout_seconds=args.timeout,
        output_path=args.output,
    )


if __name__ == "__main__":
    main()
