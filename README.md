# FileWatch – File Integrity Monitor

FileWatch is a Python-based file integrity monitoring project that uses SHA-256 hashing to detect changes in files.

## Week 1: File Hashing
- Implemented SHA-256 file hashing.
- Demonstrated how file changes produce different hashes.

## Week 2: Baseline and Change Detection
- Created and saved file baselines in JSON format.
- Detected added, modified, and deleted files.
- Supported folder scanning, including subfolders.

## Week 3: Continuous Monitoring and Alerts
- Added continuous folder monitoring using a configurable time interval.
- Implemented timestamped logging with Python's logging module.
- Added configurable ignore patterns using config.json.
- Added coloured terminal alerts for detected changes.
- Improved handling of unreadable and disappearing files.
- Added clean shutdown using Ctrl+C.

## Project Files
- `filewatch.py` – Main monitoring application.
- `baseline.json` – Stored file integrity baseline.
- `config.json` – Ignore patterns configuration.
- `filewatch.log` – Monitoring activity log.
- `test_folder/` – Folder used for monitoring tests.

## How to Run

Create a baseline:

```bash
python filewatch.py baseline
```

Check for changes:

```bash
python filewatch.py check
```

Start continuous monitoring:

```bash
python filewatch.py watch --interval 5
```

Stop monitoring using Ctrl+C.

## Technologies
- Python 3
- hashlib
- JSON
- pathlib
- logging
- fnmatch

## Learning Outcome

This project demonstrates file integrity monitoring, change detection, continuous scanning, logging, error handling, and basic security monitoring principles.


## Week 4: Dashboard and Integrity Reports

### Dashboard Features

FileWatch now includes a Streamlit dashboard that displays:

- Recent file integrity changes.
- Counts of added, modified, and deleted files.
- A timeline chart of file change events.
- Filtering of events by change type.
- Downloadable Markdown integrity reports.

### Security Limitations

FileWatch is an educational file integrity monitoring tool. It has limitations:

1. **Baseline tampering:** An attacker who can modify the baseline file may hide unauthorised changes.
   - Risk reduction: Store baseline copies in a protected, separate location and restrict access.

2. **Log tampering:** An attacker with sufficient permissions may modify or delete the monitoring log.
   - Risk reduction: Store logs on a separate protected system or central logging server.

3. **Monitoring interruptions:** FileWatch may miss changes while the monitoring process is stopped.
   - Risk reduction: Run monitoring continuously and configure automatic restart.

4. **Permission restrictions:** The program may not be able to read every protected file.
   - Risk reduction: Use appropriate permissions and review logged access errors.

### Ethical Use

FileWatch is designed for authorised file integrity monitoring, cybersecurity education, and defensive security testing. It should only be used on systems and folders where permission has been granted.
