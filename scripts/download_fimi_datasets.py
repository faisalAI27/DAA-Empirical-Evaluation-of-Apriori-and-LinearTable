import gzip
import shutil
import urllib.error
import urllib.request
from pathlib import Path


BASE_URLS = [
    "https://www.cs.rpi.edu/~zaki/Workshops/FIMI/data/",
    "https://fimi.uantwerpen.be/data/",
]

DOWNLOAD_TIMEOUT_SECONDS = 8

DATASET_TARGETS = {
    "chess": ["chess.dat", "chess.dat.gz"],
    "connect": ["connect.dat", "connect.dat.gz"],
    "accidents": [
        "accidents.dat",
        "accidents.dat.gz",
        "accident.dat",
        "accident.dat.gz",
    ],
}

DATASET_DIR = Path("datasets")


def download_file(url, destination):
    """Download one URL to a destination path."""
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "fim-project-downloader/1.0"},
    )

    with urllib.request.urlopen(request, timeout=DOWNLOAD_TIMEOUT_SECONDS) as response:
        with open(destination, "wb") as output_file:
            shutil.copyfileobj(response, output_file)


def decompress_gzip(input_path, output_path):
    """Decompress a .gz file into a plain .dat file."""
    with gzip.open(input_path, "rb") as compressed_file:
        with open(output_path, "wb") as output_file:
            shutil.copyfileobj(compressed_file, output_file)


def is_gzip_file(file_path):
    """Return True if a file starts with the gzip magic bytes."""
    with open(file_path, "rb") as file:
        return file.read(2) == b"\x1f\x8b"


def try_download_dataset(dataset_name, candidate_files):
    """Try all known URL patterns for one dataset."""
    DATASET_DIR.mkdir(exist_ok=True)
    final_path = DATASET_DIR / f"{dataset_name}.dat"

    if final_path.exists():
        print(f"{dataset_name}: already exists at {final_path}")
        return True

    for base_url in BASE_URLS:
        for file_name in candidate_files:
            url = base_url + file_name
            temporary_path = DATASET_DIR / f"{dataset_name}.download"

            try:
                print(f"{dataset_name}: trying {url}")
                download_file(url, temporary_path)

                if file_name.endswith(".gz") or is_gzip_file(temporary_path):
                    decompress_gzip(temporary_path, final_path)
                    temporary_path.unlink(missing_ok=True)
                else:
                    shutil.move(str(temporary_path), str(final_path))

                print(f"{dataset_name}: downloaded to {final_path}")
                return True
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                temporary_path.unlink(missing_ok=True)
                print(f"{dataset_name}: failed from {url} ({error})")

    print(
        f"Could not download {dataset_name}. Please download it manually from "
        "the FIMI repository and place it in datasets/."
    )
    return False


def main():
    for dataset_name, candidate_files in DATASET_TARGETS.items():
        try_download_dataset(dataset_name, candidate_files)


if __name__ == "__main__":
    main()
