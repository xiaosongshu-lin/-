"""Export utilities for Nichang."""

from __future__ import annotations

import csv
import datetime as _dt
import itertools
from pathlib import Path
from typing import Iterable, Optional, Sequence

try:  # optional dependency
    import openpyxl
except Exception:  # pragma: no cover - optional dependency
    openpyxl = None  # type: ignore

from .models import Category, Record


def _iter_filtered_records(
    records: Iterable[Record],
    *,
    category: Optional[str] = None,
    start: Optional[_dt.datetime] = None,
    end: Optional[_dt.datetime] = None,
) -> Iterable[Record]:
    for record in records:
        if category and record.category_id != category:
            continue
        if start and record.start < start:
            continue
        if end and (record.end or record.start) > end:
            continue
        yield record


def export_to_csv(
    records: Sequence[Record],
    path: Path,
    *,
    categories: Sequence[Category] = (),
    category: Optional[str] = None,
    start: Optional[_dt.datetime] = None,
    end: Optional[_dt.datetime] = None,
) -> Path:
    """Write the provided records to ``path`` in CSV format."""

    path.parent.mkdir(parents=True, exist_ok=True)
    categories_by_id = {category.id: category.name for category in categories}
    with path.open("w", newline="", encoding="utf8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["title", "category", "start", "end", "duration", "notes", "tags"])
        for record in _iter_filtered_records(records, category=category, start=start, end=end):
            duration = record.duration().total_seconds() / 3600
            writer.writerow(
                [
                    record.title,
                    categories_by_id.get(record.category_id, ""),
                    record.start.isoformat(),
                    record.end.isoformat() if record.end else "",
                    f"{duration:.2f}",
                    record.notes,
                    ",".join(record.tags),
                ]
            )
    return path


def export_to_xlsx(
    records: Sequence[Record],
    path: Path,
    *,
    categories: Sequence[Category] = (),
    category: Optional[str] = None,
    start: Optional[_dt.datetime] = None,
    end: Optional[_dt.datetime] = None,
) -> Path:
    """Export the provided records to an XLSX workbook."""

    if openpyxl is None:
        # fallback to CSV export with a different extension
        csv_path = path.with_suffix(".csv")
        export_to_csv(records, csv_path, categories=categories, category=category, start=start, end=end)
        return csv_path

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Records"
    headers = ["Title", "Category", "Start", "End", "Duration (hours)", "Notes", "Tags"]
    sheet.append(headers)

    categories_by_id = {category.id: category.name for category in categories}
    for record in _iter_filtered_records(records, category=category, start=start, end=end):
        duration = record.duration().total_seconds() / 3600
        sheet.append(
            [
                record.title,
                categories_by_id.get(record.category_id, ""),
                record.start.isoformat(sep=" "),
                record.end.isoformat(sep=" ") if record.end else "",
                round(duration, 2),
                record.notes,
                ",".join(record.tags),
            ]
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)
    return path


def export_log(
    records: Sequence[Record],
    path: Path,
    *,
    categories: Sequence[Category] = (),
    category: Optional[str] = None,
    start: Optional[_dt.datetime] = None,
    end: Optional[_dt.datetime] = None,
) -> Path:
    """Export human readable summaries with grouping by day."""

    path.parent.mkdir(parents=True, exist_ok=True)
    categories_by_id = {category.id: category.name for category in categories}

    def _group_key(record: Record) -> _dt.date:
        return record.start.date()

    sorted_records = sorted(
        _iter_filtered_records(records, category=category, start=start, end=end),
        key=lambda record: (record.start.date(), record.start),
    )

    with path.open("w", encoding="utf8") as handle:
        for day, day_records in itertools.groupby(sorted_records, key=_group_key):
            handle.write(day.strftime("%Y-%m-%d"))
            handle.write("\n" + "-" * 40 + "\n")
            total = 0.0
            for record in day_records:
                duration = record.duration().total_seconds() / 3600
                total += duration
                category_name = categories_by_id.get(record.category_id, "")
                handle.write(
                    f"{record.start:%H:%M} - {record.end:%H:%M if record.end else '…'} | {record.title}"
                    f" [{category_name}] {duration:.2f}h\n"
                )
            handle.write(f"Total: {total:.2f}h\n\n")
    return path
