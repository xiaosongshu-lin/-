# Nichang Productivity Toolkit

Nichang is a desktop productivity companion built with Tkinter. It combines time tracking, record management, statistical summaries, and export tooling into a single, notebook-style interface.

## Features

- **Tabbed UI:** A ttk `Notebook` hosts dedicated pages for records, statistics, timers, category management, calendar visualisation, and global settings.
- **Record management:** Create, edit, or delete time tracking records with keyboard shortcuts (`Ctrl+N`, `Ctrl+S`, `Ctrl+Z`, `Ctrl+Y`) and undo/redo powered by an atomic storage layer.
- **Statistics:** Live summaries of time spent per category with a lightweight bar chart for a quick glance at workload distribution.
- **Timer:** A focused work timer that automatically converts sessions into records.
- **Category management:** Maintain colour-coded categories with optional keyboard shortcuts.
- **Calendar view:** Navigate month-by-month to see record counts per day.
- **Settings & export:** Configure defaults and export records to CSV, XLSX (via `openpyxl` if available), or human-readable log files.

## Getting started

### Requirements

- Python 3.11+
- Tkinter (usually bundled with python installers)
- Optional: [`openpyxl`](https://openpyxl.readthedocs.io) for XLSX exports

### Installation

Create a virtual environment and install optional dependencies if desired:

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install openpyxl  # optional, enables native XLSX export
```

### Running the application

The main entry point lives in `src/nichang/main.py`. Run it directly with Python:

```bash
python -m nichang.main --data /path/to/storage.json
```

If the `--data` option is omitted, data is stored in `~/.nichang/storage.json`. The application writes changes atomically and provides undo/redo support even across restarts.

### Project layout

```
src/
└── nichang/
    ├── app.py            # Tkinter application wiring
    ├── main.py           # CLI entry point
    ├── models.py         # Dataclasses describing records, categories, settings
    ├── storage.py        # Atomic persistence with undo/redo history
    ├── export.py         # CSV/XLSX/log export helpers
    └── pages/
        ├── records.py    # Record CRUD UI with keyboard shortcuts
        ├── stats.py      # Statistical summaries and charts
        ├── timer.py      # Focus timer that creates records
        ├── management.py # Category management controls
        ├── calendar.py   # Calendar visualisation of records
        └── settings.py   # Global settings and export controls
```

## Contributing

1. Fork the repository and create a feature branch.
2. Ensure your code is formatted and includes docstrings or comments where useful.
3. Run the application locally to verify the UI behaves as expected.
4. Open a pull request describing the change and any relevant screenshots.

Feedback and enhancements are welcome—feel free to open issues or propose new pages! 
