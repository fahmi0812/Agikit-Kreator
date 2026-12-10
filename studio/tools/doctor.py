"""Self-bootstrapping environment diagnostic and self-healer for Agikit Kreator."""

from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import shutil
import sys
from pathlib import Path
from typing import Any

from studio_os.core import STUDIO_ROOT, EnvVault


def _load_kreator_env() -> Any:
    mod_name = "kreator_env"
    cached = sys.modules.get(mod_name)
    if cached is not None:
        return cached
    candidates = [
        STUDIO_ROOT.parent / "plugins" / "agikit-kreator" / "scripts" / "kreator_env.py",
    ]
    try:
        candidates.append(
            Path.home() / ".gemini" / "config" / "plugins" / "agikit-kreator" / "scripts" / "kreator_env.py"
        )
    except RuntimeError:
        pass
    for candidate in candidates:
        if candidate.is_file():
            spec = importlib.util.spec_from_file_location(mod_name, candidate)
            if spec is not None and spec.loader is not None:
                mod = importlib.util.module_from_spec(spec)
                sys.modules[mod_name] = mod
                prev_dont_write = sys.dont_write_bytecode
                sys.dont_write_bytecode = True
                try:
                    spec.loader.exec_module(mod)
                finally:
                    sys.dont_write_bytecode = prev_dont_write
                return mod
    raise ImportError("Unable to locate kreator_env.py")


kreator_env = _load_kreator_env()
PLUGIN_ID = kreator_env.PLUGIN_ID
LEGACY_PLUGIN_ID = kreator_env.LEGACY_PLUGIN_ID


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


def run_self_heal(
    studio_root: Path = STUDIO_ROOT,
    plugins_dir: Path | None = None,
    *,
    allow_downgrade: bool = False,
) -> list[str]:
    """Repair missing studio directories, Content Bank header, and Antigravity plugin."""
    resolved_root = studio_root.resolve()
    plugin_src = resolved_root.parent / "plugins" / PLUGIN_ID
    templates_dir = plugin_src / "templates"

    repaired = kreator_env.ensure_workspace_files(
        resolved_root,
        mode="full_studio",
        templates_dir=templates_dir if templates_dir.is_dir() else None,
    )

    resolved_plugins = kreator_env.resolve_plugins_dir(plugins_dir)
    if resolved_plugins is not None:
        removed_msg = kreator_env.remove_legacy_plugin(resolved_plugins)
        if removed_msg:
            repaired.append(removed_msg)

        plugin_dst = resolved_plugins / PLUGIN_ID
        if plugin_src.is_dir():
            updated, note = kreator_env.sync_plugin_clean(
                plugin_src,
                plugin_dst,
                allow_downgrade=allow_downgrade,
            )
            if updated:
                repaired.append(f"synced plugin to {plugin_dst}")
            elif note:
                repaired.append(note)

    return repaired


def run_diagnostics(
    studio_root: Path = STUDIO_ROOT,
    env_file: Path | None = None,
    plugins_dir: Path | None = None,
) -> dict[str, Any]:
    """Run Agikit Kreator / Fokus Kreator v3 Lean checks without exposing secret values."""
    resolved_root = studio_root.resolve()
    resolved_env = env_file or (resolved_root / ".env")
    plat = kreator_env.detect_platform(plugins_dir)
    cmds = kreator_env.os_fix_commands(plat["system"], plat.get("package_manager"))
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
            fix_hint=None if py_ok else f"Run via `cd studio && uv run studio ...` (or `{cmds['python_3_12']}`).",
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
            fix_hint=None if uv_bin else f"Install uv ({cmds['uv']}) and ensure it is on PATH.",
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
    bank_path = resolved_root / "CONTENT-BANK.csv"
    bank_ok = bank_path.is_file() and bank_path.stat().st_size > 0
    checks.append(
        _make_check(
            group="studio_v3",
            name="content_bank",
            status="OK" if bank_ok else "MISSING",
            severity="OPTIONAL",
            detail=str(bank_path) if bank_ok else "studio/CONTENT-BANK.csv missing or empty",
            fix_hint=None if bank_ok else "Run `uv run studio doctor --fix` to restore studio/CONTENT-BANK.csv.",
        )
    )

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
            fix_hint=None if media_ok else f"Optional: install ffmpeg + ffprobe ({cmds['ffmpeg']}).",
        )
    )

    resolved_plugins_str = plat.get("antigravity_plugins_dir")
    resolved_plugins = Path(resolved_plugins_str) if resolved_plugins_str else None
    plugin_dir = (resolved_plugins / PLUGIN_ID) if resolved_plugins is not None else None
    plugin_src = resolved_root.parent / "plugins" / PLUGIN_ID
    plugin_state = kreator_env.inspect_installed_plugin(
        plugin_dir,
        plugin_src if plugin_src.is_dir() else None,
    )
    install_hint = "py -3 scripts/install.py --fix --json" if plat["system"] == "Windows" else "python3 scripts/install.py --fix --json"
    checks.append(
        _make_check(
            group="optional_plugin",
            name="plugin_installed",
            status=plugin_state["status"],
            severity="OPTIONAL",
            detail=plugin_state["detail"],
            fix_hint=None if plugin_state["ok"] else f"Run `uv run studio doctor --fix --json` (or `{install_hint}`).",
        )
    )

    ready_core = all(c["status"] == "OK" for c in checks if c["severity"] == "REQUIRED")
    ready_strict = all(c["status"] == "OK" for c in checks)

    next_actions: list[str] = []
    for c in checks:
        if c["status"] != "OK" and c["fix_hint"] and c["fix_hint"] not in next_actions:
            next_actions.append(c["fix_hint"])

    ws_state = kreator_env.probe_workspace(resolved_root.parent, studio_root=resolved_root)

    return {
        "studio_root": str(resolved_root),
        "env_file_present": resolved_env.exists(),
        "ready_for_core_production": ready_core,
        "ready_strict": ready_strict,
        "platform": plat,
        "fix_commands": cmds,
        "workspace_state": ws_state,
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
        print(f"[{c['status']:8}] ({c['severity']:8}) {c['name']:18} — {c['detail']}")
    if report["next_actions"]:
        print("\nNext Actions (optional):")
        for idx, action in enumerate(report["next_actions"], 1):
            print(f"  {idx}. {action}")


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Agikit Kreator Diagnostic & Self-Healer")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report")
    parser.add_argument("--env-file", type=Path, default=None, help="Override .env file path")
    parser.add_argument("--plugins-dir", type=Path, default=None, help="Override Antigravity plugins directory")
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Auto-repair missing studio directories, Content Bank header, and Antigravity plugin",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero if any REQUIRED or OPTIONAL check is missing or outdated",
    )
    args = parser.parse_args(argv)

    repaired: list[str] = []
    if args.fix:
        repaired = run_self_heal(STUDIO_ROOT, plugins_dir=args.plugins_dir)

    report = run_diagnostics(STUDIO_ROOT, env_file=args.env_file, plugins_dir=args.plugins_dir)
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
