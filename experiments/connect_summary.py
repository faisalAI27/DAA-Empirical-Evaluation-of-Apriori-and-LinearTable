import argparse

from experiments.final_summary import create_final_summary


DEFAULT_INPUT_PATH = "results/connect_safe_results.csv"
DEFAULT_OUTPUT_PATH = "results/connect_safe_summary.csv"


def main():
    parser = argparse.ArgumentParser(
        description="Create a report summary for safe Connect experiments."
    )
    parser.add_argument(
        "--input",
        default=DEFAULT_INPUT_PATH,
        help="Path to Connect safe experiment results.",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT_PATH,
        help="Path where the Connect summary CSV should be saved.",
    )

    args = parser.parse_args()
    create_final_summary(args.input, args.output)


if __name__ == "__main__":
    main()
