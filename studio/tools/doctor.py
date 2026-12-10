"""Self-bootstrapping environment diagnostic and self-healer for Agikit Kreator."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import shutil
import sys
from pathlib import Path
from typing import Any

from studio_os.core import STUDIO_ROOT, EnvVault

PLUGIN_ID = "agikit-kreator"
LEGACY_PLUGIN_ID = "fokus-kreator-studio"
CONTENT_BANK_HEADER = (
    "ep_id,created_date,title,format,path_mode,hook_3s,affiliate_product,"
    "affiliate_link,status,yt_shorts_url,tiktok_url,shopee_url,ig_reels_url,"
    "threads_url,x_url,engaged_views,stayed_watch_pct,apv_pct,notes\n"
)


def _module_available(module_name: str) -> bool:
    try:
        return importlib.util.find_spec(module_name) is not None
    except ModuleNotFoundError:
        return False


def _make_check(
    *,
    group: str,
    name: str,
    status: str,
    severity: str,
    detail: str,
    fix_hint: str | None = None,
) -> dict[str, Any]:
    return {
        "group": group,
        "name": name,
        "status": status,
        "severity": severity,
        "detail": detail,
        "fix_hint": fix_hint,
    }


def _detect_wsl(system: str) -> bool:
    if system != "Linux":
        return False
    try:
        return any(tag in Path("/proc/version").read_text(encoding="utf-8", errors="ignore").lower() for tag in ("microsoft", "wsl"))
    except OSError:
        return False


def _resolve_plugins_dir(plugins_dir: Path | None = None) -> Path | None:
    if plugins_dir is not None:
        return plugins_dir.resolve()
    try:
        return (Path.home() / ".gemini" / "config" / "plugins").resolve()
    except RuntimeError:
        return None


def _detect_platform(plugins_dir: Path | None = None) -> dict[str, Any]:
    system = platform.system()
    resolved_plugins = _resolve_plugins_dir(plugins_dir)
    return {
        "system": system,
        "release": platform.release(),
        "machine": platform.machine(),
        "is_wsl": _detect_wsl(system),
        "antigravity_plugins_dir": str(resolved_plugins) if resolved_plugins is not None else None,
    }


def _os_hints(system: str) -> dict[str, str]:
    if system == "Windows":
        return {
            "uv": 'powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"',
            "ffmpeg": "winget install -e --id Gyan.FFmpeg (or choco install ffmpeg -y)",
            "install": "py -3 scripts/install.py --fix --json",
        }
    if system == "Darwin":
        return {
            "uv": "brew install uv (or curl -LsSf https://astral.sh/uv/install.sh | sh)",
            "ffmpeg": "brew install ffmpeg",
            "install": "python3 scripts/install.py --fix --json",
        }
    return {
        "uv": "curl -LsSf https://astral.sh/uv/install.sh | sh",
        "ffmpeg": "sudo apt-get update && sudo apt-get install -y ffmpeg (or dnf/pacman)",
        "install": "python3 scripts/install.py --fix --json",
    }


def _tree_digest(root: Path) -> dict[str, str]:
    if not root.is_dir():
        return {}
    digest: dict[str, str] = {}
    for item in sorted(root.rglob("*")):
        if "__pycache__" in item.parts or item.name.endswith(".pyc"):
            continue
        rel = item.relative_to(root).as_posix()
        if item.is_symlink():
            digest[rel] = f"symlink:{os.readlink(item)}"
        elif item.is_file():
            digest[rel] = hashlib.sha256(item.read_bytes()).hexdigest()
    return digest


def run_self_heal(
    studio_root: Path = STUDIO_ROOT,
    plugins_dir: Path | None = None,
) -> list[str]:
    """Repair missing studio directories, Content Bank header, and Antigravity plugin."""
    resolved_root = studio_root.resolve()
    repaired: list[str] = []

    for rel_dir in ("episodes", "projects", "assets"):
        target = resolved_root / rel_dir
        if not target.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            repaired.append(f"created {rel_dir}/")
        keep = target / ".gitkeep"
        if not keep.exists():
            keep.write_text("", encoding="utf-8")

    bank_path = resolved_root / "CONTENT-BANK.csv"
    if not bank_path.is_file():
        bank_path.write_text(CONTENT_BANK_HEADER, encoding="utf-8")
        repaired.append("restored CONTENT-BANK.csv")

    resolved_plugins = _resolve_plugins_dir(plugins_dir)
    if resolved_plugins is not None:
        legacy_dir = resolved_plugins / LEGACY_PLUGIN_ID
        if legacy_dir.is_symlink():
            legacy_dir.unlink()
            repaired.append(f"removed legacy symlink {legacy_dir}")
        elif legacy_dir.exists():
            shutil.rmtree(legacy_dir)
            repaired.append(f"removed legacy {legacy_dir}")

        plugin_src = resolved_root.parent / "plugins" / PLUGIN_ID
        plugin_dst = resolved_plugins / PLUGIN_ID
        if plugin_src.is_dir():
            needs_copy = (
                plugin_dst.is_symlink()
                or not plugin_dst.exists()
                or _tree_digest(plugin_src) != _tree_digest(plugin_dst)
            )
            if needs_copy:
                if plugin_dst.is_symlink():
                    plugin_dst.unlink()
                elif plugin_dst.exists():
                    shutil.rmtree(plugin_dst)
                plugin_dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(
                    plugin_src,
                    plugin_dst,
                    symlinks=False,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
                )
                repaired.append(f"synced plugin to {plugin_dst}")

    return repaired


def run_diagnostics(
    studio_root: Path = STUDIO_ROOT,
    env_file: Path | None = None,
    plugins_dir: Path | None = None,
) -> dict[str, Any]:
    """Run Agikit Kreator / Fokus Kreator v3 Lean checks without exposing secret values."""
    resolved_root = studio_root.resolve()
    resolved_env = env_file or (resolved_root / ".env")
    plat = _detect_platform(plugins_dir)
    hints = _os_hints(plat["system"])
    checks: list[dict[str, Any]] = []

    # 1. REQUIRED checks
    py_ok = (3, 12) <= sys.version_info[:2] < (3, 13)
    checks.append(
        _make_check(
            group="core_runtime",
            name="python_3_12",
            status="OK" if py_ok else "MISSING",
            severity="REQUIRED",
            detail=f"Python {platform.python_version()}",
            fix_hint=None if py_ok else "Run via `cd studio && uv run studio ...` (or `uv python install 3.12`).",
        )
    )

    uv_bin = shutil.which("uv")
    checks.append(
        _make_check(
            group="core_runtime",
            name="uv",
            status="OK" if uv_bin else "MISSING",
            severity="REQUIRED",
            detail=uv_bin or "uv not found in PATH",
            fix_hint=None if uv_bin else f"Install uv ({hints['uv']}) and ensure it is on PATH.",
        )
    )

    presets_dir = resolved_root / "presets"
    preset_files = sorted(presets_dir.glob("*.json")) if presets_dir.is_dir() else []
    presets_ok = presets_dir.is_dir() and len(preset_files) >= 1
    checks.append(
        _make_check(
            group="studio_v3",
            name="studio_presets",
            status="OK" if presets_ok else "MISSING",
            severity="REQUIRED",
            detail=f"{len(preset_files)} preset JSON files" if presets_ok else "studio/presets missing or empty",
            fix_hint=None if presets_ok else "Restore preset JSON files into studio/presets/.",
        )
    )

    episodes_dir = resolved_root / "episodes"
    episodes_ok = episodes_dir.is_dir()
    checks.append(
        _make_check(
            group="studio_v3",
            name="studio_episodes",
            status="OK" if episodes_ok else "MISSING",
            severity="REQUIRED",
            detail=str(episodes_dir) if episodes_ok else "studio/episodes directory missing",
            fix_hint=None if episodes_ok else "Run `uv run studio doctor --fix` to restore studio/episodes/.",
        )
    )

    schema_path = resolved_root / "schemas" / "episode_state.schema.json"
    schema_ok = schema_path.is_file()
    checks.append(
        _make_check(
            group="studio_v3",
            name="schema_episode",
            status="OK" if schema_ok else "MISSING",
            severity="REQUIRED",
            detail="schemas/episode_state.schema.json" if schema_ok else "Missing schemas/episode_state.schema.json",
            fix_hint=None if schema_ok else "Restore studio/schemas/episode_state.schema.json.",
        )
    )

    # 2. OPTIONAL checks
    genai_ok = _module_available("google.genai")
    checks.append(
        _make_check(
            group="optional_ai",
            name="google_genai",
            status="OK" if genai_ok else "MISSING",
            severity="OPTIONAL",
            detail="importable" if genai_ok else "not installed (optional for draft-ai)",
            fix_hint=None if genai_ok else "Optional: cd studio && uv sync --extra gemini",
        )
    )

    gemini_ok, gemini_src = EnvVault(resolved_env).is_configured("GEMINI_API_KEY")
    checks.append(
        _make_check(
            group="optional_ai",
            name="GEMINI_API_KEY",
            status="OK" if gemini_ok else "MISSING",
            severity="OPTIONAL",
            detail=f"configured ({gemini_src})" if gemini_ok else "not configured (optional for draft-ai)",
            fix_hint=None if gemini_ok else "Optional: copy studio/.env.example to studio/.env and set GEMINI_API_KEY.",
        )
    )

    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    media_ok = bool(ffmpeg_path and ffprobe_path)
    checks.append(
        _make_check(
            group="optional_media",
            name="ffmpeg_bin",
            status="OK" if media_ok else "MISSING",
            severity="OPTIONAL",
            detail=f"{ffmpeg_path} + ffprobe" if media_ok else "ffmpeg and/or ffprobe not found in PATH",
            fix_hint=None if media_ok else f"Optional: install ffmpeg + ffprobe ({hints['ffmpeg']}).",
        )
    )

    resolved_plugins = _resolve_plugins_dir(plugins_dir)
    plugin_dir = (resolved_plugins / PLUGIN_ID) if resolved_plugins is not None else None
    plugin_manifest_ok = False
    if plugin_dir is not None and not plugin_dir.is_symlink():
        manifest_path = plugin_dir / "plugin.json"
        skill_path = plugin_dir / "skills" / PLUGIN_ID / "SKILL.md"
        if manifest_path.is_file() and skill_path.is_file():
            try:
                manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
                plugin_manifest_ok = isinstance(manifest_data, dict) and manifest_data.get("name") == PLUGIN_ID
            except (OSError, ValueError):
                plugin_manifest_ok = False

    checks.append(
        _make_check(
            group="optional_plugin",
            name="plugin_installed",
            status="OK" if plugin_manifest_ok else "MISSING",
            severity="OPTIONAL",
            detail=str(plugin_dir) if plugin_manifest_ok and plugin_dir is not None else f"{PLUGIN_ID} not installed",
            fix_hint=None if plugin_manifest_ok else f"Optional: run `{hints['install']}` or `uv run studio doctor --fix`.",
        )
    )

    ready_core = all(c["status"] == "OK" for c in checks if c["severity"] == "REQUIRED")
    ready_strict = all(c["status"] == "OK" for c in checks)

    next_actions: list[str] = []
    for c in checks:
        if c["status"] != "OK" and c["fix_hint"] and c["fix_hint"] not in next_actions:
            next_actions.append(c["fix_hint"])

    return {
        "studio_root": str(resolved_root),
        "env_file_present": resolved_env.exists(),
        "ready_for_core_production": ready_core,
        "ready_strict": ready_strict,
        "platform": plat,
        "checks": checks,
        "next_actions": next_actions,
    }


def _print_human(report: dict[str, Any]) -> None:
    plat = report.get("platform", {})
    print(f"Agikit Kreator Doctor — {report['studio_root']} ({plat.get('system', '?')})")
    print(
        f"Core Ready: {'YES' if report['ready_for_core_production'] else 'NO'} "
        f"| .env present: {'YES' if report['env_file_present'] else 'NO'}"
    )
    if report.get("repaired"):
        print("Repaired:")
        for item in report["repaired"]:
            print(f"  - {item}")
    print("-" * 74)
    for c in report["checks"]:
        print(f"[{c['status']:7}] ({c['severity']:8}) {c['name']:18} — {c['detail']}")
    if report["next_actions"]:
        print("\nNext Actions (optional):")
        for idx, action in enumerate(report["next_actions"], 1):
            print(f"  {idx}. {action}")


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Agikit Kreator Diagnostic & Self-Healer")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report")
    parser.add_argument("--env-file", type=Path, default=None, help="Override .env file path")
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Auto-repair missing studio directories, Content Bank header, and Antigravity plugin",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero if any REQUIRED or OPTIONAL check is missing",
    )
    args = parser.parse_args(argv)

    repaired: list[str] = []
    if args.fix:
        repaired = run_self_heal(STUDIO_ROOT)

    report = run_diagnostics(STUDIO_ROOT, env_file=args.env_file)
    if args.fix:
        report["repaired"] = repaired

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        _print_human(report)

    if args.strict:
        return 0 if report["ready_strict"] else 1
    return 0 if report["ready_for_core_production"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
