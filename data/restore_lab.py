"""Create sample data, back it up and verify a restore in a temporary directory."""
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from contextlib import closing

def open_db(path):
    return closing(sqlite3.connect(path))

def copy_database(source, destination):
    with open_db(source) as src, open_db(destination) as dst:
        src.backup(dst)

def run(folder):
    original = folder / "inventory.sqlite"
    backup = folder / "backup.sqlite"
    restored = folder / "restored.sqlite"
    expected = [(1, "web"), (2, "monitor")]
    with open_db(original) as db:
        db.execute("CREATE TABLE services (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        db.executemany("INSERT INTO services VALUES (?, ?)", expected)
        db.commit()
    copy_database(original, backup)
    copy_database(backup, restored)
    with open_db(restored) as db:
        if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise RuntimeError("Integrity check failed")
        if db.execute("SELECT id, name FROM services ORDER BY id").fetchall() != expected:
            raise RuntimeError("Restored data differs from the original sample")
    print("PASS: verified restored schema integrity and both service records")

if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        run(Path(folder))
