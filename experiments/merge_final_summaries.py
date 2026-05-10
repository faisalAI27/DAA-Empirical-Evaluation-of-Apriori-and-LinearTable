import argparse
import csv
import os

from experiments.final_summary import SUMMARY_COLUMNS


DEFAULT_INPUTS = [
    "results/final_summary.csv",
    "results/connect_safe_summary.csv",
]
DEFAULT_OUTPUT = "results/final_summary_merged.csv"


def read_summary_rows(input_path):
    """Read summary rows from one CSV file."""
    with open(input_path, "r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def merge_summaries(input_paths, output_path):
    """Merge summary CSV files into one report-ready CSV."""
    merged_rows = []

    for input_path in input_paths:
        if not os.path.exists(input_path):
            print(f"Skipping missing summary: {input_path}")
            continue

        rows = read_summary_rows(input_path)
        merged_rows.extend(rows)
        print(f"Loaded {len(rows)} rows from {input_path}")

    output_directory = os.path.dirname(output_path)

    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=SUMMARY_COLUMNS)
        writer.writeheader()
        writer.writerows(merged_rows)

    print(f"Saved merged summary to: {output_path}")
    print(f"Total rows written: {len(merged_rows)}")

    return merged_rows


def main():
    parser = argparse.ArgumentParser(
        description="Merge final and Connect-safe summary CSV files."
    )
    parser.add_argument(
        "--inputs",
        nargs="+",
        default=DEFAULT_INPUTS,
        help="Summary CSV files to merge.",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help="Path where merged summary should be saved.",
    )

    args = parser.parse_args()
    merge_summaries(args.inputs, args.output)


if __name__ == "__main__":
    main()
