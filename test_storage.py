"""Check startup without opening the developer's user database."""

from contextlib import closing
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


class StorageTests(unittest.TestCase):
    def test_fresh_start_and_restart(self):
        root = Path(__file__).resolve().parent
        env = {**os.environ, "PYTHONPATH": str(root), "SECRET_KEY": "test-only"}
        with tempfile.TemporaryDirectory() as directory:
            def start():
                subprocess.run(
                    [sys.executable, "-c", "from app import app"],
                    cwd=directory, env=env, check=True,
                )

            start()
            database = Path(directory) / "users.db"
            self.assertTrue(database.is_file())
            with closing(sqlite3.connect(database)) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM users").fetchone(), (0,))
                db.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    ("test-account", "placeholder"),
                )
                db.commit()

            start()
            with closing(sqlite3.connect(database)) as db:
                self.assertEqual(
                    db.execute("SELECT username FROM users").fetchall(), [("test-account",)]
                )


if __name__ == "__main__":
    unittest.main()
