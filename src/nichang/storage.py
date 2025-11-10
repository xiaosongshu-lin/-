"""Persistence helpers with undo/redo support."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import List, Optional

from .models import StorageState


class StorageConflictError(RuntimeError):
    """Raised when the backing file was changed by another process."""


class StorageManager:
    """Manage persistence and history for :class:`StorageState`."""

    def __init__(self, path: Path, *, history_size: int = 50) -> None:
        self.path = path
        self.history_size = history_size
        self.undo_stack: List[StorageState] = []
        self.redo_stack: List[StorageState] = []
        self._last_modified: Optional[float] = None
        self._current_state: Optional[StorageState] = None
        self.path.parent.mkdir(parents=True, exist_ok=True)

    # region lifecycle
    @staticmethod
    def default_path() -> Path:
        return Path.home() / ".nichang" / "storage.json"

    def load(self) -> StorageState:
        if not self.path.exists():
            state = StorageState()
            self._last_modified = None
            self._current_state = state.copy()
            return state

        with self.path.open("r", encoding="utf8") as handle:
            payload = json.load(handle)
        state = StorageState.from_dict(payload)
        self._last_modified = self.path.stat().st_mtime
        self._current_state = state.copy()
        return state

    def save(self, state: StorageState) -> None:
        # conflict detection
        if self.path.exists():
            current_mtime = self.path.stat().st_mtime
            if self._last_modified is not None and current_mtime != self._last_modified:
                raise StorageConflictError(
                    "The storage file was modified outside of the running application."
                )

        # update history
        if self.history_size and self._current_state is not None:
            while len(self.undo_stack) >= self.history_size:
                self.undo_stack.pop(0)
            self.undo_stack.append(self._current_state.copy())
            self.redo_stack.clear()

        self._atomic_write(state.to_dict())
        self._last_modified = self.path.stat().st_mtime
        self._current_state = state.copy()

    # endregion

    # region history helpers
    def undo(self) -> Optional[StorageState]:
        if not self.undo_stack:
            return None
        previous = self.undo_stack.pop()
        if self._current_state is not None:
            self.redo_stack.append(self._current_state.copy())
        self._atomic_write(previous.to_dict())
        self._last_modified = self.path.stat().st_mtime
        self._current_state = previous.copy()
        return self._current_state.copy()

    def redo(self) -> Optional[StorageState]:
        if not self.redo_stack:
            return None
        next_state = self.redo_stack.pop()
        if self._current_state is not None and self.history_size:
            while len(self.undo_stack) >= self.history_size:
                self.undo_stack.pop(0)
            self.undo_stack.append(self._current_state.copy())
        self._atomic_write(next_state.to_dict())
        self._last_modified = self.path.stat().st_mtime
        self._current_state = next_state.copy()
        return self._current_state.copy()

    # endregion

    def _atomic_write(self, payload) -> None:
        tmp_fd, tmp_name = tempfile.mkstemp(dir=str(self.path.parent), suffix=".tmp")
        try:
            with os.fdopen(tmp_fd, "w", encoding="utf8") as handle:
                json.dump(payload, handle, indent=2)
            shutil.move(tmp_name, self.path)
        finally:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
