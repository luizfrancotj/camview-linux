import sqlite3
from pathlib import Path

from PySide6.QtCore import QStandardPaths


class CameraDatabase:
    def __init__(self) -> None:
        base = Path(
            QStandardPaths.writableLocation(
                QStandardPaths.StandardLocation.AppConfigLocation
            )
        )
        base.mkdir(parents=True, exist_ok=True)
        self.path = base / "camview.sqlite3"
        self._init_db()

    def connect(self):
        return sqlite3.connect(self.path)

    def _init_db(self) -> None:
        with self.connect() as con:
            con.execute(
                """
                CREATE TABLE IF NOT EXISTS cameras (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    url TEXT NOT NULL,
                    position INTEGER NOT NULL DEFAULT 0,
                    enabled INTEGER NOT NULL DEFAULT 1
                )
                """
            )

    def list_cameras(self):
        with self.connect() as con:
            rows = con.execute(
                "SELECT id, name, url, position, enabled FROM cameras "
                "WHERE enabled=1 ORDER BY position, id"
            ).fetchall()
        return [
            {
                "id": row[0],
                "name": row[1],
                "url": row[2],
                "position": row[3],
                "enabled": bool(row[4]),
            }
            for row in rows
        ]

    def add_camera(self, name: str, url: str) -> None:
        with self.connect() as con:
            position = con.execute(
                "SELECT COALESCE(MAX(position), -1) + 1 FROM cameras"
            ).fetchone()[0]
            con.execute(
                "INSERT INTO cameras(name, url, position) VALUES (?, ?, ?)",
                (name.strip(), url.strip(), position),
            )

    def delete_camera(self, camera_id: int) -> None:
        with self.connect() as con:
            con.execute("DELETE FROM cameras WHERE id=?", (camera_id,))
