"""Cross-OS zero-dependency stdlib kernel for Agikit Kreator.

Supports Python >=3.9 using pure standard library modules so `scripts/install.py`,
`studio/tools/doctor.py`, and Standalone Anywhere mode share one source of truth.
"""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import os
import platform
import re
import shutil
import sys
from pathlib import Path
from typing import Any

PLUGIN_ID = "agikit-kreator"
LEGACY_PLUGIN_ID = "fokus-kreator-studio"
BUNDLED_PLUGIN_ROOT = Path(__file__).resolve().parent.parent
BUNDLED_TEMPLATES_DIR = BUNDLED_PLUGIN_ROOT / "templates"
VIDEO_EXTENSIONS = (".mp4", ".mov", ".mkv", ".webm")
DEFAULT_TREND_TTL_DAYS = 30
IGNORED_TREE_NAMES = {"__pycache__", ".DS_Store", "Thumbs.db"}
WINDOWS_RESERVED_NAMES = {
    "con",
    "prn",
    "aux",
    "nul",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
}


def load_content_bank_header(templates_dir: Path | None = None) -> str:
    """Load canonical 19-column CSV header from CONTENT-BANK.template.csv."""
    candidates: list[Path] = []
    if templates_dir is not None:
        candidates.append(templates_dir / "CONTENT-BANK.template.csv")
    candidates.append(BUNDLED_TEMPLATES_DIR / "CONTENT-BANK.template.csv")

    for candidate in candidates:
        if candidate.is_file():
            text = candidate.read_text(encoding="utf-8")
            first_line = text.splitlines()[0] if text.splitlines() else ""
            if first_line:
                return first_line + "\n"
    raise FileNotFoundError("CONTENT-BANK.template.csv missing from plugin templates")


def detect_wsl(system: str) -> bool:
    """Return True when running inside Windows Subsystem for Linux."""
    if system != "Linux":
        return False
    try:
        proc_ver = Path("/proc/version").read_text(encoding="utf-8", errors="ignore").lower()
    except OSError:
        return False
    return "microsoft" in proc_ver or "wsl" in proc_ver


def detect_package_manager(system: str) -> str | None:
    """Detect the primary OS package manager without running subprocesses."""
    candidates = {
        "Linux": ("apt-get", "dnf", "pacman", "zypper"),
        "Darwin": ("brew",),
        "Windows": ("winget", "choco", "scoop"),
    }.get(system, ())
    for name in candidates:
        if shutil.which(name):
            return name
    return None


def os_fix_commands(system: str, pkg_mgr: str | None = None) -> dict[str, str]:
    """Return OS-native recovery commands for uv, Python 3.12, and ffmpeg."""
    if system == "Windows":
        if pkg_mgr == "choco":
            ffmpeg_cmd = "choco install ffmpeg -y"
        elif pkg_mgr == "scoop":
            ffmpeg_cmd = "scoop install ffmpeg"
        else:
            ffmpeg_cmd = "winget install -e --id Gyan.FFmpeg"
        return {
            "uv": 'powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"',
            "python_3_12": "uv python install 3.12",
            "ffmpeg": ffmpeg_cmd,
        }
    if system == "Darwin":
        return {
            "uv": "brew install uv" if pkg_mgr == "brew" else "curl -LsSf https://astral.sh/uv/install.sh | sh",
            "python_3_12": "uv python install 3.12",
            "ffmpeg": "brew install ffmpeg",
        }
    if pkg_mgr == "dnf":
        ffmpeg_cmd = "sudo dnf install -y ffmpeg"
    elif pkg_mgr == "pacman":
        ffmpeg_cmd = "sudo pacman -S --noconfirm ffmpeg"
    elif pkg_mgr == "zypper":
        ffmpeg_cmd = "sudo zypper install -y ffmpeg"
    else:
        ffmpeg_cmd = "sudo apt-get update && sudo apt-get install -y ffmpeg"
    return {
        "uv": "curl -LsSf https://astral.sh/uv/install.sh | sh",
        "python_3_12": "uv python install 3.12",
        "ffmpeg": ffmpeg_cmd,
    }


def resolve_plugins_dir(plugins_dir: Path | None = None) -> Path | None:
    """Resolve Antigravity global plugins directory safely across OSes."""
    if plugins_dir is not None:
        return plugins_dir.expanduser().resolve()
    try:
        return (Path.home() / ".gemini" / "config" / "plugins").resolve()
    except RuntimeError:
        return None


def detect_platform(
    plugins_dir: Path | None = None,
    system_override: str | None = None,
) -> dict[str, Any]:
    """Return structured platform, package manager, and plugin path details."""
    system = system_override or platform.system()
    is_wsl = detect_wsl(system)
    pkg_mgr = detect_package_manager(system)
    resolved_plugins = resolve_plugins_dir(plugins_dir)
    info: dict[str, Any] = {
        "system": system,
        "release": platform.release(),
        "machine": platform.machine(),
        "is_wsl": is_wsl,
        "package_manager": pkg_mgr,
        "antigravity_plugins_dir": str(resolved_plugins) if resolved_plugins is not None else None,
    }
    if is_wsl and Path("/mnt/c/Users").is_dir():
        info["wsl_windows_note"] = (
            "WSL2 detected; pass --plugins-dir '/mnt/c/Users/<WinUser>/.gemini/config/plugins' "
            "if running Windows Antigravity GUI outside WSL."
        )
    return info


def parse_semver(version: str | None) -> tuple[int, int, int]:
    """Parse a semantic version string safely for downgrade protection."""
    if not isinstance(version, str):
        return (0, 0, 0)
    parts = re.findall(r"\d+", version)[:3]
    nums = [int(p) for p in parts]
    while len(nums) < 3:
        nums.append(0)
    return (nums[0], nums[1], nums[2])


def read_plugin_version(plugin_dir: Path | None) -> str | None:
    """Read plugin.json version safely without raising."""
    if plugin_dir is None:
        return None
    manifest = plugin_dir / "plugin.json"
    if not manifest.is_file():
        return None
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(data, dict) and isinstance(data.get("version"), str):
        return data["version"]
    return None


def tree_digest(root: Path) -> dict[str, str]:
    """Compute sorted relative-path SHA-256 map ignoring OS/Python cache junk."""
    if not root.is_dir():
        return {}
    digest: dict[str, str] = {}
    for item in sorted(root.rglob("*")):
        if any(part in IGNORED_TREE_NAMES for part in item.parts):
            continue
        if item.name.endswith((".pyc", ".pyo")):
            continue
        rel = item.relative_to(root).as_posix()
        if item.is_symlink():
            digest[rel] = f"symlink:{os.readlink(item)}"
        elif item.is_file():
            digest[rel] = hashlib.sha256(item.read_bytes()).hexdigest()
    return digest


def _has_valid_plugin_files(plugin_dir: Path | None) -> bool:
    if plugin_dir is None or not plugin_dir.is_dir() or plugin_dir.is_symlink():
        return False
    manifest_path = plugin_dir / "plugin.json"
    skill_path = plugin_dir / "skills" / PLUGIN_ID / "SKILL.md"
    if not (manifest_path.is_file() and skill_path.is_file()):
        return False
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(data, dict) and data.get("name") == PLUGIN_ID


def inspect_installed_plugin(
    plugin_dst: Path | None,
    plugin_src: Path | None = None,
) -> dict[str, Any]:
    """Inspect installed plugin integrity and detect stale copies vs source."""
    source_ver = read_plugin_version(plugin_src)
    installed_ver = read_plugin_version(plugin_dst)
    if not _has_valid_plugin_files(plugin_dst):
        return {
            "status": "MISSING",
            "ok": False,
            "installed_version": installed_ver,
            "source_version": source_ver,
            "detail": f"{PLUGIN_ID} not installed" if plugin_dst is None else f"missing or invalid at {plugin_dst}",
        }
    assert plugin_dst is not None
    if plugin_src is not None and plugin_src.is_dir() and tree_digest(plugin_src) != tree_digest(plugin_dst):
        return {
            "status": "OUTDATED",
            "ok": False,
            "installed_version": installed_ver,
            "source_version": source_ver,
            "detail": (
                f"{plugin_dst} (outdated: installed v{installed_ver or '?'} "
                f"vs source v{source_ver or '?'})"
            ),
        }
    return {
        "status": "OK",
        "ok": True,
        "installed_version": installed_ver,
        "source_version": source_ver,
        "detail": str(plugin_dst),
    }


def sync_plugin_clean(
    src_dir: Path,
    dst_dir: Path,
    *,
    allow_downgrade: bool = False,
) -> tuple[bool, str | None]:
    """Clean-copy plugin bundle via sibling staging dir without symlinks."""
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Plugin source directory missing: {src_dir}")

    if not dst_dir.is_symlink() and dst_dir.exists():
        if tree_digest(src_dir) == tree_digest(dst_dir):
            return (False, None)
        installed_ver = read_plugin_version(dst_dir)
        source_ver = read_plugin_version(src_dir)
        if not allow_downgrade and parse_semver(installed_ver) > parse_semver(source_ver):
            return (
                False,
                f"skipped downgrade: installed v{installed_ver} > source v{source_ver}",
            )

    dst_dir.parent.mkdir(parents=True, exist_ok=True)
    staging_dir = dst_dir.parent / f".{dst_dir.name}.staging.{os.getpid()}"
    if staging_dir.exists():
        shutil.rmtree(staging_dir)

    ignore_fn = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store", "Thumbs.db")
    try:
        shutil.copytree(src_dir, staging_dir, symlinks=False, ignore=ignore_fn)
        if dst_dir.is_symlink():
            dst_dir.unlink()
        elif dst_dir.exists():
            shutil.rmtree(dst_dir)
        os.replace(staging_dir, dst_dir)
    except Exception:
        if staging_dir.exists():
            shutil.rmtree(staging_dir, ignore_errors=True)
        raise
    return (True, None)


def remove_legacy_plugin(plugins_dir: Path | None) -> str | None:
    """Remove legacy fokus-kreator-studio plugin copy or symlink if present."""
    if plugins_dir is None:
        return None
    legacy_dst = plugins_dir / LEGACY_PLUGIN_ID
    if legacy_dst.is_symlink():
        legacy_dst.unlink()
        return f"removed legacy symlink {legacy_dst}"
    if legacy_dst.exists():
        shutil.rmtree(legacy_dst)
        return f"removed legacy plugin {legacy_dst}"
    return None


def sanitize_ref_slug(raw: str) -> str:
    """Return a cross-OS safe slug for reference breakdown folders."""
    cleaned = re.sub(r"[^a-z0-9_-]+", "-", (raw or "").strip().lower()).strip("-_")
    cleaned = re.sub(r"-{2,}", "-", cleaned)[:40].strip("-_")
    if not cleaned or not cleaned[0].isalnum() or cleaned in WINDOWS_RESERVED_NAMES:
        cleaned = f"ref_{cleaned or 'video'}"
    return cleaned[:40]


def ensure_workspace_files(
    data_root: Path,
    *,
    mode: str = "full_studio",
    templates_dir: Path | None = None,
) -> list[str]:
    """Ensure required studio/standalone folders and non-empty CONTENT-BANK.csv exist."""
    repaired: list[str] = []
    subdirs = ("episodes", "projects", "assets") if mode == "full_studio" else ("episodes",)
    prefix = "studio/" if mode == "full_studio" else ""
    for rel_dir in subdirs:
        target = data_root / rel_dir
        if not target.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            repaired.append(f"created {prefix}{rel_dir}/")
        if mode == "full_studio":
            keep = target / ".gitkeep"
            if not keep.exists():
                keep.write_text("", encoding="utf-8")

    bank_path = data_root / "CONTENT-BANK.csv"
    if not bank_path.is_file() or bank_path.stat().st_size == 0:
        bank_path.write_text(load_content_bank_header(templates_dir), encoding="utf-8")
        repaired.append(f"restored {prefix}CONTENT-BANK.csv")
    return repaired


def _safe_read_json_dict(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _dir_size_mb(root: Path) -> float:
    if not root.is_dir():
        return 0.0
    total = 0
    for item in root.rglob("*"):
        if item.is_file() and not item.is_symlink():
            try:
                total += item.stat().st_size
            except OSError:
                continue
    return round(total / (1024 * 1024), 2)


def inspect_trend_bank(
    data_root: Path,
    *,
    today: date | None = None,
) -> dict[str, Any]:
    """Inspect local 30-day trend bank freshness (read-only, stdlib only)."""
    trend_path = data_root / "trend-bank.local.md"
    if not trend_path.is_file():
        return {
            "status": "missing",
            "path": str(trend_path),
            "updated_at": None,
            "age_days": None,
            "ttl_days": DEFAULT_TREND_TTL_DAYS,
        }

    ref_today = today or date.today()
    try:
        with trend_path.open("r", encoding="utf-8", errors="ignore") as fh:
            head_lines = [fh.readline() for _ in range(30)]
        head = "".join(head_lines)
    except OSError:
        return {
            "status": "stale",
            "path": str(trend_path),
            "updated_at": None,
            "age_days": None,
            "ttl_days": DEFAULT_TREND_TTL_DAYS,
        }

    ttl_days = DEFAULT_TREND_TTL_DAYS
    ttl_match = re.search(r"(?im)^\s*ttl_days\s*:\s*(\d+)\s*$", head)
    if ttl_match:
        parsed_ttl = int(ttl_match.group(1))
        if 1 <= parsed_ttl <= 365:
            ttl_days = parsed_ttl

    date_match = re.search(r"(?im)^\s*updated_at\s*:\s*['\"]?(\d{4}-\d{2}-\d{2})['\"]?\s*$", head)
    if not date_match:
        return {
            "status": "stale",
            "path": str(trend_path),
            "updated_at": None,
            "age_days": None,
            "ttl_days": ttl_days,
        }

    raw_date = date_match.group(1)
    try:
        updated_date = date.fromisoformat(raw_date)
    except ValueError:
        return {
            "status": "stale",
            "path": str(trend_path),
            "updated_at": None,
            "age_days": None,
            "ttl_days": ttl_days,
        }

    raw_age = (ref_today - updated_date).days
    if -1 <= raw_age <= ttl_days:
        status = "fresh"
        age_days = max(0, raw_age)
    else:
        status = "stale"
        age_days = raw_age

    return {
        "status": status,
        "path": str(trend_path),
        "updated_at": raw_date,
        "age_days": age_days,
        "ttl_days": ttl_days,
    }


def probe_workspace(
    workspace_root: Path,
    *,
    studio_root: Path | None = None,
    global_profile_path: Path | None = None,
    today: date | None = None,
) -> dict[str, Any]:
    """Read-only stage-0 probe for mode, creator profile, and reference breakdowns.

    Never reads `.env*` or credential files. Safe when HOME is unset.
    """
    resolved_ws = workspace_root.resolve()
    if studio_root is not None:
        mode = "full_studio"
        data_root = studio_root.resolve()
    elif (resolved_ws / "studio" / "pyproject.toml").is_file():
        mode = "full_studio"
        data_root = (resolved_ws / "studio").resolve()
    else:
        mode = "standalone"
        data_root = resolved_ws

    episodes_dir = data_root / "episodes"
    projects_dir = data_root / "projects"

    recent_episodes: list[str] = []
    latest_ep_payload: dict[str, Any] | None = None
    if episodes_dir.is_dir():
        ep_files = sorted(episodes_dir.glob("*/episode.json"))
        recent_episodes = [p.parent.name for p in ep_files[-10:]]
        for ep_file in reversed(ep_files):
            payload = _safe_read_json_dict(ep_file)
            if payload is not None:
                latest_ep_payload = payload
                break

    projects: list[str] = []
    if projects_dir.is_dir():
        projects = sorted(p.parent.name for p in projects_dir.glob("*/BIBLE.md"))

    # 3-tier zero-re-setup creator profile detection
    local_profile_path = data_root / "creator-profile.json"
    local_profile = _safe_read_json_dict(local_profile_path)
    if global_profile_path is None:
        try:
            global_profile_path = Path.home() / ".agikit-kreator" / "profile.json"
        except RuntimeError:
            global_profile_path = None
    global_profile = _safe_read_json_dict(global_profile_path) if global_profile_path is not None else None

    if local_profile is not None and local_profile.get("status") == "locked":
        creator_profile: dict[str, Any] = {
            "status": "locked",
            "source": str(local_profile_path),
            "summary": {
                "channel_name": local_profile.get("channel_name", ""),
                "creator_goal": local_profile.get("creator_goal", ""),
                "niche": local_profile.get("niche", ""),
                "language": local_profile.get("language", ""),
                "default_aspect": local_profile.get("default_aspect", ""),
                "default_style_preset": local_profile.get("default_style_preset", ""),
                "character_mode": local_profile.get("character_mode", ""),
                "default_characters": local_profile.get("default_characters", []),
                "default_path": local_profile.get("default_path", "A"),
            },
        }
    elif latest_ep_payload is not None or projects:
        char_id = ""
        chars = latest_ep_payload.get("characters") if isinstance(latest_ep_payload, dict) else None
        if isinstance(chars, list) and chars and isinstance(chars[0], dict):
            char_id = str(chars[0].get("preset_id") or chars[0].get("id") or "")
        creator_profile = {
            "status": "inferred_from_episodes",
            "latest_episode_id": latest_ep_payload.get("episode_id") if isinstance(latest_ep_payload, dict) else None,
            "inferred_defaults": {
                "default_style_preset": latest_ep_payload.get("style_preset") if isinstance(latest_ep_payload, dict) else None,
                "default_aspect": latest_ep_payload.get("aspect_ratio") if isinstance(latest_ep_payload, dict) else None,
                "default_character": char_id or None,
            },
        }
    elif global_profile is not None and global_profile.get("status") == "locked":
        creator_profile = {
            "status": "global_available",
            "source": str(global_profile_path),
            "summary": {
                "channel_name": global_profile.get("channel_name", ""),
                "creator_goal": global_profile.get("creator_goal", ""),
                "niche": global_profile.get("niche", ""),
                "language": global_profile.get("language", ""),
                "default_aspect": global_profile.get("default_aspect", ""),
                "default_style_preset": global_profile.get("default_style_preset", ""),
                "character_mode": global_profile.get("character_mode", ""),
                "default_characters": global_profile.get("default_characters", []),
                "default_path": global_profile.get("default_path", "A"),
            },
        }
    else:
        creator_profile = {"status": "missing"}

    # Auto-folder reference breakdown scanner
    refs_dir = data_root / "intake" / "references"
    ready_blueprints: list[dict[str, Any]] = []
    pending_references: list[dict[str, Any]] = []
    if refs_dir.is_dir():
        for entry in sorted(refs_dir.iterdir()):
            if entry.is_dir():
                bd = entry / "breakdown.md"
                if bd.is_file():
                    sheet = entry / "sheet12.jpg"
                    if not sheet.is_file():
                        sheet = entry / "sheet12.png"
                    meta = entry / "meta.json"
                    ready_blueprints.append(
                        {
                            "slug": entry.name,
                            "breakdown_path": str(bd),
                            "meta_path": str(meta) if meta.is_file() else None,
                            "sheet_path": str(sheet) if sheet.is_file() else None,
                        }
                    )
                else:
                    for vid in sorted(entry.iterdir()):
                        if vid.is_file() and vid.suffix.lower() in VIDEO_EXTENSIONS:
                            pending_references.append(
                                {
                                    "name": f"{entry.name}/{vid.name}",
                                    "path": str(vid),
                                    "size_mb": round(vid.stat().st_size / (1024 * 1024), 2),
                                }
                            )
            elif entry.is_file() and entry.suffix.lower() in VIDEO_EXTENSIONS:
                pending_references.append(
                    {
                        "name": entry.name,
                        "path": str(entry),
                        "size_mb": round(entry.stat().st_size / (1024 * 1024), 2),
                    }
                )

    intake_size_mb = _dir_size_mb(data_root / "intake")
    trend_bank = inspect_trend_bank(data_root, today=today)
    return {
        "mode": mode,
        "data_root": str(data_root),
        "creator_profile": creator_profile,
        "trend_bank": trend_bank,
        "episodes_count": len(recent_episodes),
        "recent_episodes": recent_episodes,
        "projects": projects,
        "qa_rulebook_local": (data_root / "QA-RULEBOOK.local.md").is_file(),
        "video_design_local": (data_root / "VIDEO-DESIGN.local.md").is_file(),
        "references": {
            "references_root": str(refs_dir),
            "ready_blueprints": ready_blueprints,
            "pending_references": pending_references,
            "intake_size_mb": intake_size_mb,
            "intake_size_warning": intake_size_mb > 500.0,
        },
    }


def main(argv: list[str] | None = None) -> int:
    """Standalone CLI entrypoint for Stage 0 probe & workspace self-heal."""
    parser = argparse.ArgumentParser(description="Agikit Kreator Zero-Dependency Environment Kernel")
    parser.add_argument("--probe", action="store_true", help="Inspect workspace profile and references")
    parser.add_argument("--fix", action="store_true", help="Create missing workspace dirs and CONTENT-BANK.csv")
    parser.add_argument("--workspace", type=Path, default=Path.cwd(), help="Workspace root path")
    parser.add_argument("--plugins-dir", type=Path, default=None, help="Override Antigravity plugins dir")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output")
    args = parser.parse_args(argv)

    ws_root = args.workspace.expanduser().resolve()
    plat = detect_platform(args.plugins_dir)
    mode = "full_studio" if (ws_root / "studio" / "pyproject.toml").is_file() else "standalone"
    data_root = (ws_root / "studio") if mode == "full_studio" else ws_root

    repaired: list[str] = []
    if args.fix:
        repaired = ensure_workspace_files(data_root, mode=mode, templates_dir=BUNDLED_TEMPLATES_DIR)

    plugin_dst = (Path(plat["antigravity_plugins_dir"]) / PLUGIN_ID) if plat["antigravity_plugins_dir"] else None
    plugin_state = inspect_installed_plugin(plugin_dst, BUNDLED_PLUGIN_ROOT)
    ws_state = probe_workspace(ws_root)
    cmds = os_fix_commands(plat["system"], plat.get("package_manager"))

    payload: dict[str, Any] = {
        "ok": True,
        "platform": plat,
        "plugin": plugin_state,
        "fix_commands": cmds,
        "repaired": repaired,
        "workspace_state": ws_state,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"Agikit Kreator ({ws_state['mode']}) | profile={ws_state['creator_profile']['status']} "
            f"| trends={ws_state['trend_bank']['status']} | plugin={plugin_state['status']} "
            f"| blueprints={len(ws_state['references']['ready_blueprints'])}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
