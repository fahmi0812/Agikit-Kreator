"""Unit tests for Fokus Kreator v3 core primitives and preset loader."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio_os.core import (
    STUDIO_ROOT,
    EnvVault,
    atomic_write_json,
    atomic_write_text,
    resolve_safe_path,
)
from studio_os.presets import DEFAULT_STYLE_PRESET, PRESET_ORDER, list_presets, load_preset


class TestCoreAndPresets(unittest.TestCase):
    def test_resolve_safe_path_blocks_traversal_and_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            ok = resolve_safe_path(base, "episodes/ep01/episode.json")
            self.assertEqual(ok, (base / "episodes/ep01/episode.json").resolve())

            with self.assertRaises(ValueError):
                resolve_safe_path(base, "../outside.txt")
            with self.assertRaises(ValueError):
                resolve_safe_path(base, "/etc/passwd")
            with self.assertRaises(PermissionError):
                resolve_safe_path(base, ".env")
            with self.assertRaises(PermissionError):
                resolve_safe_path(base, "sub/.env.local")
            with self.assertRaises(PermissionError):
                resolve_safe_path(base, "Kredensial/apikey.txt")
            with self.assertRaises(PermissionError):
                resolve_safe_path(base, "logs/debug.log")

    def test_atomic_write_text_and_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            txt_path = root / "nested" / "note.txt"
            atomic_write_text(txt_path, "halo dunia\n")
            self.assertEqual(txt_path.read_text(encoding="utf-8"), "halo dunia\n")

            json_path = root / "nested" / "data.json"
            atomic_write_json(json_path, {"ok": True, "count": 3})
            self.assertEqual(json.loads(json_path.read_text(encoding="utf-8")), {"ok": True, "count": 3})

            leftovers = [p for p in (root / "nested").iterdir() if p.name.endswith(".tmp")]
            self.assertEqual(leftovers, [])

    def test_atomic_write_cleans_temp_file_on_replace_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "fail.txt"
            with mock.patch("studio_os.core.os.replace", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    atomic_write_text(target, "data")
            self.assertFalse(target.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_env_vault_zero_leak_with_canary_in_tempdir(self) -> None:
        canary = "CANARY_SECRET_TOKEN_XYZ_987"
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(
                f"GEMINI_API_KEY={canary}\nEMPTY_KEY=your_key_here\n# comment\n",
                encoding="utf-8",
            )
            with mock.patch.dict(os.environ, {}, clear=True):
                vault = EnvVault(env_file)
                status = vault.parse_dotenv_status()
                self.assertEqual(status, {"GEMINI_API_KEY": True, "EMPTY_KEY": False})
                self.assertNotIn(canary, json.dumps(status))

                configured, source = vault.is_configured("GEMINI_API_KEY")
                self.assertTrue(configured)
                self.assertEqual(source, "dotenv")
                self.assertEqual(vault.is_configured("EMPTY_KEY"), (False, "missing"))
                self.assertEqual(vault.get_secret("GEMINI_API_KEY"), canary)
                self.assertIsNone(vault.get_secret("EMPTY_KEY"))

            self.assertTrue(EnvVault._is_placeholder(" <your_key> "))
            with mock.patch.dict(os.environ, {"GEMINI_API_KEY": " <your_key> "}, clear=True):
                vault_ws = EnvVault(Path(tmp) / "nonexistent.env")
                self.assertEqual(vault_ws.is_configured("GEMINI_API_KEY"), (False, "missing"))
                self.assertIsNone(vault_ws.get_secret("GEMINI_API_KEY"))

    def test_presets_list_and_load(self) -> None:
        all_presets = list_presets()
        self.assertEqual(len(all_presets), 8)

        styles = list_presets(kind="style")
        self.assertEqual([s["id"] for s in styles], list(PRESET_ORDER))
        self.assertEqual(styles[0]["id"], DEFAULT_STYLE_PRESET)

        chars = list_presets(kind="character")
        self.assertEqual(len(chars), 3)
        self.assertTrue(all(c["kind"] == "character" for c in chars))

        loaded = load_preset("cyber-forensics", expected_kind="style")
        self.assertIn("prompt_modifier", loaded)
        self.assertIn("negative_prompt", loaded)

        with self.assertRaises(ValueError):
            load_preset("../cyber-forensics")
        with self.assertRaises(ValueError):
            load_preset("char-ai-bot", expected_kind="style")
        with self.assertRaises(FileNotFoundError):
            load_preset("does-not-exist", presets_dir=STUDIO_ROOT / "presets")


if __name__ == "__main__":
    unittest.main()
