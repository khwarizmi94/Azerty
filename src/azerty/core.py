from __future__ import annotations

import hashlib
import json
import os
import shutil
import zipfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath


class UnsafeArchiveError(ValueError):
    """Raised when an archive entry could escape its destination."""


@dataclass(frozen=True)
class InventoryEntry:
    path: str
    size: int
    sha256: str
    modified_at: str


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _timestamp(path: Path) -> str:
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()


def inventory(root: Path) -> list[InventoryEntry]:
    """Inventory regular files without changing them, sorted chronologically."""
    root = root.resolve()
    if not root.is_dir():
        raise FileNotFoundError(root)
    entries = []
    for path in root.rglob("*"):
        if path.is_symlink() or not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        entries.append(InventoryEntry(relative, path.stat().st_size, sha256_file(path), _timestamp(path)))
    return sorted(entries, key=lambda item: (item.modified_at, item.path))


def duplicate_groups(entries: list[InventoryEntry]) -> list[list[InventoryEntry]]:
    groups: dict[str, list[InventoryEntry]] = {}
    for entry in entries:
        groups.setdefault(entry.sha256, []).append(entry)
    return [group for group in groups.values() if len(group) > 1]


def gallery(entries: list[InventoryEntry]) -> list[dict[str, object]]:
    """Return a JSON-safe chronological gallery view."""
    return [asdict(entry) for entry in entries]


def write_inventory(entries: list[InventoryEntry], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(gallery(entries), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _safe_member(name: str) -> PurePosixPath:
    if not name or "\x00" in name:
        raise UnsafeArchiveError("archive entry has an invalid name")
    candidate = PurePosixPath(name)
    if candidate.is_absolute() or any(part in ("", ".", "..") for part in candidate.parts):
        raise UnsafeArchiveError(f"unsafe archive path: {name!r}")
    return candidate


def extract_zip(source: Path, destination: Path, *, max_files: int = 10_000, max_bytes: int = 2_000_000_000) -> None:
    """Safely extract a ZIP, retaining no archive metadata as trusted paths."""
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(source) as archive:
        members = archive.infolist()
        if len(members) > max_files:
            raise UnsafeArchiveError("archive contains too many entries")
        total = 0
        seen: set[str] = set()
        for member in members:
            safe = _safe_member(member.filename)
            if member.is_dir():
                continue
            key = safe.as_posix()
            if key in seen:
                raise UnsafeArchiveError(f"duplicate archive path: {key}")
            seen.add(key)
            if member.flag_bits & 0x1:
                raise UnsafeArchiveError(f"encrypted archive entry is unsupported: {key}")
            total += member.file_size
            if total > max_bytes:
                raise UnsafeArchiveError("archive expands beyond configured limit")
            target = destination.joinpath(*safe.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(member) as input_handle, target.open("xb") as output_handle:
                shutil.copyfileobj(input_handle, output_handle)


def restore(source: Path, entries: list[InventoryEntry], destination: Path) -> None:
    """Restore entries byte-for-byte and verify every resulting digest."""
    destination.mkdir(parents=True, exist_ok=True)
    source = source.resolve()
    for entry in entries:
        source_file = source / Path(entry.path)
        if not source_file.is_file() or source_file.is_symlink():
            raise FileNotFoundError(entry.path)
        target = destination / Path(entry.path)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_file, target)
        actual = sha256_file(target)
        if actual != entry.sha256 or target.stat().st_size != entry.size:
            raise IOError(f"restore verification failed: {entry.path}")


def load_inventory(path: Path) -> list[InventoryEntry]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [InventoryEntry(**item) for item in raw]
