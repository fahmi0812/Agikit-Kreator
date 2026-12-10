"""Unit and smoke tests for Fokus Kreator v3 CLI and doctor diagnostics."""

from __future__ import annotations

import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio_os import cli  # noqa: E402
import doctor  # noqa: E402


class TestCliAndDoctor(unittest.TestCase):
    def test_doctor_zero_secret_leak_and_exit_codes(self) -> None:
        canary = "CANARY_DOCTOR_SECRET_ABC_123"
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(f"GEMINI_API_KEY={canary}\n", encoding="utf-8")

            clean_env = {"PATH": os.environ.get("PATH", "")}
            with mock.patch.dict(os.environ, clean_env, clear=True):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = doctor.main(["--json", "--env-file", str(env_file)])
                self.assertEqual(rc, 0)
                raw_json = buf.getvalue()
                self.assertNotIn(canary, raw_json)
                report = json.loads(raw_json)
                self.assertTrue(report["ready_for_core_production"])

                checks = {c["name"]: c for c in report["checks"]}
                for req_name in ("python_3_12", "uv", "studio_presets", "studio_episodes", "schema_episode"):
                    self.assertEqual(checks[req_name]["severity"], "REQUIRED")
                    self.assertEqual(checks[req_name]["status"], "OK")
                self.assertEqual(checks["GEMINI_API_KEY"]["status"], "OK")
                self.assertEqual(checks["GEMINI_API_KEY"]["detail"], "configured (dotenv)")

                if checks["google_genai"]["status"] == "MISSING":
                    with contextlib.redirect_stdout(io.StringIO()):
                        strict_rc = doctor.main(["--json", "--strict", "--env-file", str(env_file)])
                    self.assertEqual(strict_rc, 1)

    def test_cli_end_to_end_smoke_in_tempdir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep_dir = Path(tmp) / "episodes"

            buf_presets = io.StringIO()
            with contextlib.redirect_stdout(buf_presets):
                self.assertEqual(cli.main(["presets", "--kind", "style", "--json"]), 0)
            styles = json.loads(buf_presets.getvalue())
            self.assertEqual(len(styles), 5)

            with contextlib.redirect_stdout(io.StringIO()):
                rc_new = cli.main(
                    [
                        "new",
                        "--id",
                        "ep_smoke_01",
                        "--title",
                        "Smoke Test Episode",
                        "--style",
                        "chalk-doodle",
                        "--aspect",
                        "9:16",
                        "--duration",
                        "30",
                        "--scenes",
                        "3",
                        "--episodes-dir",
                        str(ep_dir),
                        "--json",
                    ]
                )
            self.assertEqual(rc_new, 0)

            buf_list = io.StringIO()
            with contextlib.redirect_stdout(buf_list):
                self.assertEqual(cli.main(["list", "--episodes-dir", str(ep_dir), "--json"]), 0)
            listed = json.loads(buf_list.getvalue())
            self.assertEqual(len(listed), 1)
            self.assertEqual(listed[0]["episode_id"], "ep_smoke_01")

            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    cli.main(["mark", "ep_smoke_01", "S00", "copied", "--episodes-dir", str(ep_dir), "--json"]),
                    0,
                )
                self.assertEqual(
                    cli.main(["mark", "ep_smoke_01", "S01", "done", "--episodes-dir", str(ep_dir), "--json"]),
                    0,
                )

            buf_show = io.StringIO()
            with contextlib.redirect_stdout(buf_show):
                self.assertEqual(cli.main(["show", "ep_smoke_01", "--episodes-dir", str(ep_dir), "--json"]), 0)
            shown = json.loads(buf_show.getvalue())
            self.assertEqual(shown["reference_sheet"]["status"], "copied")
            self.assertEqual(shown["scenes"][0]["status"], "done")

            buf_exp = io.StringIO()
            with contextlib.redirect_stdout(buf_exp):
                self.assertEqual(cli.main(["export", "ep_smoke_01", "--episodes-dir", str(ep_dir), "--json"]), 0)
            exp = json.loads(buf_exp.getvalue())
            self.assertEqual(exp["item_count"], 4)
            self.assertTrue(Path(exp["prompts_md"]).is_file())
            self.assertTrue(Path(exp["prompts_html"]).is_file())

    def test_doctor_optional_ffmpeg_and_plugin_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env_file = tmp_path / ".env"
            plugins_dir = tmp_path / "plugins"
            plugins_dir.mkdir()

            clean_env = {"PATH": os.environ.get("PATH", "")}
            with mock.patch.dict(os.environ, clean_env, clear=True):
                # Must not crash even when HOME is unset in os.environ
                rep_no_home = doctor.run_diagnostics(env_file=env_file)
                self.assertTrue(rep_no_home["ready_for_core_production"])

                rep_missing = doctor.run_diagnostics(env_file=env_file, plugins_dir=plugins_dir)
                checks_missing = {c["name"]: c for c in rep_missing["checks"]}
                self.assertEqual(checks_missing["ffmpeg_bin"]["severity"], "OPTIONAL")
                self.assertEqual(checks_missing["plugin_installed"]["severity"], "OPTIONAL")
                self.assertEqual(checks_missing["plugin_installed"]["status"], "MISSING")

                target_plugin = plugins_dir / "agikit-kreator"
                (target_plugin / "skills" / "agikit-kreator").mkdir(parents=True)
                (target_plugin / "plugin.json").write_text(
                    json.dumps({"name": "agikit-kreator", "version": "1.1.0"}),
                    encoding="utf-8",
                )
                (target_plugin / "skills" / "agikit-kreator" / "SKILL.md").write_text(
                    "---\nname: agikit-kreator\ndescription: test\n---\n",
                    encoding="utf-8",
                )

                rep_outdated = doctor.run_diagnostics(env_file=env_file, plugins_dir=plugins_dir)
                checks_outdated = {c["name"]: c for c in rep_outdated["checks"]}
                self.assertEqual(checks_outdated["plugin_installed"]["status"], "OUTDATED")

                updated, _ = doctor.kreator_env.sync_plugin_clean(
                    doctor.kreator_env.BUNDLED_PLUGIN_ROOT,
                    target_plugin,
                )
                self.assertTrue(updated)
                rep_ok = doctor.run_diagnostics(env_file=env_file, plugins_dir=plugins_dir)
                checks_ok = {c["name"]: c for c in rep_ok["checks"]}
                self.assertEqual(checks_ok["plugin_installed"]["status"], "OK")

    def test_doctor_fix_repairs_missing_dirs_and_plugin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_repo = tmp_path / "repo"
            fake_studio = fake_repo / "studio"
            (fake_studio / "presets").mkdir(parents=True)
            (fake_studio / "schemas").mkdir(parents=True)
            (fake_studio / "presets" / "style.json").write_text("{}", encoding="utf-8")
            (fake_studio / "schemas" / "episode_state.schema.json").write_text("{}", encoding="utf-8")

            src_plugin = fake_repo / "plugins" / "agikit-kreator"
            (src_plugin / "skills" / "agikit-kreator").mkdir(parents=True)
            (src_plugin / "plugin.json").write_text(
                json.dumps({"name": "agikit-kreator", "version": "1.1.0"}),
                encoding="utf-8",
            )
            (src_plugin / "skills" / "agikit-kreator" / "SKILL.md").write_text(
                "---\nname: agikit-kreator\ndescription: test\n---\n",
                encoding="utf-8",
            )

            plugins_dir = tmp_path / "plugins"
            legacy_dir = plugins_dir / "fokus-kreator-studio"
            legacy_dir.mkdir(parents=True)
            (legacy_dir / "plugin.json").write_text("{}", encoding="utf-8")

            repaired = doctor.run_self_heal(studio_root=fake_studio, plugins_dir=plugins_dir)
            self.assertTrue(any("episodes" in item for item in repaired))
            self.assertTrue(any("CONTENT-BANK.csv" in item for item in repaired))
            self.assertTrue(any("synced plugin" in item for item in repaired))
            self.assertFalse(legacy_dir.exists())
            self.assertTrue((fake_studio / "episodes").is_dir())
            self.assertTrue((fake_studio / "CONTENT-BANK.csv").is_file())

            rep = doctor.run_diagnostics(studio_root=fake_studio, env_file=fake_studio / ".env", plugins_dir=plugins_dir)
            checks = {c["name"]: c for c in rep["checks"]}
            self.assertTrue(rep["ready_for_core_production"])
            self.assertEqual(checks["plugin_installed"]["status"], "OK")
            self.assertIn("platform", rep)

    def test_installer_script_cross_os_hints_and_clean_copy(self) -> None:
        import importlib.util

        repo_root = Path(__file__).resolve().parents[2]
        install_path = repo_root / "scripts" / "install.py"
        spec = importlib.util.spec_from_file_location("agikit_install", install_path)
        self.assertIsNotNone(spec)
        assert spec is not None and spec.loader is not None
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)

        win_cmds = installer.os_fix_commands("Windows", "winget")
        self.assertIn("irm https://astral.sh/uv/install.ps1", win_cmds["uv"])
        self.assertIn("winget install", win_cmds["ffmpeg"])
        mac_cmds = installer.os_fix_commands("Darwin", "brew")
        self.assertIn("brew install uv", mac_cmds["uv"])
        self.assertIn("brew install ffmpeg", mac_cmds["ffmpeg"])
        lin_cmds = installer.os_fix_commands("Linux", "apt-get")
        self.assertIn("apt-get install", lin_cmds["ffmpeg"])

        with tempfile.TemporaryDirectory() as tmp:
            plugins_dir = Path(tmp) / "plugins"
            res = installer.run_install(
                repo_root,
                plugins_dir=plugins_dir,
                fix=True,
                run_uv_sync=False,
            )
            self.assertTrue(res["plugin_installed"])
            installed_dir = plugins_dir / "agikit-kreator"
            self.assertTrue(installed_dir.is_dir())
            self.assertFalse(installed_dir.is_symlink())
            self.assertTrue((installed_dir / "assets" / "logo.png").is_file())

            res_second = installer.run_install(
                repo_root,
                plugins_dir=plugins_dir,
                fix=True,
                run_uv_sync=False,
            )
            self.assertTrue(res_second["plugin_installed"])
            self.assertFalse(any("synced plugin" in item for item in res_second["repaired"]))

    def test_doctor_detects_outdated_plugin_emits_fix_commands_and_ignores_ds_store(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_repo = tmp_path / "repo"
            fake_studio = fake_repo / "studio"
            (fake_studio / "presets").mkdir(parents=True)
            (fake_studio / "schemas").mkdir(parents=True)
            (fake_studio / "presets" / "style.json").write_text("{}", encoding="utf-8")
            (fake_studio / "schemas" / "episode_state.schema.json").write_text("{}", encoding="utf-8")

            src_plugin = fake_repo / "plugins" / "agikit-kreator"
            (src_plugin / "skills" / "agikit-kreator").mkdir(parents=True)
            (src_plugin / "plugin.json").write_text(
                json.dumps({"name": "agikit-kreator", "version": "1.2.0"}),
                encoding="utf-8",
            )
            (src_plugin / "skills" / "agikit-kreator" / "SKILL.md").write_text(
                "---\nname: agikit-kreator\ndescription: v1.2\n---\n",
                encoding="utf-8",
            )
            (src_plugin / ".DS_Store").write_bytes(b"mac-junk")

            plugins_dir = tmp_path / "plugins"
            doctor.run_self_heal(studio_root=fake_studio, plugins_dir=plugins_dir)

            # Adding .DS_Store in source must NOT trigger false OUTDATED or recopy
            rep_clean = doctor.run_diagnostics(studio_root=fake_studio, env_file=fake_studio / ".env", plugins_dir=plugins_dir)
            self.assertIn("fix_commands", rep_clean)
            self.assertIn("workspace_state", rep_clean)
            checks_clean = {c["name"]: c for c in rep_clean["checks"]}
            self.assertEqual(checks_clean["plugin_installed"]["status"], "OK")
            self.assertEqual(checks_clean["content_bank"]["status"], "OK")
            self.assertEqual(doctor.run_self_heal(studio_root=fake_studio, plugins_dir=plugins_dir), [])

            # Modifying 1 file in installed plugin triggers OUTDATED, then --fix restores OK
            installed_skill = plugins_dir / "agikit-kreator" / "skills" / "agikit-kreator" / "SKILL.md"
            installed_skill.write_text("stale", encoding="utf-8")
            (fake_studio / "CONTENT-BANK.csv").write_text("", encoding="utf-8")

            rep_stale = doctor.run_diagnostics(studio_root=fake_studio, env_file=fake_studio / ".env", plugins_dir=plugins_dir)
            checks_stale = {c["name"]: c for c in rep_stale["checks"]}
            self.assertEqual(checks_stale["plugin_installed"]["status"], "OUTDATED")
            self.assertEqual(checks_stale["content_bank"]["status"], "MISSING")

            repaired = doctor.run_self_heal(studio_root=fake_studio, plugins_dir=plugins_dir)
            self.assertTrue(any("synced plugin" in item for item in repaired))
            self.assertTrue(any("CONTENT-BANK.csv" in item for item in repaired))
            self.assertGreater((fake_studio / "CONTENT-BANK.csv").stat().st_size, 0)

    def test_kreator_env_probe_workspace_and_slug_sanitizer(self) -> None:
        ke = doctor.kreator_env
        self.assertEqual(ke.sanitize_ref_slug("CON"), "ref_con")
        self.assertEqual(ke.sanitize_ref_slug("🔥 Viral! Video (Final).mp4"), "viral-video-final-mp4")
        self.assertEqual(ke.os_fix_commands("Linux", "zypper")["ffmpeg"], "sudo zypper install -y ffmpeg")
        self.assertEqual(ke.os_fix_commands("Windows", "scoop")["ffmpeg"], "scoop install ffmpeg")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            ws = tmp_path / "standalone_ws"
            ws.mkdir()
            (ws / ".env").write_text("GEMINI_API_KEY=CANARY_NEVER_LEAK\n", encoding="utf-8")
            global_prof = tmp_path / "home" / ".agikit-kreator" / "profile.json"

            # 1. Missing profile
            p1 = ke.probe_workspace(ws, global_profile_path=global_prof)
            self.assertEqual(p1["mode"], "standalone")
            self.assertEqual(p1["creator_profile"]["status"], "missing")
            self.assertNotIn("CANARY_NEVER_LEAK", json.dumps(p1))

            # 2. Global available fallback
            global_prof.parent.mkdir(parents=True)
            global_prof.write_text(json.dumps({"status": "locked", "channel_name": "GlobalCh"}), encoding="utf-8")
            p2 = ke.probe_workspace(ws, global_profile_path=global_prof)
            self.assertEqual(p2["creator_profile"]["status"], "global_available")

            # 3. Inferred from episode + references scanner (pending & ready blueprints)
            (ws / "episodes" / "ep_01").mkdir(parents=True)
            (ws / "episodes" / "ep_01" / "episode.json").write_text(
                json.dumps({"episode_id": "ep_01", "style_preset": "chalk-doodle", "aspect_ratio": "9:16"}),
                encoding="utf-8",
            )
            refs = ws / "intake" / "references"
            (refs / "20261210_hook_abc123").mkdir(parents=True)
            (refs / "20261210_hook_abc123" / "breakdown.md").write_text("# Breakdown", encoding="utf-8")
            (refs / "pending_clip.mp4").write_bytes(b"0" * 100)

            p3 = ke.probe_workspace(ws, global_profile_path=global_prof)
            self.assertEqual(p3["creator_profile"]["status"], "inferred_from_episodes")
            self.assertEqual(len(p3["references"]["ready_blueprints"]), 1)
            self.assertEqual(len(p3["references"]["pending_references"]), 1)

            # 4. Locked local profile wins (with creator_goal & character_mode)
            (ws / "creator-profile.json").write_text(
                json.dumps(
                    {
                        "status": "locked",
                        "channel_name": "LocalCh",
                        "creator_goal": "affiliate_product",
                        "character_mode": "none",
                        "default_path": "B",
                    }
                ),
                encoding="utf-8",
            )
            p4 = ke.probe_workspace(ws, global_profile_path=global_prof)
            self.assertEqual(p4["creator_profile"]["status"], "locked")
            self.assertEqual(p4["creator_profile"]["summary"]["channel_name"], "LocalCh")
            self.assertEqual(p4["creator_profile"]["summary"]["creator_goal"], "affiliate_product")
            self.assertEqual(p4["creator_profile"]["summary"]["character_mode"], "none")
            self.assertEqual(p4["trend_bank"]["status"], "missing")
            self.assertFalse(p4["video_design_local"])

            (ws / "VIDEO-DESIGN.local.md").write_text("# Video Design System\n", encoding="utf-8")
            p5 = ke.probe_workspace(ws, global_profile_path=global_prof)
            self.assertTrue(p5["video_design_local"])

    def test_trend_bank_30_day_freshness_probe(self) -> None:
        from datetime import date

        ke = doctor.kreator_env
        ref_today = date(2026, 12, 10)
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)

            # 1. Missing trend-bank.local.md
            p_missing = ke.probe_workspace(ws, today=ref_today)
            self.assertEqual(p_missing["trend_bank"]["status"], "missing")
            self.assertEqual(p_missing["trend_bank"]["ttl_days"], 30)

            # 2. Fresh (10 days old <= 30)
            tb = ws / "trend-bank.local.md"
            tb.write_text("---\nupdated_at: 2026-11-30\nttl_days: 30\n---\n# Trends\n", encoding="utf-8")
            p_fresh = ke.probe_workspace(ws, today=ref_today)
            self.assertEqual(p_fresh["trend_bank"]["status"], "fresh")
            self.assertEqual(p_fresh["trend_bank"]["age_days"], 10)
            self.assertEqual(p_fresh["trend_bank"]["updated_at"], "2026-11-30")

            # 3. Stale (40 days old > 30)
            tb.write_text("---\nupdated_at: 2026-10-31\nttl_days: 30\n---\n# Old Trends\n", encoding="utf-8")
            p_stale = ke.probe_workspace(ws, today=ref_today)
            self.assertEqual(p_stale["trend_bank"]["status"], "stale")
            self.assertEqual(p_stale["trend_bank"]["age_days"], 40)

            # 4. Template placeholder or malformed date -> stale
            tb.write_text("---\nupdated_at: YYYY-MM-DD\nttl_days: 30\n---\n", encoding="utf-8")
            p_bad = ke.probe_workspace(ws, today=ref_today)
            self.assertEqual(p_bad["trend_bank"]["status"], "stale")
            self.assertIsNone(p_bad["trend_bank"]["updated_at"])

    def test_install_exit_code_and_no_silent_downgrade(self) -> None:
        import importlib.util

        repo_root = Path(__file__).resolve().parents[2]
        spec = importlib.util.spec_from_file_location("agikit_install_mod", repo_root / "scripts" / "install.py")
        assert spec is not None and spec.loader is not None
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "src"
            dst = tmp_path / "dst"
            (src / "skills" / "agikit-kreator").mkdir(parents=True)
            (src / "plugin.json").write_text(json.dumps({"name": "agikit-kreator", "version": "1.2.0"}), encoding="utf-8")
            (src / "skills" / "agikit-kreator" / "SKILL.md").write_text("v1.2.0", encoding="utf-8")

            (dst / "skills" / "agikit-kreator").mkdir(parents=True)
            (dst / "plugin.json").write_text(json.dumps({"name": "agikit-kreator", "version": "2.0.0"}), encoding="utf-8")
            (dst / "skills" / "agikit-kreator" / "SKILL.md").write_text("v2.0.0", encoding="utf-8")

            updated_no_force = installer.sync_plugin_clean(src, dst)
            self.assertFalse(updated_no_force)
            self.assertEqual((dst / "skills" / "agikit-kreator" / "SKILL.md").read_text(encoding="utf-8"), "v2.0.0")

            updated_force = installer.sync_plugin_clean(src, dst, allow_downgrade=True)
            self.assertTrue(updated_force)
            self.assertEqual((dst / "skills" / "agikit-kreator" / "SKILL.md").read_text(encoding="utf-8"), "v1.2.0")

            with mock.patch.object(installer, "run_install", return_value={"ok": False, "plugin_installed": True, "repaired": [], "missing_external": [], "platform": {"system": "Linux", "machine": "x86_64", "is_wsl": False, "antigravity_plugins_dir": ""}, "plugin_status": "OK", "plugin_target": ""}):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(installer.main(["--check-only", "--json"]), 1)

    def test_repo_integrity_and_anti_drift_contracts(self) -> None:
        import re

        repo_root = Path(__file__).resolve().parents[2]
        plugin_root = repo_root / "plugins" / "agikit-kreator"
        skill_path = plugin_root / "skills" / "agikit-kreator" / "SKILL.md"
        skill_lines = skill_path.read_text(encoding="utf-8").splitlines()
        self.assertLess(len(skill_lines), 100, f"SKILL.md has {len(skill_lines)} lines (must stay <100)")

        agents_path = repo_root / "AGENTS.md"
        claude_path = repo_root / "CLAUDE.md"
        self.assertFalse(claude_path.is_symlink())
        self.assertEqual(agents_path.read_bytes(), claude_path.read_bytes())

        self.assertEqual(
            (repo_root / "studio" / "QA-RULEBOOK.md").read_bytes(),
            (plugin_root / "templates" / "QA-RULEBOOK.default.md").read_bytes(),
        )

        # Zero symlinks inside plugin source tree
        for item in plugin_root.rglob("*"):
            self.assertFalse(item.is_symlink(), f"Unexpected symlink in plugin bundle: {item}")

        # Verify beginner starter-packs reference, trend-bank & video-design templates exist
        refs_dir = plugin_root / "skills" / "agikit-kreator" / "references"
        self.assertTrue((refs_dir / "starter-packs.md").is_file())
        self.assertTrue((plugin_root / "templates" / "trend-bank.template.md").is_file())
        self.assertTrue((plugin_root / "templates" / "VIDEO-DESIGN.template.md").is_file())

        # Verify relative markdown links resolve cleanly
        link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        docs_to_check = [repo_root / "README.md", agents_path, skill_path, *sorted(refs_dir.glob("*.md"))]
        for doc_path in docs_to_check:
            text = doc_path.read_text(encoding="utf-8")
            for target in link_re.findall(text):
                if target.startswith(("http://", "https://", "mailto:", "customization://", "#")):
                    continue
                clean_target = target.split("#", 1)[0]
                if not clean_target:
                    continue
                resolved = (doc_path.parent / clean_target).resolve()
                self.assertTrue(resolved.exists(), f"Broken link in {doc_path}: {target}")


if __name__ == "__main__":
    unittest.main()
