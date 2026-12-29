"""One SQLite connection per thread, so many people can ask at the same time."""
import sqlite3
import threading
from pathlib import Path


class Database:
    def __init__(self, path: Path):
        self.path, self.local = path, threading.local()

    @property
    def connection(self) -> sqlite3.Connection:
        if not hasattr(self.local, "connection"):
            self.local.connection = sqlite3.connect(self.path, timeout=30)
        return self.local.connection

    def __getattr__(self, name: str):  # execute, executemany, executescript...
        return getattr(self.connection, name)

    def __enter__(self):  # "with db:" saves everything, or nothing
        return self.connection.__enter__()

    def __exit__(self, *error):
        return self.connection.__exit__(*error)
