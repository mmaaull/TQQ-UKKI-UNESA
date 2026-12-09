"""Simulasi dua instance Vercel: proses dan unduh memakai Blob bersama."""

from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.main import app
from backend.app.services import session_store


class FakeBlob:
    class BlobNotFoundError(FileNotFoundError):
        pass

    def __init__(self) -> None:
        self.items: dict[str, tuple[bytes, datetime]] = {}

    def put_blob(self, pathname: str, body: bytes, *, access: str, content_type: str) -> None:
        assert access == "private"
        assert content_type == "application/octet-stream"
        self.items[pathname] = (body, datetime.now(timezone.utc))

    def get_blob(self, pathname: str, *, access: str) -> SimpleNamespace:
        assert access == "private"
        if pathname not in self.items:
            raise self.BlobNotFoundError(pathname)
        return SimpleNamespace(body=self.items[pathname][0])

    def query_blobs(self, *, prefix: str):
        for pathname, (_, uploaded_at) in self.items.items():
            if pathname.startswith(prefix):
                yield SimpleNamespace(pathname=pathname, uploaded_at=uploaded_at)

    def delete_blob(self, pathnames: str | list[str]) -> None:
        for pathname in [pathnames] if isinstance(pathnames, str) else pathnames:
            self.items.pop(pathname, None)


def main() -> None:
    fake = FakeBlob()
    original_blob = session_store._blob
    original_store = os.environ.get("SESSION_STORE")
    original_secret = os.environ.get("CRON_SECRET")
    session_store._blob = lambda: fake
    os.environ["SESSION_STORE"] = "blob"
    os.environ["CRON_SECRET"] = "test-only-secret"
    try:
        client = TestClient(app)
        peserta = (PROJECT_ROOT / "tests/fixtures/input/peserta_testing.xlsx").read_bytes()
        nilai = (PROJECT_ROOT / "tests/fixtures/input/nilai_testing.xlsx").read_bytes()
        response = client.post("/api/rekap/process", files={
            "peserta_file": ("peserta.xlsx", peserta),
            "nilai_file": ("nilai.xlsx", nilai),
        })
        assert response.status_code == 200, response.text
        session_id = response.json()["session_id"]

        # Instance kedua tidak memiliki state Python dari request pertama.
        session_store._sessions.clear()
        assert client.get(f"/api/rekap/{session_id}").status_code == 200
        exported = client.get(f"/api/export/{session_id}/final")
        assert exported.status_code == 200 and exported.content.startswith(b"PK")

        jilid_id = session_store.create_jilid_session(b"excel")
        session_store._jilid_sessions.clear()
        assert session_store.get_jilid_session(jilid_id).excel_bytes == b"excel"
        assert client.get("/api/cron/cleanup").status_code == 401
        path = session_store._path("jilid", jilid_id)
        body, _ = fake.items[path]
        fake.items[path] = (body, datetime.now(timezone.utc) - timedelta(days=2))
        cleanup = client.get("/api/cron/cleanup", headers={"authorization": "Bearer test-only-secret"})
        assert cleanup.status_code == 200 and cleanup.json()["deleted"] == 1
        assert session_store.get_jilid_session(jilid_id) is None
        assert client.get("/api/rekap/not-a-uuid").status_code == 404
        print("Vercel session simulation PASSED.")
    finally:
        session_store._blob = original_blob
        if original_store is None:
            os.environ.pop("SESSION_STORE", None)
        else:
            os.environ["SESSION_STORE"] = original_store
        if original_secret is None:
            os.environ.pop("CRON_SECRET", None)
        else:
            os.environ["CRON_SECRET"] = original_secret


if __name__ == "__main__":
    main()
