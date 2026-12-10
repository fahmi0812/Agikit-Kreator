"""Style & character preset loader for Fokus Kreator v3 Lean."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from studio_os.core import STUDIO_ROOT, resolve_safe_path

DEFAULT_STYLE_PRESET = "cyber-forensics"
PRESET_ORDER: tuple[str, ...] = (
    "cyber-forensics",
    "chalk-doodle",
    "paper-comic",
    "retro-console",
    "line-diagram",
)
SAFE_PRESET_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def _presets_root(presets_dir: Path | None = None) -> Path:
    return (presets_dir or (STUDIO_ROOT / "presets")).resolve()


def _validate_preset_id(preset_id: str) -> str:
    clean = str(preset_id or "").strip()
    if not SAFE_PRESET_ID_RE.match(clean):
        raise ValueError(f"Invalid preset_id {preset_id!r} (expected lowercase alphanumeric and hyphens)")
    return clean


def load_preset(
    preset_id: str,
    presets_dir: Path | None = None,
    *,
    expected_kind: str | None = None,
) -> dict[str, Any]:
    """Load and validate a single preset JSON file by ID."""
    clean_id = _validate_preset_id(preset_id)
    root = _presets_root(presets_dir)
    target = resolve_safe_path(root, f"{clean_id}.json")
    if not target.exists():
        raise FileNotFoundError(f"Preset not found: {clean_id}")
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid preset JSON object in {target.name}")
    if expected_kind is not None and data.get("kind") != expected_kind:
        raise ValueError(
            f"Preset {clean_id!r} has kind={data.get('kind')!r}, expected {expected_kind!r}"
        )
    return data


def list_presets(
    presets_dir: Path | None = None,
    *,
    kind: str | None = None,
) -> list[dict[str, Any]]:
    """List valid presets from `studio/presets/`, optionally filtered by `kind` ('style' or 'character')."""
    root = _presets_root(presets_dir)
    if not root.exists():
        return []

    order_index = {pid: idx for idx, pid in enumerate(PRESET_ORDER)}
    items: list[dict[str, Any]] = []
    for path in sorted(root.glob("*.json")):
        if not SAFE_PRESET_ID_RE.match(path.stem):
            continue
        safe_path = resolve_safe_path(root, path.name)
        data = json.loads(safe_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            continue
        if kind is not None and data.get("kind") != kind:
            continue
        items.append(data)

    def _sort_key(item: dict[str, Any]) -> tuple[int, int, str]:
        pid = str(item.get("id") or "")
        item_kind = str(item.get("kind") or "")
        kind_rank = 0 if item_kind == "style" else 1
        style_rank = order_index.get(pid, len(PRESET_ORDER))
        return (kind_rank, style_rank, pid)

    items.sort(key=_sort_key)
    return items
