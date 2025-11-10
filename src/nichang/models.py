"""Data models used by the Nichang application."""

from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, field, replace
from typing import Dict, Iterable, List, Optional


@dataclass
class Category:
    id: str
    name: str
    color: str = "#4c566a"
    hotkey: Optional[str] = None

    def to_dict(self) -> Dict[str, str]:
        return {
            "id": self.id,
            "name": self.name,
            "color": self.color,
            "hotkey": self.hotkey,
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, str]) -> "Category":
        return cls(
            id=payload["id"],
            name=payload["name"],
            color=payload.get("color", "#4c566a"),
            hotkey=payload.get("hotkey"),
        )


@dataclass
class Record:
    id: str
    title: str
    category_id: Optional[str]
    start: _dt.datetime
    end: Optional[_dt.datetime] = None
    notes: str = ""
    tags: List[str] = field(default_factory=list)

    def duration(self) -> _dt.timedelta:
        finish = self.end or _dt.datetime.now(tz=self.start.tzinfo)
        return finish - self.start

    def to_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "title": self.title,
            "category_id": self.category_id,
            "start": self.start.isoformat(),
            "end": self.end.isoformat() if self.end else None,
            "notes": self.notes,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "Record":
        return cls(
            id=payload["id"],
            title=payload.get("title", "Untitled"),
            category_id=payload.get("category_id"),
            start=_dt.datetime.fromisoformat(payload["start"]),
            end=_dt.datetime.fromisoformat(payload["end"]) if payload.get("end") else None,
            notes=payload.get("notes", ""),
            tags=list(payload.get("tags", [])),
        )


@dataclass
class Settings:
    export_directory: Optional[str] = None
    auto_save_interval: int = 300  # seconds
    default_category: Optional[str] = None
    confirm_deletions: bool = True

    def to_dict(self) -> Dict[str, object]:
        return {
            "export_directory": self.export_directory,
            "auto_save_interval": self.auto_save_interval,
            "default_category": self.default_category,
            "confirm_deletions": self.confirm_deletions,
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "Settings":
        return cls(
            export_directory=payload.get("export_directory"),
            auto_save_interval=int(payload.get("auto_save_interval", 300)),
            default_category=payload.get("default_category"),
            confirm_deletions=bool(payload.get("confirm_deletions", True)),
        )


@dataclass
class StorageState:
    records: List[Record] = field(default_factory=list)
    categories: List[Category] = field(default_factory=list)
    settings: Settings = field(default_factory=Settings)

    def to_dict(self) -> Dict[str, object]:
        return {
            "records": [record.to_dict() for record in self.records],
            "categories": [category.to_dict() for category in self.categories],
            "settings": self.settings.to_dict(),
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "StorageState":
        return cls(
            records=[Record.from_dict(item) for item in payload.get("records", [])],
            categories=[Category.from_dict(item) for item in payload.get("categories", [])],
            settings=Settings.from_dict(payload.get("settings", {})),
        )

    def copy(self) -> "StorageState":
        return StorageState(
            records=[replace(record) for record in self.records],
            categories=[replace(category) for category in self.categories],
            settings=replace(self.settings),
        )

    def find_category(self, category_id: Optional[str]) -> Optional[Category]:
        if not category_id:
            return None
        for category in self.categories:
            if category.id == category_id:
                return category
        return None

    def iter_records_for_day(self, day: _dt.date) -> Iterable[Record]:
        for record in self.records:
            if record.start.date() == day:
                yield record
