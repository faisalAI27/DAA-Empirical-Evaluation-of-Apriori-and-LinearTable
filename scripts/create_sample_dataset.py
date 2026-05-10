import argparse
from pathlib import Path


def parse_positive_integer(value):
    """Parse a positive integer limit."""
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("limit must be a positive integer") from error

    if number < 1:
        raise argparse.ArgumentTypeError("limit must be a positive integer")

    return number


def create_sample_dataset(input_path, output_path, limit):
    """Copy the first limit transactions from input_path to output_path."""
    output_file_path = Path(output_path)
    output_file_path.parent.mkdir(parents=True, exist_ok=True)
    written_count = 0

    with open(input_path, "r", encoding="utf-8") as input_file:
        with open(output_file_path, "w", encoding="utf-8") as output_file:
            for line in input_file:
                if written_count >= limit:
                    break

                output_file.write(line)
                written_count += 1

    print(f"Created sample dataset: {output_path}")
    print(f"Transactions written: {written_count}")


def main():
    parser = argparse.ArgumentParser(
        description="Create a smaller FIMI dataset from the first N transactions."
    )
    parser.add_argument("--input", required=True, help="Input dataset path.")
    parser.add_argument("--output", required=True, help="Output dataset path.")
    parser.add_argument(
        "--limit",
        required=True,
        type=parse_positive_integer,
        help="Number of transactions to copy.",
    )

    args = parser.parse_args()
    create_sample_dataset(args.input, args.output, args.limit)


if __name__ == "__main__":
    main()
