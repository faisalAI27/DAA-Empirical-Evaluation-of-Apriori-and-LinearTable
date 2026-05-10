from pathlib import Path
import signal

from experiments.run_experiments import (
    get_selected_algorithms,
    print_experiment_row,
    run_repeated_algorithm_experiment,
    save_rows_to_csv,
)
from experiments.validation import compare_outputs


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULT_PATH = PROJECT_ROOT / "results" / "benchmark_sample_comparison.csv"
RUNS = 3
MAX_SECONDS_PER_ALGORITHM = 5


class BenchmarkTimeoutError(Exception):
    """Raised when one benchmark case exceeds the safety timeout."""

BENCHMARK_PLAN = [
    {
        "name": "chess",
        "datasets": ["datasets/chess_500.dat", "datasets/chess_1000.dat"],
        "min_sups": [0.995, 0.998, 1.0],
    },
    {
        "name": "connect",
        "datasets": ["datasets/connect_500.dat", "datasets/connect_1000.dat"],
        "min_sups": [0.999, 0.9995, 1.0],
    },
    {
        "name": "accidents",
        "datasets": ["datasets/accidents_500.dat", "datasets/accidents_1000.dat"],
        "min_sups": [0.8, 0.9, 0.95],
    },
    {
        "name": "accident",
        "datasets": ["datasets/accident_500.dat", "datasets/accident_1000.dat"],
        "min_sups": [0.8, 0.9, 0.95],
    },
]


def dataset_exists(dataset_path):
    """Check whether a planned sample dataset exists."""
    return (PROJECT_ROOT / dataset_path).exists()


def handle_timeout(signum, frame):
    """Raise a Python exception when the alarm signal fires."""
    raise BenchmarkTimeoutError


def run_with_timeout(function, timeout_seconds):
    """Run a function with a simple POSIX alarm timeout."""
    previous_handler = signal.signal(signal.SIGALRM, handle_timeout)
    signal.setitimer(signal.ITIMER_REAL, timeout_seconds)

    try:
        return function()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)


def run_dataset_experiments(dataset_path, min_sup_values):
    """Run all configured algorithms on one sample dataset."""
    rows = []
    selected_algorithms = get_selected_algorithms("all")

    print(f"\nRunning dataset: {dataset_path}")
    print(
        "Running min_sup values: "
        + ", ".join(str(min_sup) for min_sup in min_sup_values)
    )

    for min_sup in min_sup_values:
        first_results_by_algorithm = {}

        for algorithm_name, algorithm_function in selected_algorithms:
            def run_case():
                return run_repeated_algorithm_experiment(
                    algorithm_name,
                    algorithm_function,
                    dataset_path,
                    min_sup,
                    runs=RUNS,
                )

            try:
                row, first_result = run_with_timeout(
                    run_case, MAX_SECONDS_PER_ALGORITHM
                )
            except BenchmarkTimeoutError:
                print(
                    f"{algorithm_name} | min_sup={min_sup} | "
                    f"skipped after {MAX_SECONDS_PER_ALGORITHM} sec safety timeout"
                )
                continue

            rows.append(row)
            first_results_by_algorithm[algorithm_name] = first_result
            print_experiment_row(row, min_sup)

        if "Apriori" not in first_results_by_algorithm:
            print(f"Validation skipped for min_sup={min_sup}: Apriori did not finish.")
            continue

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

    return rows


def main():
    all_rows = []

    for benchmark in BENCHMARK_PLAN:
        for dataset_path in benchmark["datasets"]:
            if not dataset_exists(dataset_path):
                print(f"Skipping missing dataset: {dataset_path}")
                continue

            dataset_rows = run_dataset_experiments(dataset_path, benchmark["min_sups"])
            all_rows.extend(dataset_rows)

    if not all_rows:
        print("No benchmark sample datasets found. Run scripts/create_benchmark_samples.py first.")
        return

    save_rows_to_csv(all_rows, str(RESULT_PATH))
    print(f"\nSaved benchmark results to: {RESULT_PATH.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
