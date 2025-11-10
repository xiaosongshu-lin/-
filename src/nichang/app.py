"""Tkinter application wiring for Nichang."""

from __future__ import annotations

import datetime as _dt
import tkinter as tk
from dataclasses import dataclass, field
from pathlib import Path
from tkinter import ttk
from typing import Dict, Iterable, Optional, Type

from . import __version__
from .models import Category, Record, StorageState
from .storage import StorageManager
from .pages import (
    CalendarPage,
    CategoryManagementPage,
    RecordsPage,
    SettingsPage,
    StatsPage,
    TimerPage,
)


@dataclass
class ApplicationContext:
    """Shared application state injected into individual pages."""

    storage: StorageManager
    state: StorageState = field(default_factory=StorageState)

    def refresh(self) -> None:
        self.state = self.storage.load()

    def commit(self, new_state: StorageState) -> None:
        self.storage.save(new_state)
        self.state = new_state


class NichangApp(tk.Tk):
    """Main Tk application composed of notebook driven pages."""

    pages: Dict[str, tk.Frame]

    def __init__(self, *, data_path: Optional[str] = None, theme: Optional[str] = None) -> None:
        super().__init__()
        self.title(f"Nichang {__version__}")
        self.geometry("1024x768")

        storage_path = Path(data_path) if data_path else StorageManager.default_path()
        self.context = ApplicationContext(StorageManager(storage_path))
        self.context.refresh()

        self._setup_styles(theme)
        self._setup_notebook()
        self._register_pages()

    # region setup helpers
    def _setup_styles(self, theme: Optional[str]) -> None:
        style = ttk.Style(self)
        if theme and theme in style.theme_names():
            style.theme_use(theme)
        else:  # best effort: prefer the system default theme
            try:
                style.theme_use(style.theme_use())
            except tk.TclError:
                style.theme_use("default")

    def _setup_notebook(self) -> None:
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        self.pages = {}

    def _register_pages(self) -> None:
        page_types: Iterable[tuple[str, Type[tk.Frame]]] = (
            ("Records", RecordsPage),
            ("Statistics", StatsPage),
            ("Timer", TimerPage),
            ("Management", CategoryManagementPage),
            ("Calendar", CalendarPage),
            ("Settings", SettingsPage),
        )
        for name, page_type in page_types:
            frame = page_type(self.notebook, self.context)
            self.notebook.add(frame, text=name)
            self.pages[name] = frame

    # endregion

    # region convenience API used by pages
    def add_record(self, record: Record) -> None:
        state = self.context.state.copy()
        state.records.append(record)
        self.context.commit(state)

    def update_record(self, record_id: str, **updates) -> None:
        state = self.context.state.copy()
        for idx, record in enumerate(state.records):
            if record.id == record_id:
                for key, value in updates.items():
                    setattr(record, key, value)
                state.records[idx] = record
                self.context.commit(state)
                return
        raise KeyError(record_id)

    def delete_record(self, record_id: str) -> None:
        state = self.context.state.copy()
        state.records = [rec for rec in state.records if rec.id != record_id]
        self.context.commit(state)

    def add_category(self, category: Category) -> None:
        state = self.context.state.copy()
        state.categories.append(category)
        self.context.commit(state)

    def update_category(self, category_id: str, **updates) -> None:
        state = self.context.state.copy()
        for idx, category in enumerate(state.categories):
            if category.id == category_id:
                for key, value in updates.items():
                    setattr(category, key, value)
                state.categories[idx] = category
                self.context.commit(state)
                return
        raise KeyError(category_id)

    def delete_category(self, category_id: str) -> None:
        state = self.context.state.copy()
        state.categories = [cat for cat in state.categories if cat.id != category_id]
        for record in state.records:
            if record.category_id == category_id:
                record.category_id = None
        self.context.commit(state)

    def update_settings(self, **updates) -> None:
        state = self.context.state.copy()
        for key, value in updates.items():
            setattr(state.settings, key, value)
        self.context.commit(state)

    # endregion

    def notify(self, message: str) -> None:
        """Display a short status message in the window title."""

        timestamp = _dt.datetime.now().strftime("%H:%M:%S")
        self.title(f"Nichang {__version__} – {timestamp} – {message}")
