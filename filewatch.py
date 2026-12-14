
import hashlib
import json
import argparse
from pathlib import Path


def hash_file(path):
    sha256 = hashlib.sha256()

    try:
        with open(path, "rb") as file:
            while True:
                chunk = file.read(4096)

                if not chunk:
                    break

                sha256.update(chunk)

        return sha256.hexdigest()

    except (FileNotFoundError, PermissionError, OSError) as error:
        print(f"Could not read {path}: {error}")
        return None


def build_snapshot(folder):
    snapshot = {}
    folder = Path(folder)

    for path in folder.rglob("*"):
        if path.is_file():
            digest = hash_file(path)

            if digest is not None:
                relative_path = str(path.relative_to(folder))
                snapshot[relative_path] = digest

    return snapshot


def save_baseline(snapshot, baseline_file):
    with open(baseline_file, "w", encoding="utf-8") as file:
        json.dump(snapshot, file, indent=4)

    print(f"Baseline saved successfully to {baseline_file}")


def load_baseline(baseline_file):
    baseline_path = Path(baseline_file)

    if not baseline_path.is_file():
        print("No baseline found. Run the baseline command first.")
        return None

    try:
        with open(baseline_path, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError) as error:
        print(f"Could not load baseline: {error}")
        return None


def check_changes(current_snapshot, baseline_file):
    baseline = load_baseline(baseline_file)

    if baseline is None:
        return

    baseline_files = set(baseline.keys())
    current_files = set(current_snapshot.keys())

    added = current_files - baseline_files
    deleted = baseline_files - current_files

    modified = {
        path for path in current_files & baseline_files
        if current_snapshot[path] != baseline[path]
    }

    print("\nFILEWATCH - CHANGE DETECTION REPORT")
    print("=" * 50)

    print("\nADDED FILES:")
    if added:
        for path in sorted(added):
            print(f" + {path}")
    else:
        print("None")

    print("\nMODIFIED FILES:")
    if modified:
        for path in sorted(modified):
            print(f" * {path}")
    else:
        print("None")

    print("\nDELETED FILES:")
    if deleted:
        for path in sorted(deleted):
            print(f" - {path}")
    else:
        print("None")

    if not added and not modified and not deleted:
        print("\nNO CHANGES DETECTED.")


def main():
    parser = argparse.ArgumentParser(
        description="FileWatch - File Integrity Monitor"
    )

    parser.add_argument(
        "command",
        choices=["baseline", "check"],
        help="Choose baseline or check"
    )

    parser.add_argument(
        "--folder",
        default="test_folder",
        help="Folder to monitor"
    )

    parser.add_argument(
        "--baseline-file",
        default="baseline.json",
        help="Location of baseline JSON file"
    )

    args = parser.parse_args()

    folder = Path(args.folder)

    if not folder.is_dir():
        print("The test_folder directory was not found.")
        return

    snapshot = build_snapshot(folder)

    if args.command == "baseline":
        save_baseline(snapshot, args.baseline_file)

    elif args.command == "check":
        check_changes(snapshot, args.baseline_file)


if __name__ == "__main__":
    main()
