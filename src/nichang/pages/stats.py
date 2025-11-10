"""Statistics page for Nichang."""

from __future__ import annotations

import collections
import tkinter as tk
from tkinter import ttk

from ..app import ApplicationContext


class StatsPage(ttk.Frame):
    """Display statistical summaries and lightweight charts."""

    def __init__(self, master: tk.Misc, context: ApplicationContext) -> None:
        super().__init__(master)
        self.context = context

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 0))
        ttk.Label(header, text="Time per category (hours)", font=("TkDefaultFont", 12, "bold")).pack(
            side=tk.LEFT
        )

        self.tree = ttk.Treeview(self, columns=("hours", "records"), show="headings")
        self.tree.heading("hours", text="Hours")
        self.tree.heading("records", text="Records")
        self.tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        self.chart = tk.Canvas(self, height=200)
        self.chart.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))

        self.bind_all("<<NichangRecordsUpdated>>", lambda event: self.refresh())
        self.refresh()

    def refresh(self) -> None:
        self._populate_table()
        self._draw_chart()

    def _populate_table(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        totals = self._calculate_totals()
        for category_name, summary in totals.items():
            self.tree.insert("", tk.END, iid=category_name, values=(f"{summary['hours']:.2f}", summary["count"]))

    def _calculate_totals(self) -> collections.OrderedDict[str, dict]:
        totals: collections.OrderedDict[str, dict] = collections.OrderedDict()
        categories = {category.id: category.name for category in self.context.state.categories}
        for record in self.context.state.records:
            duration = record.duration().total_seconds() / 3600
            category_name = categories.get(record.category_id, "Uncategorized")
            bucket = totals.setdefault(category_name, {"hours": 0.0, "count": 0})
            bucket["hours"] += duration
            bucket["count"] += 1
        return totals

    def _draw_chart(self) -> None:
        self.chart.delete("all")
        totals = self._calculate_totals()
        if not totals:
            self.chart.create_text(10, 20, anchor="w", text="No data available yet.")
            return

        max_hours = max(summary["hours"] for summary in totals.values())
        width = self.chart.winfo_width() or self.chart.winfo_reqwidth()
        bar_height = 24
        padding = 10
        for index, (category_name, summary) in enumerate(totals.items()):
            hours = summary["hours"]
            bar_width = 0 if max_hours == 0 else (width - 2 * padding) * (hours / max_hours)
            top = padding + index * (bar_height + padding)
            bottom = top + bar_height
            self.chart.create_rectangle(padding, top, padding + bar_width, bottom, fill="#5e81ac")
            self.chart.create_text(padding + 5, top + bar_height / 2, anchor="w", fill="white", text=category_name)
            self.chart.create_text(width - padding, top + bar_height / 2, anchor="e", text=f"{hours:.1f} h")

        total_height = padding + len(totals) * (bar_height + padding)
        self.chart.configure(height=max(200, total_height))
