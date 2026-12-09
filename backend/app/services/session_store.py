"""Sesi lokal di memori; di Vercel disimpan di Vercel Blob privat."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import gzip
import os
import pickle
from threading import RLock
from typing import Any, Dict, Optional
from uuid import UUID, uuid4

import pandas as pd


@dataclass
class RekapSession:
    """Hasil rekap yang diperlukan untuk response dan endpoint export berikutnya."""

    summary: Dict[str, Any]
    results: Dict[str, pd.DataFrame]


@dataclass
class RapikanSession:
    """Hasil mode rapikan sementara untuk preview dan unduhan."""

    preview: pd.DataFrame
    sheet_preview: pd.DataFrame
    excel_bytes: bytes


@dataclass
class JilidSession:
    """Hasil mode rekap pembagian kelas jilid sementara untuk unduhan."""

    excel_bytes: bytes


@dataclass
class TentorSession:
    """Hasil mode pembagian tentor sementara untuk unduhan."""

    excel_bytes: bytes


@dataclass
class KehadiranSession:
    """Hasil mode kehadiran sementara untuk unduhan."""

    excel_bytes: bytes


_sessions: Dict[str, RekapSession] = {}
_rapikan_sessions: Dict[str, RapikanSession] = {}
_jilid_sessions: Dict[str, JilidSession] = {}
_tentor_sessions: Dict[str, TentorSession] = {}
_kehadiran_sessions: Dict[str, KehadiranSession] = {}
_sessions_lock = RLock()
SESSION_PREFIX = "tqq-sessions/v1/"
SESSION_LIFETIME = timedelta(hours=24)


def _use_blob() -> bool:
    return os.getenv("VERCEL") == "1" or os.getenv("SESSION_STORE") == "blob"


def _blob():
    # Impor hanya saat production agar development lokal tidak perlu kredensial Blob.
    from vercel.blob import sync as blob
    return blob


def _path(kind: str, session_id: str) -> str:
    # ID dari URL tidak boleh menjadi pathname Blob arbitrer.
    return f"{SESSION_PREFIX}{kind}/{UUID(session_id)}.bin"


def _save(kind: str, session_id: str, value: Any, local: dict) -> None:
    if not _use_blob():
        with _sessions_lock:
            local[session_id] = value
        return
    payload = (datetime.now(timezone.utc), value)
    _blob().put_blob(
        _path(kind, session_id),
        gzip.compress(pickle.dumps(payload, protocol=pickle.HIGHEST_PROTOCOL)),
        access="private",
        content_type="application/octet-stream",
    )


def _load(kind: str, session_id: str, local: dict) -> Any | None:
    if not _use_blob():
        with _sessions_lock:
            return local.get(session_id)
    try:
        pathname = _path(kind, session_id)
    except ValueError:
        return None
    blob = _blob()
    try:
        result = blob.get_blob(pathname, access="private")
    except FileNotFoundError:
        return None
    # Hanya Blob yang dibuat server sendiri yang dipickle. Store wajib private.
    created_at, value = pickle.loads(gzip.decompress(result.body))
    if datetime.now(timezone.utc) - created_at > SESSION_LIFETIME:
        blob.delete_blob(pathname)
        return None
    return value


def cleanup_expired_sessions() -> int:
    """Hapus Blob sesi yang lebih tua dari TTL; dipanggil oleh Vercel Cron."""
    if not _use_blob():
        return 0
    blob = _blob()
    cutoff = datetime.now(timezone.utc) - SESSION_LIFETIME
    old = [item.pathname for item in blob.query_blobs(prefix=SESSION_PREFIX) if item.uploaded_at < cutoff]
    for offset in range(0, len(old), 1000):
        blob.delete_blob(old[offset:offset + 1000])
    return len(old)


def create_rekap_session(
    summary: Dict[str, Any],
    results: Dict[str, pd.DataFrame],
) -> str:
    """Simpan hasil rekap dan return UUID sesi baru."""
    session_id = str(uuid4())
    _save("rekap", session_id, RekapSession(summary=summary, results=results), _sessions)
    return session_id


def get_rekap_session(session_id: str) -> Optional[RekapSession]:
    """Ambil sesi rekap, atau None bila tidak ditemukan."""
    return _load("rekap", session_id, _sessions)


def create_rapikan_session(
    preview: pd.DataFrame,
    sheet_preview: pd.DataFrame,
    excel_bytes: bytes,
) -> str:
    """Simpan hasil rapikan di memori dan return UUID sesi baru."""
    session_id = str(uuid4())
    _save("rapikan", session_id, RapikanSession(
        preview=preview, sheet_preview=sheet_preview, excel_bytes=excel_bytes,
    ), _rapikan_sessions)
    return session_id


def get_rapikan_session(session_id: str) -> Optional[RapikanSession]:
    """Ambil sesi rapikan dari memori, atau None bila tidak ditemukan."""
    return _load("rapikan", session_id, _rapikan_sessions)


def create_jilid_session(excel_bytes: bytes) -> str:
    """Simpan hasil rekap jilid di memori dan return UUID sesi baru."""
    session_id = str(uuid4())
    _save("jilid", session_id, JilidSession(excel_bytes=excel_bytes), _jilid_sessions)
    return session_id


def get_jilid_session(session_id: str) -> Optional[JilidSession]:
    """Ambil sesi rekap jilid dari memori, atau None bila tidak ditemukan."""
    return _load("jilid", session_id, _jilid_sessions)


def create_tentor_session(excel_bytes: bytes) -> str:
    """Simpan hasil pembagian tentor di memori dan return UUID sesi baru."""
    session_id = str(uuid4())
    _save("tentor", session_id, TentorSession(excel_bytes=excel_bytes), _tentor_sessions)
    return session_id


def get_tentor_session(session_id: str) -> Optional[TentorSession]:
    """Ambil sesi pembagian tentor dari memori, atau None bila tidak ditemukan."""
    return _load("tentor", session_id, _tentor_sessions)


def create_kehadiran_session(excel_bytes: bytes) -> str:
    """Simpan hasil kehadiran di memori dan return UUID sesi baru."""
    session_id = str(uuid4())
    _save("kehadiran", session_id, KehadiranSession(excel_bytes=excel_bytes), _kehadiran_sessions)
    return session_id


def get_kehadiran_session(session_id: str) -> Optional[KehadiranSession]:
    """Ambil sesi kehadiran dari memori, atau None bila tidak ditemukan."""
    return _load("kehadiran", session_id, _kehadiran_sessions)
