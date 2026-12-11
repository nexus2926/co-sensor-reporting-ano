"""Check SHA-256 hashes for the files shipped in this archive."""
import argparse
import hashlib
from pathlib import Path


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path, nargs="?", default=Path("."))
    root = cli.parse_args().root.resolve()
    checks = (root / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in checks:
        expected, relative = line.split("  ", 1)
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            cli.exit(1, f"Missing or invalid path: {relative}\n")
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if expected != actual:
            cli.exit(1, f"Checksum mismatch: {relative}\n")
    print(f"Verified {len(checks)} SHA-256 hashes.")


if __name__ == "__main__":
    main()
