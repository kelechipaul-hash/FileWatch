import hashlib
import json
import argparse
import logging
import fnmatch
import os
import time
from pathlib import Path


def setup_logging():
    logging.basicConfig(
        filename="filewatch.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        encoding="utf-8"
    )


def load_ignore_patterns(config_file):
    default_patterns = [
        "*.tmp",
        ".git",
        "__pycache__",
        "filewatch.log",
        "baseline.json"
    ]

    config_path = Path(config_file)

    if not config_path.is_file():
        return default_patterns

    try:
        with open(config_path, "r", encoding="utf-8") as file:
            config = json.load(file)

        return config.get("ignore_patterns", default_patterns)

    except (json.JSONDecodeError, OSError) as error:
        logging.error("Could not load config: %s", error)
        return default_patterns


def should_ignore(relative_path, patterns):
    parts = Path(relative_path).parts

    for pattern in patterns:
        if fnmatch.fnmatch(relative_path, pattern):
            return True

        if any(fnmatch.fnmatch(part, pattern) for part in parts):
            return True

    return False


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
        logging.error("Could not read %s: %s", path, error)
        print(f"Could not read {path}: {error}")
        return None


def build_snapshot(folder, ignore_patterns):
    snapshot = {}
    folder = Path(folder)

    def handle_walk_error(error):
        logging.error("Folder scanning error: %s", error)

    for root, directories, files in os.walk(
        folder, onerror=handle_walk_error
    ):
        relative_root = Path(root).relative_to(folder)

        directories[:] = [
            directory for directory in directories
            if not should_ignore(
                str(relative_root / directory), ignore_patterns
            )
        ]

        for filename in files:
            path = Path(root) / filename
            relative_path = str(path.relative_to(folder)).replace("\\", "/")

            if should_ignore(relative_path, ignore_patterns):
                continue

            digest = hash_file(path)

            if digest is not None:
                snapshot[relative_path] = digest

    return snapshot


def save_baseline(snapshot, baseline_file):
    with open(baseline_file, "w", encoding="utf-8") as file:
        json.dump(snapshot, file, indent=4)

    print(f"Baseline saved successfully to {baseline_file}")
    logging.info("Baseline saved successfully")


def load_baseline(baseline_file):
    baseline_path = Path(baseline_file)

    if not baseline_path.is_file():
        print("No baseline found. Run the baseline command first.")
        return None

    try:
        with open(baseline_path, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError) as error:
        logging.error("Could not load baseline: %s", error)
        print(f"Could not load baseline: {error}")
        return None


def find_changes(old_snapshot, new_snapshot):
    old_files = set(old_snapshot.keys())
    new_files = set(new_snapshot.keys())

    added = new_files - old_files
    deleted = old_files - new_files

    modified = {
        path for path in old_files & new_files
        if old_snapshot[path] != new_snapshot[path]
    }

    return added, modified, deleted


def display_changes(added, modified, deleted):
    print("\n\033[93mFILEWATCH ALERT: CHANGES DETECTED!\033[0m")
    print("=" * 50)

    for path in sorted(added):
        print(f"\033[92m[ADDED] {path}\033[0m")
        logging.info("ADDED: %s", path)

    for path in sorted(modified):
        print(f"\033[93m[MODIFIED] {path}\033[0m")
        logging.info("MODIFIED: %s", path)

    for path in sorted(deleted):
        print(f"\033[91m[DELETED] {path}\033[0m")
        logging.info("DELETED: %s", path)


def check_changes(current_snapshot, baseline_file):
    baseline = load_baseline(baseline_file)

    if baseline is None:
        return

    added, modified, deleted = find_changes(
        baseline, current_snapshot
    )

    print("\nFILEWATCH - CHANGE DETECTION REPORT")
    print("=" * 50)

    if added or modified or deleted:
        display_changes(added, modified, deleted)
    else:
        print("\nNO CHANGES DETECTED.")


def watch_folder(folder, baseline_file, interval, ignore_patterns):
    baseline = load_baseline(baseline_file)

    if baseline is None:
        return

    print("\nFILEWATCH CONTINUOUS MONITORING")
    print("=" * 50)
    print(f"Monitoring folder: {folder}")
    print(f"Check interval: {interval} seconds")
    print("Press Ctrl+C to stop monitoring.\n")

    logging.info("Continuous monitoring started")

    previous_snapshot = build_snapshot(folder, ignore_patterns)

    added, modified, deleted = find_changes(
        baseline, previous_snapshot
    )

    if added or modified or deleted:
        display_changes(added, modified, deleted)

    try:
        while True:
            time.sleep(interval)

            current_snapshot = build_snapshot(
                folder, ignore_patterns
            )

            added, modified, deleted = find_changes(
                previous_snapshot, current_snapshot
            )

            if added or modified or deleted:
                display_changes(added, modified, deleted)

            previous_snapshot = current_snapshot

    except KeyboardInterrupt:
        logging.info("Monitoring stopped by user")
        print("\n\nFileWatch stopped safely. Goodbye!")


def main():
    parser = argparse.ArgumentParser(
        description="FileWatch - File Integrity Monitor"
    )

    parser.add_argument(
        "command",
        choices=["baseline", "check", "watch"],
        help="Choose baseline, check or watch"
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

    parser.add_argument(
        "--interval",
        type=float,
        default=5,
        help="Monitoring interval in seconds"
    )

    parser.add_argument(
        "--config-file",
        default="config.json",
        help="Location of ignore configuration file"
    )

    args = parser.parse_args()

    setup_logging()

    folder = Path(args.folder)

    if not folder.is_dir():
        print("The monitoring folder was not found.")
        logging.error("Monitoring folder not found: %s", folder)
        return

    if args.interval <= 0:
        print("The monitoring interval must be greater than zero.")
        return

    ignore_patterns = load_ignore_patterns(args.config_file)

    if args.command == "baseline":
        snapshot = build_snapshot(folder, ignore_patterns)
        save_baseline(snapshot, args.baseline_file)

    elif args.command == "check":
        snapshot = build_snapshot(folder, ignore_patterns)
        check_changes(snapshot, args.baseline_file)

    elif args.command == "watch":
        watch_folder(
            folder,
            args.baseline_file,
            args.interval,
            ignore_patterns
        )


if __name__ == "__main__":
    main()