"""Tkinter page implementations for the Nichang notebook."""

from __future__ import annotations

from .calendar import CalendarPage
from .management import CategoryManagementPage
from .records import RecordsPage
from .settings import SettingsPage
from .stats import StatsPage
from .timer import TimerPage

__all__ = [
    "CalendarPage",
    "CategoryManagementPage",
    "RecordsPage",
    "SettingsPage",
    "StatsPage",
    "TimerPage",
]
