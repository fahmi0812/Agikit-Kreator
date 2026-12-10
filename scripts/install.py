"""Cross-OS zero-dependency installer and self-healer for Agikit Kreator.

Delegates core OS detection, plugin clean-copy sync, template seeding, and
workspace probing to `plugins/agikit-kreator/scripts/kreator_env.py`.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
_ENV_MODULE_PATH = REPO_ROOT / "plugins" / "agikit-kreator" / "scripts" / "kreator_env.py"


def _load_kreator_env() -> Any:
    mod_name = "kreator_env"
    cached = sys.modules.get(mod_name)
    if cached is not None:
        return cached
    spec = importlib.util.spec_from_file_location(mod_name, _ENV_MODULE_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load kreator_env from {_ENV_MODULE_PATH}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    prev_dont_write = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = prev_dont_write
    return mod


kreator_env = _load_kreator_env()

PLUGIN_ID = kreator_env.PLUGIN_ID
LEGACY_PLUGIN_ID = kreator_env.LEGACY_PLUGIN_ID
detect_wsl = kreator_env.detect_wsl
detect_package_manager = kreator_env.detect_package_manager
resolve_plugins_dir = kreator_env.resolve_plugins_dir
os_fix_commands = kreator_env.os_fix_commands


def sync_plugin_clean(src_dir: Path, dst_dir: Path, *, allow_downgrade: bool = False) -> bool:
    """Clean-copy plugin bundle without symlinks; return True if updated."""
    updated, _note = kreator_env.sync_plugin_clean(src_dir, dst_dir, allow_downgrade=allow_downgrade)
    return updated


def run_install(
    repo_root: Path = REPO_ROOT,
    plugins_dir: Path | None = None,
    *,
    fix: bool = True,
    run_uv_sync: bool = True,
    system_override: str | None = None,
    allow_downgrade: bool = False,
) -> dict[str, Any]:
    """Inspect environment, clean-copy Antigravity plugin, and self-heal studio."""
    resolved_repo = repo_root.resolve()
    studio_root = resolved_repo / "studio"
    plugin_src = resolved_repo / "plugins" / PLUGIN_ID
    templates_dir = plugin_src / "templates"
    plat = kreator_env.detect_platform(plugins_dir, system_override=system_override)
    cmds = os_fix_commands(plat["system"], plat.get("package_manager"))

    resolved_plugins_str = plat.get("antigravity_plugins_dir")
    resolved_plugins = Path(resolved_plugins_str) if resolved_plugins_str else None
    plugin_dst = (resolved_plugins / PLUGIN_ID) if resolved_plugins is not None else None
    repaired: list[str] = []
    uv_sync_ok = True

    if fix:
        if studio_root.is_dir():
            repaired.extend(
                kreator_env.ensure_workspace_files(
                    studio_root,
                    mode="full_studio",
                    templates_dir=templates_dir if templates_dir.is_dir() else None,
                )
            )

        removed_msg = kreator_env.remove_legacy_plugin(resolved_plugins)
        if removed_msg:
            repaired.append(removed_msg)

        if plugin_dst is not None and plugin_src.is_dir():
            updated, note = kreator_env.sync_plugin_clean(
                plugin_src,
                plugin_dst,
                allow_downgrade=allow_downgrade,
            )
            if updated:
                repaired.append(f"synced plugin to {plugin_dst}")
            elif note:
                repaired.append(note)

        uv_bin_pre = shutil.which("uv")
        if run_uv_sync and uv_bin_pre and (studio_root / "pyproject.toml").is_file():
            proc = subprocess.run(
                [uv_bin_pre, "sync"],
                cwd=str(studio_root),
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode == 0:
                repaired.append("ran `uv sync` in studio/")
            else:
                uv_sync_ok = False
                repaired.append(f"error: `uv sync` exited {proc.returncode}")

    uv_bin = shutil.which("uv")
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    plugin_state = kreator_env.inspect_installed_plugin(plugin_dst, plugin_src if plugin_src.is_dir() else None)
    plugin_ok = bool(plugin_state["ok"])
    py_host_ok = sys.version_info >= (3, 9)
    py_312_ok = (3, 12) <= sys.version_info[:2] < (3, 13) or bool(shutil.which("python3.12"))
    if not py_312_ok and (studio_root / ".venv" / "pyvenv.cfg").is_file():
        cfg_txt = (studio_root / ".venv" / "pyvenv.cfg").read_text(encoding="utf-8", errors="ignore")
        if "3.12" in cfg_txt:
            py_312_ok = True

    checks = {
        "python_host": {"ok": py_host_ok, "detail": platform.python_version()},
        "python_3_12": {
            "ok": py_312_ok,
            "detail": "uv managed 3.12" if py_312_ok and sys.version_info[:2] != (3, 12) else platform.python_version(),
            "fix_cmd": None if py_312_ok else cmds["python_3_12"],
        },
        "uv": {"ok": bool(uv_bin), "detail": uv_bin or "missing", "fix_cmd": None if uv_bin else cmds["uv"]},
        "ffmpeg_bin": {
            "ok": bool(ffmpeg_bin and ffprobe_bin),
            "detail": f"{ffmpeg_bin} + ffprobe" if (ffmpeg_bin and ffprobe_bin) else "missing",
            "fix_cmd": None if (ffmpeg_bin and ffprobe_bin) else cmds["ffmpeg"],
        },
        "plugin_installed": {
            "ok": plugin_ok,
            "status": plugin_state["status"],
            "detail": plugin_state["detail"],
        },
    }

    missing_external = [
        {"tool": key, "command": val["fix_cmd"]}
        for key, val in checks.items()
        if isinstance(val, dict) and not val["ok"] and val.get("fix_cmd")
    ]

    overall_ok = plugin_ok and uv_sync_ok and (not studio_root.is_dir() or bool(uv_bin))
    ws_state = kreator_env.probe_workspace(
        resolved_repo,
        studio_root=studio_root if studio_root.is_dir() else None,
    )

    return {
        "ok": overall_ok,
        "repo_root": str(resolved_repo),
        "platform": plat,
        "plugin_id": PLUGIN_ID,
        "plugin_installed": plugin_ok,
        "plugin_status": plugin_state["status"],
        "plugin_target": str(plugin_dst) if plugin_dst is not None else None,
        "repaired": repaired,
        "checks": checks,
        "fix_commands": cmds,
        "missing_external": missing_external,
        "workspace_state": ws_state,
        "antigravity_link": f"[Agikit Kreator](customization://{PLUGIN_ID})",
    }


def _print_human(report: dict[str, Any]) -> None:
    plat = report["platform"]
    print(f"Agikit Kreator Installer — {plat['system']} ({plat['machine']}) | WSL={plat['is_wsl']}")
    print(f"Plugins Dir : {plat['antigravity_plugins_dir']}")
    print(f"Plugin OK   : {'YES' if report['plugin_installed'] else 'NO'} ({report['plugin_status']}) -> {report['plugin_target']}")
    if report["repaired"]:
        print("Repaired    :")
        for item in report["repaired"]:
            print(f"  - {item}")
    if report["missing_external"]:
        print("External Tools Needed:")
        for item in report["missing_external"]:
            print(f"  - {item['tool']}: {item['command']}")


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for cross-OS install & self-healing."""
    parser = argparse.ArgumentParser(description="Agikit Kreator Cross-OS Installer & Self-Healer")
    parser.add_argument("--fix", action="store_true", default=True, help="Auto-repair dirs, CSV, and plugin (default)")
    parser.add_argument("--check-only", action="store_true", help="Inspect only without modifying files")
    parser.add_argument("--no-uv-sync", action="store_true", help="Skip running `uv sync` inside studio/")
    parser.add_argument("--allow-downgrade", action="store_true", help="Allow overwriting a newer installed plugin version")
    parser.add_argument("--plugins-dir", type=Path, default=None, help="Override Antigravity plugins directory")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)

    do_fix = bool(args.fix) and not args.check_only
    report = run_install(
        REPO_ROOT,
        plugins_dir=args.plugins_dir,
        fix=do_fix,
        run_uv_sync=not args.no_uv_sync,
        allow_downgrade=args.allow_downgrade,
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        _print_human(report)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
