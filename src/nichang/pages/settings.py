"""Settings and export page."""

from __future__ import annotations

import datetime as _dt
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from ..app import ApplicationContext
from ..export import export_log, export_to_csv, export_to_xlsx


class SettingsPage(ttk.Frame):
    """Global configuration for the application."""

    def __init__(self, master: tk.Misc, context: ApplicationContext) -> None:
        super().__init__(master)
        self.context = context

        self.columnconfigure(1, weight=1)

        ttk.Label(self, text="Export directory:").grid(row=0, column=0, sticky="w", padx=10, pady=(15, 5))
        self.export_dir_var = tk.StringVar(value=context.state.settings.export_directory or "")
        entry = ttk.Entry(self, textvariable=self.export_dir_var)
        entry.grid(row=0, column=1, sticky="ew", padx=10, pady=(15, 5))
        ttk.Button(self, text="Browse", command=self._choose_directory).grid(row=0, column=2, padx=10, pady=(15, 5))

        ttk.Label(self, text="Auto save interval (seconds):").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.auto_save_var = tk.StringVar(value=str(context.state.settings.auto_save_interval))
        ttk.Entry(self, textvariable=self.auto_save_var).grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        ttk.Label(self, text="Default category:").grid(row=2, column=0, sticky="w", padx=10, pady=5)
        self.default_category_var = tk.StringVar()
        self.default_category_combo = ttk.Combobox(
            self, textvariable=self.default_category_var, state="readonly"
        )
        self.default_category_combo.grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        self.confirm_var = tk.BooleanVar(value=context.state.settings.confirm_deletions)
        ttk.Checkbutton(self, text="Confirm deletions", variable=self.confirm_var).grid(
            row=3, column=0, columnspan=2, sticky="w", padx=10, pady=5
        )

        ttk.Button(self, text="Save settings", command=self.save_settings).grid(
            row=4, column=0, padx=10, pady=10, sticky="w"
        )

        export_frame = ttk.LabelFrame(self, text="Export")
        export_frame.grid(row=5, column=0, columnspan=3, padx=10, pady=15, sticky="ew")
        export_frame.columnconfigure(1, weight=1)

        ttk.Label(export_frame, text="File name prefix:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.export_prefix_var = tk.StringVar(value="nichang")
        ttk.Entry(export_frame, textvariable=self.export_prefix_var).grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        ttk.Button(export_frame, text="Export CSV", command=self._export_csv).grid(row=1, column=0, padx=5, pady=5)
        ttk.Button(export_frame, text="Export XLSX", command=self._export_xlsx).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(export_frame, text="Export log", command=self._export_log).grid(row=1, column=2, padx=5, pady=5)

        self.bind("<<NichangRecordsUpdated>>", lambda event: self._populate_categories())
        self._populate_categories()

    def _choose_directory(self) -> None:
        directory = filedialog.askdirectory()
        if directory:
            self.export_dir_var.set(directory)

    def _populate_categories(self) -> None:
        values = [category.name for category in self.context.state.categories]
        self.default_category_combo["values"] = values
        if self.context.state.settings.default_category:
            for category in self.context.state.categories:
                if category.id == self.context.state.settings.default_category:
                    self.default_category_var.set(category.name)
                    break

    def save_settings(self) -> None:
        try:
            auto_save = int(self.auto_save_var.get())
        except ValueError:
            messagebox.showerror("Nichang", "Auto save interval must be an integer")
            return

        default_category_id = None
        if self.default_category_var.get():
            for category in self.context.state.categories:
                if category.name == self.default_category_var.get():
                    default_category_id = category.id
                    break

        state = self.context.state.copy()
        state.settings.export_directory = self.export_dir_var.get() or None
        state.settings.auto_save_interval = auto_save
        state.settings.default_category = default_category_id
        state.settings.confirm_deletions = self.confirm_var.get()
        self.context.commit(state)
        messagebox.showinfo("Nichang", "Settings saved")
        self._notify_update()

    # region export helpers
    def _export_path(self, suffix: str) -> Path:
        directory = Path(self.export_dir_var.get() or Path.cwd())
        timestamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"{self.export_prefix_var.get()}-{timestamp}{suffix}"
        return directory / filename

    def _export_csv(self) -> None:
        path = self._export_path(".csv")
        export_to_csv(self.context.state.records, path, categories=self.context.state.categories)
        messagebox.showinfo("Nichang", f"Exported records to {path}")

    def _export_xlsx(self) -> None:
        path = self._export_path(".xlsx")
        output_path = export_to_xlsx(
            self.context.state.records, path, categories=self.context.state.categories
        )
        messagebox.showinfo("Nichang", f"Exported records to {output_path}")

    def _export_log(self) -> None:
        path = self._export_path(".log")
        export_log(self.context.state.records, path, categories=self.context.state.categories)
        messagebox.showinfo("Nichang", f"Exported records to {path}")

    # endregion

    def _notify_update(self) -> None:
        self.winfo_toplevel().event_generate("<<NichangRecordsUpdated>>", when="tail")
