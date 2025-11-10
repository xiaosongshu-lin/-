"""Category management page."""

from __future__ import annotations

import tkinter as tk
import uuid
from tkinter import colorchooser, messagebox, ttk
from typing import Optional

from ..app import ApplicationContext
from ..models import Category


class CategoryManagementPage(ttk.Frame):
    """Manage categories and keyboard shortcuts."""

    def __init__(self, master: tk.Misc, context: ApplicationContext) -> None:
        super().__init__(master)
        self.context = context
        self._selected: Optional[str] = None

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.listbox = tk.Listbox(self)
        self.listbox.grid(row=0, column=0, sticky="ns", padx=(10, 5), pady=10)
        self.listbox.bind("<<ListboxSelect>>", self._on_select)

        form = ttk.Frame(self)
        form.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Name:").grid(row=0, column=0, sticky="w")
        self.name_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.name_var).grid(row=0, column=1, sticky="ew")

        ttk.Label(form, text="Color:").grid(row=1, column=0, sticky="w")
        self.color_var = tk.StringVar(value="#4c566a")
        color_frame = ttk.Frame(form)
        color_frame.grid(row=1, column=1, sticky="w")
        ttk.Entry(color_frame, textvariable=self.color_var, width=10).pack(side=tk.LEFT)
        ttk.Button(color_frame, text="Pick", command=self._pick_color).pack(side=tk.LEFT, padx=5)

        ttk.Label(form, text="Hotkey:").grid(row=2, column=0, sticky="w")
        self.hotkey_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.hotkey_var).grid(row=2, column=1, sticky="ew")

        actions = ttk.Frame(form)
        actions.grid(row=3, column=0, columnspan=2, pady=(10, 0))
        ttk.Button(actions, text="New", command=self.new_category).pack(side=tk.LEFT, padx=5)
        ttk.Button(actions, text="Save", command=self.save_category).pack(side=tk.LEFT, padx=5)
        ttk.Button(actions, text="Delete", command=self.delete_category).pack(side=tk.LEFT, padx=5)

        self.refresh()

    def refresh(self) -> None:
        self.listbox.delete(0, tk.END)
        for category in self.context.state.categories:
            self.listbox.insert(tk.END, category.name)
        if self._selected:
            for index, category in enumerate(self.context.state.categories):
                if category.id == self._selected:
                    self.listbox.selection_set(index)
                    break
        self._load_selection()

    def _on_select(self, event: tk.Event) -> None:
        selection = self.listbox.curselection()
        if not selection:
            self._selected = None
        else:
            self._selected = self.context.state.categories[selection[0]].id
        self._load_selection()

    def _load_selection(self) -> None:
        if not self._selected:
            self.name_var.set("")
            self.color_var.set("#4c566a")
            self.hotkey_var.set("")
            return
        category = self.context.state.find_category(self._selected)
        if category:
            self.name_var.set(category.name)
            self.color_var.set(category.color)
            self.hotkey_var.set(category.hotkey or "")

    def _pick_color(self) -> None:
        color, _ = colorchooser.askcolor(color=self.color_var.get(), title="Choose category color")
        if color:
            self.color_var.set("#%02x%02x%02x" % tuple(int(value) for value in color))

    def new_category(self) -> None:
        self._selected = None
        self._load_selection()
        self.name_var.set("New category")

    def save_category(self) -> None:
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Nichang", "Category name is required")
            return
        state = self.context.state.copy()
        if self._selected:
            for index, category in enumerate(state.categories):
                if category.id == self._selected:
                    state.categories[index] = Category(
                        id=category.id,
                        name=name,
                        color=self.color_var.get(),
                        hotkey=self.hotkey_var.get() or None,
                    )
                    break
        else:
            category = Category(
                id=uuid.uuid4().hex,
                name=name,
                color=self.color_var.get(),
                hotkey=self.hotkey_var.get() or None,
            )
            state.categories.append(category)
            self._selected = category.id
        self.context.commit(state)
        self.refresh()
        self._notify_update()

    def delete_category(self) -> None:
        if not self._selected:
            return
        if not messagebox.askyesno("Nichang", "Delete this category? Associated records will be uncategorized."):
            return
        state = self.context.state.copy()
        state.categories = [category for category in state.categories if category.id != self._selected]
        for record in state.records:
            if record.category_id == self._selected:
                record.category_id = None
        self.context.commit(state)
        self._selected = None
        self.refresh()
        self._notify_update()

    def _notify_update(self) -> None:
        self.winfo_toplevel().event_generate("<<NichangRecordsUpdated>>", when="tail")
