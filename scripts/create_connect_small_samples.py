from pathlib import Path


SOURCE_DATASET = Path("datasets") / "connect.dat"
SAMPLE_SIZES = [50, 100, 200]


def create_sample(input_path, output_path, limit):
    """Copy the first limit transactions from input_path to output_path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    written_count = 0

    with open(input_path, "r", encoding="utf-8") as input_file:
        with open(output_path, "w", encoding="utf-8") as output_file:
            for line in input_file:
                if written_count >= limit:
                    break

                output_file.write(line)
                written_count += 1

    return written_count


def main():
    if not SOURCE_DATASET.exists():
        print("Missing source dataset: datasets/connect.dat")
        print("Download or place connect.dat in datasets/ before running this script.")
        return

    for sample_size in SAMPLE_SIZES:
        output_path = Path("datasets") / f"connect_{sample_size}.dat"
        written_count = create_sample(SOURCE_DATASET, output_path, sample_size)

        print(f"Created {output_path}")
        print(f"Transactions written: {written_count}")


if __name__ == "__main__":
    main()
