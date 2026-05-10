from pathlib import Path

from create_sample_dataset import create_sample_dataset


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = PROJECT_ROOT / "datasets"

SAMPLE_PLAN = {
    "chess": {
        "input_candidates": ["chess.dat"],
        "limits": [500, 1000],
    },
    "connect": {
        "input_candidates": ["connect.dat"],
        "limits": [500, 1000],
    },
    "accidents": {
        "input_candidates": ["accidents.dat", "accident.dat"],
        "limits": [500, 1000],
    },
}


def find_first_existing_dataset(file_names):
    """Return the first existing dataset path from a list of candidate names."""
    for file_name in file_names:
        dataset_path = DATASET_DIR / file_name

        if dataset_path.exists():
            return dataset_path

    return None


def main():
    DATASET_DIR.mkdir(exist_ok=True)

    for dataset_name, config in SAMPLE_PLAN.items():
        input_path = find_first_existing_dataset(config["input_candidates"])

        if input_path is None:
            candidates = ", ".join(config["input_candidates"])
            print(f"{dataset_name}: missing source dataset ({candidates}); skipping.")
            continue

        print(f"{dataset_name}: using source {input_path.relative_to(PROJECT_ROOT)}")

        for limit in config["limits"]:
            output_path = DATASET_DIR / f"{dataset_name}_{limit}.dat"
            create_sample_dataset(str(input_path), str(output_path), limit)


if __name__ == "__main__":
    main()
