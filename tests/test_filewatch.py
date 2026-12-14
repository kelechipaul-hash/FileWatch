
import json
from pathlib import Path

from filewatch import (
    build_snapshot,
    save_baseline,
    load_baseline,
    check_changes
)


def test_build_snapshot(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    file = folder / "sample.txt"
    file.write_text("Hello World")

    snapshot = build_snapshot(folder)

    assert "sample.txt" in snapshot


def test_subfolder_is_included(tmp_path):
    folder = tmp_path / "test_folder"
    subfolder = folder / "subfolder"
    subfolder.mkdir(parents=True)

    file = subfolder / "sample.txt"
    file.write_text("Subfolder test")

    snapshot = build_snapshot(folder)

    assert "subfolder\\sample.txt" in snapshot


def test_save_and_load_baseline(tmp_path):
    baseline_file = tmp_path / "baseline.json"

    snapshot = {"sample.txt": "abc123"}

    save_baseline(snapshot, baseline_file)

    loaded = load_baseline(baseline_file)

    assert loaded == snapshot


def test_added_file(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    baseline = {"old.txt": "oldhash"}

    (folder / "old.txt").write_text("Old file")
    (folder / "new.txt").write_text("New file")

    snapshot = build_snapshot(folder)

    added = set(snapshot) - set(baseline)

    assert added == {"new.txt"}


def test_modified_file(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    (folder / "sample.txt").write_text("Changed content")

    baseline = {"sample.txt": "oldhash"}

    snapshot = build_snapshot(folder)

    modified = {
        path for path in set(snapshot) & set(baseline)
        if snapshot[path] != baseline[path]
    }

    assert modified == {"sample.txt"}


def test_deleted_file(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    baseline = {"sample.txt": "oldhash"}

    snapshot = build_snapshot(folder)

    deleted = set(baseline) - set(snapshot)

    assert deleted == {"sample.txt"}


def test_unchanged_file(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    (folder / "sample.txt").write_text("Same content")

    snapshot = build_snapshot(folder)

    baseline = snapshot.copy()

    assert snapshot == baseline
