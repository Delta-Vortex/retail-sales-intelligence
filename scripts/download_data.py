"""Download the UCI Online Retail workbook and verify its checksum."""
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
WORKBOOK = "Online Retail.xlsx"
SHA256 = "43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d"
TARGET = Path(__file__).resolve().parents[1] / "data" / "raw" / WORKBOOK


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    if TARGET.exists() and digest(TARGET.read_bytes()) == SHA256:
        print(f"Already present, checksum OK: {TARGET}")
        return
    print(f"Downloading {URL}")
    with urllib.request.urlopen(URL, timeout=300) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    data = archive.read(WORKBOOK)
    if digest(data) != SHA256:
        raise SystemExit("Checksum mismatch: the source file differs from the one this project was built on.")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(data)
    print(f"Saved, checksum OK: {TARGET}")


if __name__ == "__main__":
    main()
