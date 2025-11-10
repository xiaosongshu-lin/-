"""Calendar visualization page."""

from __future__ import annotations

import calendar
import datetime as _dt
import tkinter as tk
from tkinter import ttk

from ..app import ApplicationContext


class CalendarPage(ttk.Frame):
    """Display a monthly calendar with record counts."""

    def __init__(self, master: tk.Misc, context: ApplicationContext) -> None:
        super().__init__(master)
        self.context = context
        self.current_month = _dt.date.today().replace(day=1)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        ttk.Button(header, text="◀", command=self.previous_month).pack(side=tk.LEFT)
        self.title_var = tk.StringVar()
        ttk.Label(header, textvariable=self.title_var, font=("TkDefaultFont", 12, "bold")).pack(side=tk.LEFT, expand=True)
        ttk.Button(header, text="▶", command=self.next_month).pack(side=tk.LEFT)

        self.canvas = tk.Canvas(self)
        self.canvas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self.bind_all("<<NichangRecordsUpdated>>", lambda event: self.refresh())
        self.refresh()

    def refresh(self) -> None:
        self.title_var.set(self.current_month.strftime("%B %Y"))
        self._draw_month()

    def previous_month(self) -> None:
        year = self.current_month.year
        month = self.current_month.month - 1
        if month == 0:
            month = 12
            year -= 1
        self.current_month = self.current_month.replace(year=year, month=month, day=1)
        self.refresh()

    def next_month(self) -> None:
        year = self.current_month.year
        month = self.current_month.month + 1
        if month == 13:
            month = 1
            year += 1
        self.current_month = self.current_month.replace(year=year, month=month, day=1)
        self.refresh()

    def _draw_month(self) -> None:
        self.canvas.delete("all")
        width = self.canvas.winfo_width() or self.canvas.winfo_reqwidth()
        height = self.canvas.winfo_height() or 400
        self.canvas.configure(height=height)

        cal = calendar.Calendar()
        weeks = cal.monthdatescalendar(self.current_month.year, self.current_month.month)
        cell_width = width / 7
        cell_height = height / max(len(weeks), 1)

        counts = self._record_counts()

        for row, week in enumerate(weeks):
            for col, day in enumerate(week):
                x1 = col * cell_width
                y1 = row * cell_height
                x2 = x1 + cell_width
                y2 = y1 + cell_height
                fill = "#eceff4" if day.month == self.current_month.month else "#d8dee9"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline="#4c566a")
                self.canvas.create_text(x1 + 5, y1 + 5, anchor="nw", text=str(day.day))
                total = counts.get(day, 0)
                if total:
                    self.canvas.create_text(x2 - 5, y1 + 5, anchor="ne", text=f"{total} records", fill="#5e81ac")

    def _record_counts(self) -> dict[_dt.date, int]:
        counts: dict[_dt.date, int] = {}
        for record in self.context.state.records:
            counts[record.start.date()] = counts.get(record.start.date(), 0) + 1
        return counts
