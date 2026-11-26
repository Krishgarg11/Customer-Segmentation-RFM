"""Download the UCI Online Retail dataset into dataset/ (needs internet)."""
import io
import urllib.request
import zipfile
from .config import DATASET_DIR

URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
PAGE = "https://archive.ics.uci.edu/dataset/352/online+retail"


def main() -> None:
    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(URL, timeout=120) as resp:
            data = resp.read()
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            zf.extractall(DATASET_DIR)
        print(f"Extracted to {DATASET_DIR}")
    except Exception as exc:
        raise SystemExit(f"Automatic download failed ({exc}).\n"
                         f"Download manually from {PAGE} and place "
                         f"'Online Retail.xlsx' in {DATASET_DIR}")


if __name__ == "__main__":
    main()
