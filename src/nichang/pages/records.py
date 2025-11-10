"""Records page implementation."""

from __future__ import annotations

import datetime as _dt
import tkinter as tk
import uuid
from tkinter import messagebox, ttk
from typing import Optional

from ..app import ApplicationContext
from ..models import Record


class RecordsPage(ttk.Frame):
    """Create, edit, and view tracked records."""

    def __init__(self, master: tk.Misc, context: ApplicationContext) -> None:
        super().__init__(master)
        self.context = context
        self._selected_record: Optional[str] = None

        self._build_ui()
        self._bind_shortcuts()
        self.bind_all("<<NichangRecordsUpdated>>", lambda event: self.refresh())
        self.refresh()

    # region UI construction
    def _build_ui(self) -> None:
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(self)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        sidebar.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(sidebar)
        toolbar.grid(row=0, column=0, sticky="ew")

        ttk.Button(toolbar, text="New", command=self.create_record).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Edit", command=self.edit_record).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Delete", command=self.delete_record).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Undo", command=self.undo).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Redo", command=self.redo).pack(side=tk.LEFT, padx=2)

        self.tree = ttk.Treeview(sidebar, columns=("category", "start", "end"), show="headings")
        self.tree.heading("category", text="Category")
        self.tree.heading("start", text="Start")
        self.tree.heading("end", text="End")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.grid(row=1, column=0, sticky="nsew", pady=(5, 0))

        form = ttk.Frame(self)
        form.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        for idx in range(6):
            form.rowconfigure(idx, weight=0)
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Title:").grid(row=0, column=0, sticky="w")
        self.title_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.title_var).grid(row=0, column=1, sticky="ew")

        ttk.Label(form, text="Category:").grid(row=1, column=0, sticky="w")
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(form, textvariable=self.category_var, state="readonly")
        self.category_combo.grid(row=1, column=1, sticky="ew")

        ttk.Label(form, text="Start:").grid(row=2, column=0, sticky="w")
        self.start_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.start_var).grid(row=2, column=1, sticky="ew")

        ttk.Label(form, text="End:").grid(row=3, column=0, sticky="w")
        self.end_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.end_var).grid(row=3, column=1, sticky="ew")

        ttk.Label(form, text="Notes:").grid(row=4, column=0, sticky="nw")
        self.notes = tk.Text(form, height=6)
        self.notes.grid(row=4, column=1, sticky="nsew")

        ttk.Label(form, text="Tags (comma separated):").grid(row=5, column=0, sticky="w")
        self.tags_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.tags_var).grid(row=5, column=1, sticky="ew")

        action_bar = ttk.Frame(form)
        action_bar.grid(row=6, column=0, columnspan=2, pady=(10, 0), sticky="ew")
        ttk.Button(action_bar, text="Save", command=self.save_record).pack(side=tk.RIGHT)
        ttk.Button(action_bar, text="Revert", command=self.refresh).pack(side=tk.RIGHT, padx=(0, 5))

    def _bind_shortcuts(self) -> None:
        self.bind_all("<Control-n>", lambda event: self.create_record())
        self.bind_all("<Control-s>", lambda event: self.save_record())
        self.bind_all("<Control-z>", lambda event: self.undo())
        self.bind_all("<Control-y>", lambda event: self.redo())

    # endregion

    def refresh(self) -> None:
        self.context.refresh()
        self._populate_categories()
        self._populate_tree()
        self._load_selection()

    # region interactions
    def _populate_tree(self) -> None:
        selected = self._selected_record
        for item in self.tree.get_children():
            self.tree.delete(item)
        categories = {category.id: category.name for category in self.context.state.categories}
        for record in sorted(self.context.state.records, key=lambda record: record.start, reverse=True):
            self.tree.insert(
                "",
                tk.END,
                iid=record.id,
                values=(categories.get(record.category_id, ""), record.start, record.end or "in progress"),
            )
        if selected and self.tree.exists(selected):
            self.tree.selection_set(selected)
            self.tree.focus(selected)

    def _populate_categories(self) -> None:
        values = [category.name for category in self.context.state.categories]
        self.category_combo["values"] = values
        default = self.context.state.find_category(self.context.state.settings.default_category)
        if default and (not self.category_var.get() or self.category_var.get() not in values):
            self.category_var.set(default.name)

    def _category_id_from_name(self, name: str) -> Optional[str]:
        for category in self.context.state.categories:
            if category.name == name:
                return category.id
        return None

    def _category_name_from_id(self, category_id: Optional[str]) -> str:
        for category in self.context.state.categories:
            if category.id == category_id:
                return category.name
        return ""

    def _on_select(self, event: tk.Event) -> None:
        selected = self.tree.selection()
        if not selected:
            self._selected_record = None
            return
        self._selected_record = selected[0]
        self._load_selection()

    def _load_selection(self) -> None:
        if not self._selected_record:
            self.title_var.set("")
            default = self.context.state.find_category(self.context.state.settings.default_category)
            self.category_var.set(default.name if default else "")
            self.start_var.set(_dt.datetime.now().isoformat(timespec="minutes"))
            self.end_var.set("")
            self.notes.delete("1.0", tk.END)
            self.tags_var.set("")
            return
        for record in self.context.state.records:
            if record.id == self._selected_record:
                self.title_var.set(record.title)
                self.category_var.set(self._category_name_from_id(record.category_id))
                self.start_var.set(record.start.isoformat(timespec="minutes"))
                self.end_var.set(record.end.isoformat(timespec="minutes") if record.end else "")
                self.notes.delete("1.0", tk.END)
                self.notes.insert("1.0", record.notes)
                self.tags_var.set(",".join(record.tags))
                break

    def create_record(self) -> None:
        self._selected_record = None
        self._load_selection()
        self.title_var.set("New record")
        self.start_var.set(_dt.datetime.now().isoformat(timespec="minutes"))
        self.focus_set()

    def edit_record(self) -> None:
        if not self._selected_record:
            messagebox.showinfo("Nichang", "Select a record to edit.")
            return
        self._load_selection()

    def save_record(self) -> None:
        try:
            start = _dt.datetime.fromisoformat(self.start_var.get())
        except ValueError:
            messagebox.showerror("Nichang", "Invalid start timestamp.")
            return
        end_value = self.end_var.get().strip()
        if end_value:
            try:
                end = _dt.datetime.fromisoformat(end_value)
            except ValueError:
                messagebox.showerror("Nichang", "Invalid end timestamp.")
                return
        else:
            end = None

        tags = [tag.strip() for tag in self.tags_var.get().split(",") if tag.strip()]
        category_name = self.category_var.get()
        category_id = self._category_id_from_name(category_name)

        state = self.context.state.copy()
        if self._selected_record:
            for idx, record in enumerate(state.records):
                if record.id == self._selected_record:
                    state.records[idx] = Record(
                        id=record.id,
                        title=self.title_var.get(),
                        category_id=category_id,
                        start=start,
                        end=end,
                        notes=self.notes.get("1.0", tk.END).strip(),
                        tags=tags,
                    )
                    break
        else:
            record = Record(
                id=uuid.uuid4().hex,
                title=self.title_var.get() or "Untitled",
                category_id=category_id,
                start=start,
                end=end,
                notes=self.notes.get("1.0", tk.END).strip(),
                tags=tags,
            )
            state.records.append(record)
            self._selected_record = record.id

        self.context.commit(state)
        self.refresh()
        self._notify_update()

    def delete_record(self) -> None:
        if not self._selected_record:
            return
        if self.context.state.settings.confirm_deletions and not messagebox.askyesno(
            "Nichang", "Delete the selected record?"
        ):
            return
        state = self.context.state.copy()
        state.records = [record for record in state.records if record.id != self._selected_record]
        self.context.commit(state)
        self._selected_record = None
        self.refresh()
        self._notify_update()

    def undo(self) -> None:
        state = self.context.storage.undo()
        if state:
            self.context.state = state
            self.refresh()
            self._notify_update()

    def redo(self) -> None:
        state = self.context.storage.redo()
        if state:
            self.context.state = state
            self.refresh()
            self._notify_update()

    # endregion

    def _notify_update(self) -> None:
        toplevel = self.winfo_toplevel()
        toplevel.event_generate("<<NichangRecordsUpdated>>", when="tail")
