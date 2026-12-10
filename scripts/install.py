"""Cross-OS zero-dependency installer and self-healer for Agikit Kreator.

Supports Linux, macOS (Darwin), Windows (PowerShell/CMD), and WSL2 using only
Python 3 standard library modules so it can bootstrap before `uv` is installed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PLUGIN_ID = "agikit-kreator"
LEGACY_PLUGIN_ID = "fokus-kreator-studio"
REPO_ROOT = Path(__file__).resolve().parent.parent
CONTENT_BANK_HEADER = (
    "ep_id,created_date,title,format,path_mode,hook_3s,affiliate_product,"
    "affiliate_link,status,yt_shorts_url,tiktok_url,shopee_url,ig_reels_url,"
    "threads_url,x_url,engaged_views,stayed_watch_pct,apv_pct,notes\n"
)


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
    """Detect the primary OS package manager without running external processes."""
    candidates = {
        "Linux": ("apt-get", "dnf", "pacman", "zypper"),
        "Darwin": ("brew",),
        "Windows": ("winget", "choco", "scoop"),
    }.get(system, ())
    for name in candidates:
        if shutil.which(name):
            return name
    return None


def resolve_plugins_dir(plugins_dir: Path | None = None) -> Path | None:
    """Resolve Antigravity global plugins directory safely across OSes."""
    if plugins_dir is not None:
        return plugins_dir.expanduser().resolve()
    try:
        return (Path.home() / ".gemini" / "config" / "plugins").resolve()
    except RuntimeError:
        return None


def os_fix_commands(system: str, pkg_mgr: str | None = None) -> dict[str, str]:
    """Return OS-native recovery commands for uv, Python 3.12, and ffmpeg."""
    if system == "Windows":
        return {
            "uv": 'powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"',
            "python_3_12": "uv python install 3.12",
            "ffmpeg": (
                "choco install ffmpeg -y"
                if pkg_mgr == "choco"
                else "winget install -e --id Gyan.FFmpeg"
            ),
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
    else:
        ffmpeg_cmd = "sudo apt-get update && sudo apt-get install -y ffmpeg"
    return {
        "uv": "curl -LsSf https://astral.sh/uv/install.sh | sh",
        "python_3_12": "uv python install 3.12",
        "ffmpeg": ffmpeg_cmd,
    }


def _tree_digest(root: Path) -> dict[str, str]:
    """Compute relative-path SHA-256 map for clean-copy parity checks."""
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


def sync_plugin_clean(src_dir: Path, dst_dir: Path) -> bool:
    """Clean-copy plugin bundle without symlinks; return True if updated."""
    if not src_dir.is_dir():
        raise FileNotFoundError(f"Plugin source directory missing: {src_dir}")
    if dst_dir.is_symlink():
        dst_dir.unlink()
    elif dst_dir.exists() and _tree_digest(src_dir) == _tree_digest(dst_dir):
        return False
    elif dst_dir.exists():
        shutil.rmtree(dst_dir)

    dst_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        src_dir,
        dst_dir,
        symlinks=False,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
    )
    return True


def _validate_installed_plugin(plugin_dir: Path | None) -> bool:
    """Verify plugin.json and SKILL.md are intact without symlinks."""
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


def run_install(
    repo_root: Path = REPO_ROOT,
    plugins_dir: Path | None = None,
    *,
    fix: bool = True,
    run_uv_sync: bool = True,
    system_override: str | None = None,
) -> dict[str, Any]:
    """Inspect environment, clean-copy Antigravity plugin, and self-heal studio."""
    resolved_repo = repo_root.resolve()
    studio_root = resolved_repo / "studio"
    plugin_src = resolved_repo / "plugins" / PLUGIN_ID
    resolved_plugins = resolve_plugins_dir(plugins_dir)
    plugin_dst = (resolved_plugins / PLUGIN_ID) if resolved_plugins is not None else None
    legacy_dst = (resolved_plugins / LEGACY_PLUGIN_ID) if resolved_plugins is not None else None

    system = system_override or platform.system()
    is_wsl = detect_wsl(system)
    pkg_mgr = detect_package_manager(system)
    cmds = os_fix_commands(system, pkg_mgr)
    repaired: list[str] = []

    if fix:
        if studio_root.is_dir():
            for rel_dir in ("episodes", "projects", "assets"):
                target = studio_root / rel_dir
                if not target.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    repaired.append(f"created studio/{rel_dir}/")
                keep = target / ".gitkeep"
                if not keep.exists():
                    keep.write_text("", encoding="utf-8")
            bank_path = studio_root / "CONTENT-BANK.csv"
            if not bank_path.is_file():
                bank_path.write_text(CONTENT_BANK_HEADER, encoding="utf-8")
                repaired.append("restored studio/CONTENT-BANK.csv header")

        if legacy_dst is not None and (legacy_dst.exists() or legacy_dst.is_symlink()):
            if legacy_dst.is_symlink():
                legacy_dst.unlink()
            else:
                shutil.rmtree(legacy_dst)
            repaired.append(f"removed legacy plugin {legacy_dst}")

        if plugin_dst is not None and plugin_src.is_dir():
            if sync_plugin_clean(plugin_src, plugin_dst):
                repaired.append(f"synced plugin to {plugin_dst}")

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
                repaired.append(f"warning: `uv sync` exited {proc.returncode}")

    uv_bin = shutil.which("uv")
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    plugin_ok = _validate_installed_plugin(plugin_dst)
    py_ok = sys.version_info >= (3, 9)

    checks = {
        "python_host": {"ok": py_ok, "detail": platform.python_version()},
        "uv": {"ok": bool(uv_bin), "detail": uv_bin or "missing", "fix_cmd": None if uv_bin else cmds["uv"]},
        "ffmpeg": {
            "ok": bool(ffmpeg_bin and ffprobe_bin),
            "detail": f"{ffmpeg_bin} + ffprobe" if (ffmpeg_bin and ffprobe_bin) else "missing",
            "fix_cmd": None if (ffmpeg_bin and ffprobe_bin) else cmds["ffmpeg"],
        },
        "plugin_installed": {
            "ok": plugin_ok,
            "detail": str(plugin_dst) if plugin_ok and plugin_dst is not None else "missing or invalid",
        },
    }

    missing_external = [
        {"tool": key, "command": val["fix_cmd"]}
        for key, val in checks.items()
        if isinstance(val, dict) and not val["ok"] and val.get("fix_cmd")
    ]

    return {
        "ok": plugin_ok and (not studio_root.is_dir() or bool(uv_bin)),
        "repo_root": str(resolved_repo),
        "platform": {
            "system": system,
            "release": platform.release(),
            "machine": platform.machine(),
            "is_wsl": is_wsl,
            "package_manager": pkg_mgr,
            "antigravity_plugins_dir": str(resolved_plugins) if resolved_plugins is not None else None,
        },
        "plugin_id": PLUGIN_ID,
        "plugin_installed": plugin_ok,
        "plugin_target": str(plugin_dst) if plugin_dst is not None else None,
        "repaired": repaired,
        "checks": checks,
        "fix_commands": cmds,
        "missing_external": missing_external,
        "antigravity_link": f"[Agikit Kreator](customization://{PLUGIN_ID})",
    }


def _print_human(report: dict[str, Any]) -> None:
    plat = report["platform"]
    print(f"Agikit Kreator Installer — {plat['system']} ({plat['machine']}) | WSL={plat['is_wsl']}")
    print(f"Plugins Dir : {plat['antigravity_plugins_dir']}")
    print(f"Plugin OK   : {'YES' if report['plugin_installed'] else 'NO'} -> {report['plugin_target']}")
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
    parser.add_argument("--plugins-dir", type=Path, default=None, help="Override Antigravity plugins directory")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)

    report = run_install(
        REPO_ROOT,
        plugins_dir=args.plugins_dir,
        fix=not args.check_only,
        run_uv_sync=not args.no_uv_sync,
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        _print_human(report)
    return 0 if report["plugin_installed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
