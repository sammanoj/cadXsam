import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.config import settings


class StorageService:
    def __init__(self):
        self.projects_dir = Path(settings.projects_dir)
        self.db_path = self.projects_dir / "cadXsam.db"

    def ensure_dirs(self):
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_conn(self):
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = self._get_conn()
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                prompt TEXT NOT NULL,
                generated_code TEXT,
                stl_path TEXT,
                error TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            );
        """)
        conn.commit()
        conn.close()

    def create_project(self, name: str, description: str = "") -> dict:
        conn = self._get_conn()
        project_id = uuid.uuid4().hex[:12]
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "INSERT INTO projects (id, name, description, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (project_id, name, description, now, now),
        )
        conn.commit()
        project = dict(
            conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        )
        conn.close()
        return project

    def get_project(self, project_id: str) -> dict | None:
        conn = self._get_conn()
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    def list_projects(self) -> list[dict]:
        conn = self._get_conn()
        rows = conn.execute(
            "SELECT p.*, (SELECT COUNT(*) FROM messages m WHERE m.project_id = p.id) as message_count "
            "FROM projects p ORDER BY p.updated_at DESC"
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def update_project(self, project_id: str, name: str = None, description: str = None) -> dict | None:
        conn = self._get_conn()
        now = datetime.now(timezone.utc).isoformat()
        updates = []
        params = []
        if name is not None:
            updates.append("name = ?")
            params.append(name)
        if description is not None:
            updates.append("description = ?")
            params.append(description)
        if updates:
            updates.append("updated_at = ?")
            params.append(now)
            params.append(project_id)
            conn.execute(f"UPDATE projects SET {', '.join(updates)} WHERE id = ?", params)
            conn.commit()
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    def delete_project(self, project_id: str) -> bool:
        conn = self._get_conn()
        conn.execute("DELETE FROM messages WHERE project_id = ?", (project_id,))
        conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        conn.commit()
        deleted = conn.total_changes > 0
        conn.close()
        project_dir = self.projects_dir / project_id
        if project_dir.exists():
            import shutil
            shutil.rmtree(str(project_dir))
        return deleted

    def get_or_create_default_project(self) -> dict:
        projects = self.list_projects()
        if projects:
            return projects[0]
        return self.create_project("Default Project")

    def save_message(self, project_id: str, prompt_text: str, generated_code: str = None,
                     stl_path: str = None, error: str = None) -> dict:
        conn = self._get_conn()
        message_id = uuid.uuid4().hex[:12]
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "INSERT INTO messages (id, project_id, prompt, generated_code, stl_path, error, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (message_id, project_id, prompt_text, generated_code, stl_path, error, now),
        )
        conn.execute("UPDATE projects SET updated_at = ? WHERE id = ?", (now, project_id))
        conn.commit()
        conn.close()
        return {
            "id": message_id,
            "project_id": project_id,
            "prompt": prompt_text,
            "generated_code": generated_code,
            "stl_path": stl_path,
            "error": error,
            "created_at": now,
        }

    def get_messages(self, project_id: str) -> list[dict]:
        conn = self._get_conn()
        rows = conn.execute(
            "SELECT * FROM messages WHERE project_id = ? ORDER BY created_at ASC",
            (project_id,),
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_project_dir(self, project_id: str) -> Path:
        d = self.projects_dir / project_id
        d.mkdir(parents=True, exist_ok=True)
        return d
