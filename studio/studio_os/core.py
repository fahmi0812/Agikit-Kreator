"""Core primitives for Fokus Kreator v3 Lean: Paths, Atomic I/O, and EnvVault."""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STUDIO_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = STUDIO_ROOT.parent

PLACEHOLDER_PATTERNS = ("", "todo", "change_me", "changeme", "replace_me")
SECRET_SEGMENT_DENYLIST = {".env", "kredensial", "credentials.json"}


def now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def resolve_safe_path(base: Path, rel_path: str, *, deny_secrets: bool = True) -> Path:
    """Resolve `rel_path` inside `base`, blocking traversal, absolute paths, and secret files."""
    candidate = Path(rel_path)
    if candidate.is_absolute():
        raise ValueError(f"Path must be relative to {base.name}/, got absolute path: {rel_path}")
    resolved_base = base.resolve()
    resolved_target = (resolved_base / candidate).resolve()
    if not resolved_target.is_relative_to(resolved_base):
        raise ValueError(f"Path traversal rejected (outside {base.name}/): {rel_path}")
    if deny_secrets:
        for part in resolved_target.relative_to(resolved_base).parts:
            low = part.lower()
            if low in SECRET_SEGMENT_DENYLIST or low.startswith(".env") or low.endswith((".token", ".log")):
                raise PermissionError(f"Access to secret/log path denied: {rel_path}")
    return resolved_target


def atomic_write_text(path: Path, content: str) -> None:
    """Atomically write UTF-8 text via a sibling temporary file and os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as fh:
            tmp_path = Path(fh.name)
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def atomic_write_json(path: Path, data: Any) -> None:
    """Atomically serialize JSON with indentation and trailing newline."""
    atomic_write_text(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


class EnvVault:
    """Zero-leak helper for checking and retrieving secrets from env or .env."""

    def __init__(self, env_file: Path | None = None) -> None:
        self.env_file = env_file or (STUDIO_ROOT / ".env")

    @staticmethod
    def _is_placeholder(val: str) -> bool:
        stripped = val.strip()
        low = stripped.lower()
        return low in PLACEHOLDER_PATTERNS or low.startswith("your_") or (stripped.startswith("<") and stripped.endswith(">"))

    def parse_dotenv_status(self) -> dict[str, bool]:
        """Return ONLY whether each key in .env has a non-placeholder value (never exposes values)."""
        status: dict[str, bool] = {}
        if not self.env_file.exists():
            return status
        for raw_line in self.env_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            val = value.strip().strip('"').strip("'").strip()
            status[key.strip()] = not self._is_placeholder(val)
        return status

    def is_configured(self, key: str) -> tuple[bool, str]:
        """Check whether `key` is configured in process env or .env without exposing its value."""
        env_val = os.environ.get(key, "").strip()
        if env_val and not self._is_placeholder(env_val):
            return True, "env"
        if self.parse_dotenv_status().get(key, False):
            return True, "dotenv"
        return False, "missing"

    def get_secret(self, key: str, default: str | None = None) -> str | None:
        """Internal-only secret lookup from process env or .env. NEVER log or print return value."""
        env_val = os.environ.get(key)
        if env_val is not None and env_val.strip() != "" and not self._is_placeholder(env_val):
            return env_val.strip()
        if self.env_file.exists():
            for raw_line in self.env_file.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                if k.strip() == key:
                    cleaned = v.strip().strip('"').strip("'").strip()
                    if cleaned and not self._is_placeholder(cleaned):
                        return cleaned
        return default
