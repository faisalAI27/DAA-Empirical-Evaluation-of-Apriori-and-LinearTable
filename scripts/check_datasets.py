import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from algorithms.apriori import load_transactions


DATASET_DIR = PROJECT_ROOT / "datasets"
DATASET_EXTENSIONS = {".txt", ".dat"}


def format_size(size_in_bytes):
    """Return a readable file size."""
    size = float(size_in_bytes)
    units = ["B", "KB", "MB", "GB"]

    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}"

        size = size / 1024


def format_transaction(transaction):
    """Format one transaction in deterministic FIMI style."""
    return " ".join(str(item) for item in sorted(transaction))


def get_dataset_files():
    """Return .txt and .dat dataset files from the datasets directory."""
    if not DATASET_DIR.exists():
        return []

    return sorted(
        path
        for path in DATASET_DIR.iterdir()
        if path.is_file() and path.suffix in DATASET_EXTENSIONS
    )


def print_dataset_summary(dataset_path):
    """Load and print quick statistics for one dataset."""
    transactions = load_transactions(dataset_path)
    transaction_lengths = [len(transaction) for transaction in transactions]
    unique_items = {item for transaction in transactions for item in transaction}

    print(f"\nDataset: {dataset_path.relative_to(PROJECT_ROOT)}")
    print(f"Transactions: {len(transactions)}")
    print(f"Unique items: {len(unique_items)}")

    if transactions:
        average_length = sum(transaction_lengths) / len(transaction_lengths)
        print(f"Min transaction length: {min(transaction_lengths)}")
        print(f"Max transaction length: {max(transaction_lengths)}")
        print(f"Average transaction length: {average_length:.2f}")
    else:
        print("Min transaction length: 0")
        print("Max transaction length: 0")
        print("Average transaction length: 0.00")

    print("First 3 transactions:")

    for transaction in transactions[:3]:
        print(format_transaction(transaction))


def main():
    dataset_files = get_dataset_files()

    if not dataset_files:
        print("No .txt or .dat dataset files found in datasets/.")
        return

    print("Available dataset files:")

    for dataset_path in dataset_files:
        relative_path = dataset_path.relative_to(PROJECT_ROOT)
        file_size = format_size(dataset_path.stat().st_size)
        print(f"- {relative_path} ({file_size})")

    for dataset_path in dataset_files:
        print_dataset_summary(dataset_path)


if __name__ == "__main__":
    main()
