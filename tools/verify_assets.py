"""Check the files downloaded from this project's release without network access."""
import argparse
import hashlib
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="Fail if any asset is missing.")
    args = parser.parse_args()
    folder = Path(__file__).resolve().parents[1] / "assets"
    manifest = (folder / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    checked = 0
    errors = 0
    for line in manifest:
        expected, name = line.split("  ", 1)
        if name != Path(name).name or not name:
            raise ValueError("Invalid asset name")
        src = folder / name
        if not src.is_file():
            print("MISSING" if args.all else "SKIP", name)
            errors += int(args.all)
            continue
        sha = hashlib.sha256()
        with src.open("rb") as f:
            for data in iter(lambda: f.read(1024 * 1024), b""):
                sha.update(data)
        matches = sha.hexdigest() == expected
        errors += int(not matches)
        checked += 1
        print("OK" if matches else "MISMATCH", name)
    if not checked:
        raise SystemExit("Download at least one release asset to assets/ first.")
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
