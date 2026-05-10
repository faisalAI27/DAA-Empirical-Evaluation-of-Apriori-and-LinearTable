import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from algorithms.apriori import load_transactions


def format_transaction(transaction):
    """Format one transaction in deterministic FIMI style."""
    return " ".join(str(item) for item in sorted(transaction))


def print_dataset_stats(dataset_path):
    """Print basic statistics for a FIMI-style dataset."""
    transactions = load_transactions(dataset_path)
    transaction_lengths = [len(transaction) for transaction in transactions]
    unique_items = {item for transaction in transactions for item in transaction}

    print(f"Dataset: {dataset_path}")
    print(f"Number of transactions: {len(transactions)}")
    print(f"Number of unique items: {len(unique_items)}")

    if transactions:
        average_length = sum(transaction_lengths) / len(transaction_lengths)
        print(f"Minimum transaction length: {min(transaction_lengths)}")
        print(f"Maximum transaction length: {max(transaction_lengths)}")
        print(f"Average transaction length: {average_length:.2f}")
    else:
        print("Minimum transaction length: 0")
        print("Maximum transaction length: 0")
        print("Average transaction length: 0.00")

    print("First 5 transactions:")

    for transaction in transactions[:5]:
        print(format_transaction(transaction))


def main():
    parser = argparse.ArgumentParser(description="Show FIMI dataset statistics.")
    parser.add_argument(
        "--dataset",
        required=True,
        help="Path to a FIMI-style transaction dataset.",
    )

    args = parser.parse_args()
    print_dataset_stats(args.dataset)


if __name__ == "__main__":
    main()
