"""Local filesystem storage backend for running without Backblaze B2."""

import json
import mimetypes
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import quote

from app.config import settings
from app.types import FileMetadata
from app.types.formatting import humanize_bytes


def _bucket_root() -> Path:
    root = Path(settings.local_storage_dir)
    root.mkdir(parents=True, exist_ok=True)
    return root


def resolve_local_path(key: str) -> Path:
    """Resolve an object key inside the local bucket directory safely."""
    root = _bucket_root().resolve()
    target = (root / key).resolve()
    if target == root or root not in target.parents:
        raise ValueError(f"Invalid local storage key: '{key}'")
    return target


def _guess_content_type(key: str) -> str:
    mime, _ = mimetypes.guess_type(key)
    return mime or "application/octet-stream"


def _split_key(key: str) -> tuple[str, str]:
    parts = key.rsplit("/", 1)
    if len(parts) == 2:
        return parts[0] + "/", parts[1]
    return "", parts[0]


def _local_url(key: str) -> str:
    return f"http://localhost:{settings.api_port}/api/local-files?key={quote(key, safe='')}"


def _file_metadata_from_path(path: Path, root: Path) -> FileMetadata:
    key = path.relative_to(root).as_posix()
    stat = path.stat()
    folder, filename = _split_key(key)
    return FileMetadata(
        key=key,
        filename=filename,
        folder=folder,
        size_bytes=stat.st_size,
        size_human=humanize_bytes(stat.st_size),
        content_type=_guess_content_type(key),
        uploaded_at=datetime.fromtimestamp(stat.st_mtime, tz=UTC),
        url=_local_url(key),
    )


def check_connectivity() -> bool:
    try:
        _bucket_root()
        return True
    except Exception:
        return False


def upload_file(file_data: bytes, key: str, content_type: str) -> FileMetadata:
    target = resolve_local_path(key)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(file_data)
    stat = target.stat()
    folder, filename = _split_key(key)
    return FileMetadata(
        key=key,
        filename=filename,
        folder=folder,
        size_bytes=len(file_data),
        size_human=humanize_bytes(len(file_data)),
        content_type=content_type,
        uploaded_at=datetime.fromtimestamp(stat.st_mtime, tz=UTC),
        url=_local_url(key),
    )


def list_files(prefix: str = "") -> list[FileMetadata]:
    root = _bucket_root().resolve()
    results: list[FileMetadata] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        key = path.relative_to(root).as_posix()
        if prefix and not key.startswith(prefix):
            continue
        results.append(_file_metadata_from_path(path, root))
    return results


def get_file_metadata(key: str) -> FileMetadata | None:
    root = _bucket_root().resolve()
    target = resolve_local_path(key)
    if not target.is_file():
        return None
    return _file_metadata_from_path(target, root)


def delete_file(key: str) -> None:
    target = resolve_local_path(key)
    if target.is_file():
        target.unlink()


def get_presigned_url(
    key: str, filename: str | None = None, expires_in: int = 600
) -> str:
    url = _local_url(key)
    if filename:
        url += f"&download=1&filename={quote(filename, safe='')}"
    return url


def get_upload_stats() -> dict:
    root = _bucket_root().resolve()
    files = [p for p in root.rglob("*") if p.is_file()]
    total_size = sum(p.stat().st_size for p in files)
    today = datetime.now(UTC).date()
    uploads_today = sum(
        1
        for p in files
        if datetime.fromtimestamp(p.stat().st_mtime, tz=UTC).date() == today
    )
    return {
        "total_files": len(files),
        "total_size_bytes": total_size,
        "total_size_human": humanize_bytes(total_size),
        "uploads_today": uploads_today,
    }


def get_object_bytes(key: str) -> bytes:
    target = resolve_local_path(key)
    if not target.is_file():
        raise RuntimeError(f"Local object not found for '{key}'")
    return target.read_bytes()


def put_bytes(key: str, data: bytes, content_type: str) -> int:
    target = resolve_local_path(key)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return len(data)


def list_prefix(prefix: str) -> list[dict]:
    root = _bucket_root().resolve()
    contents: list[dict] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        key = path.relative_to(root).as_posix()
        if prefix and not key.startswith(prefix):
            continue
        stat = path.stat()
        contents.append(
            {
                "Key": key,
                "Size": stat.st_size,
                "LastModified": datetime.fromtimestamp(stat.st_mtime, tz=UTC),
            }
        )
    return contents


def read_json(key: str) -> dict | None:
    target = resolve_local_path(key)
    if not target.is_file():
        return None
    return json.loads(target.read_text(encoding="utf-8"))


def write_json(key: str, payload: dict) -> None:
    put_bytes(key, json.dumps(payload).encode("utf-8"), "application/json")


def delete_prefix(prefix: str) -> int:
    if not prefix:
        raise ValueError("delete_prefix requires a non-empty prefix")
    root = _bucket_root().resolve()
    count = 0
    for path in list(root.rglob("*")):
        if not path.is_file():
            continue
        key = path.relative_to(root).as_posix()
        if key.startswith(prefix):
            path.unlink()
            count += 1
    return count


def presign_get(key: str, expires_in: int = 600) -> str:
    return _local_url(key)


def public_url(key: str) -> str | None:
    return _local_url(key)
