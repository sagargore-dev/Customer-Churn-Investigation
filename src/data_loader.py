from urllib.request import urlretrieve
import pandas as pd

from src.config import RAW_DIR, DATASET_FILENAME, DATASET_URL, ensure_project_directories

def load_dataset(download_if_missing=True):
    """Load the public IBM Telco sample CSV, downloading it if needed."""
    ensure_project_directories()
    path = RAW_DIR / DATASET_FILENAME

    if not path.exists():
        if not download_if_missing:
            raise FileNotFoundError(
                f"Dataset not found: {path}. Download it from the source in README.md."
            )
        print("Dataset not found. Downloading the public CSV...")
        try:
            urlretrieve(DATASET_URL, path)
        except Exception as exc:
            raise RuntimeError(
                "Dataset download failed. Check your internet connection or "
                "download the CSV manually into data/raw/."
            ) from exc

    try:
        return pd.read_csv(path)
    except Exception as exc:
        raise ValueError(f"Could not read dataset file: {path}") from exc
