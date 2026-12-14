
# FileWatch - File Integrity Monitor

## Project Overview

FileWatch is a beginner cybersecurity project developed using Python.

It monitors files using SHA-256 hashing and detects changes by comparing current file information against a saved baseline.

## Features

- SHA-256 file hashing
- Recursive folder scanning
- JSON baseline storage
- Detection of added files
- Detection of modified files
- Detection of deleted files
- Automated testing with pytest

## Technologies Used

- Python 3
- hashlib
- pathlib
- JSON
- argparse
- pytest

## Project Structure

FileWatch/
- filewatch.py
- baseline.json
- README.md
- test_folder/
- tests/
  - test_filewatch.py

## How to Use

### 1. Save a baseline

python filewatch.py baseline

### 2. Check for file changes

python filewatch.py check

### 3. Run automated tests

python -m pytest -v

## Testing

The project includes automated tests covering:

- File scanning
- Subfolder scanning
- Baseline saving and loading
- Added file detection
- Modified file detection
- Deleted file detection
- Unchanged files

All seven automated tests passed.

## Learning Outcomes

This project demonstrates practical knowledge of file integrity monitoring, cryptographic hashing, Python file handling, JSON storage and automated testing.

## Author

Kelechi Paul

Cybersecurity Learner | Python | File Integrity Monitoring
