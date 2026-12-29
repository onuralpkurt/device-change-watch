# Device Change Watch

A small, offline Python 3 command-line tool that records a baseline for files and directories you explicitly select, then reports added, removed, and changed files. It compares SHA-256 content hashes plus file size and permission mode. Symlinks are skipped; paths in reports are relative and do not include your home-directory path. No daemon, telemetry, network access, or platform monitoring.

## Requirements

Python 3.9+; standard library only.

## Usage

```sh
python3 device_change_watch.py baseline --output ~/.local/state/device-watch.json ~/.ssh ~/.config/example.conf
python3 device_change_watch.py check --baseline ~/.local/state/device-watch.json ~/.ssh ~/.config/example.conf
```

Choose only paths you are authorized to inspect. A baseline is sensitive: it reveals selected filenames and metadata. The program creates it with owner-only permissions (0600 where supported); store it in a private location. A successful unchanged check exits 0, detected changes exit 1, and errors exit 2. Re-run `baseline` deliberately to establish a new baseline.

Selected directories are traversed without following symlinks. A standalone file uses its basename as its report path. Avoid selecting overlapping roots because their relative keys may collide.

## Tests

`python3 -m unittest discover -s tests -v`
