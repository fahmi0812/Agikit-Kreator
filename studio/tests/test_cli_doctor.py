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


if __name__ == "__main__":
    unittest.main()
