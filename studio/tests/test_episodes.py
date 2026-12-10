"""Unit tests for Fokus Kreator v3 episodes, pacing, status marking, and AI drafting."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from studio_os.core import STUDIO_ROOT
from studio_os.episodes import (
    VALID_STATUSES,
    compute_pacing_plan,
    create_episode,
    draft_story_ai,
    list_episodes,
    load_episode,
    mark_status,
    save_episode,
    validate_episode,
    validate_episode_id,
)


class _FakeModels:
    def __init__(self, responses: list[object]) -> None:
        self._responses = list(responses)
        self.calls: list[str] = []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs["model"])
        nxt = self._responses.pop(0)
        if isinstance(nxt, Exception):
            raise nxt
        return SimpleNamespace(text=nxt)


class _FakeClient:
    def __init__(self, responses: list[object]) -> None:
        self.models = _FakeModels(responses)


class TestEpisodes(unittest.TestCase):
    def test_validate_episode_id_and_pacing_plan(self) -> None:
        self.assertEqual(validate_episode_id("ep01_demo-v3"), "ep01_demo-v3")
        with self.assertRaises(ValueError):
            validate_episode_id("../bad")
        with self.assertRaises(ValueError):
            validate_episode_id("")

        plan_min = compute_pacing_plan(target_duration_sec=5, story_length="ringkas")
        self.assertEqual(plan_min["target_duration_sec"], 15)
        self.assertEqual(plan_min["wpm"], 125)

        plan_max = compute_pacing_plan(target_duration_sec=999, story_length="padat", num_scenes=6)
        self.assertEqual(plan_max["target_duration_sec"], 180)
        self.assertEqual(plan_max["num_scenes"], 6)
        self.assertEqual(plan_max["wpm"], 175)

        plan_dense = compute_pacing_plan(target_duration_sec=15, num_scenes=30)
        self.assertEqual(plan_dense["num_scenes"], 30)
        self.assertGreaterEqual(plan_dense["sec_per_scene"], 1.0)

    def test_create_list_load_and_mark_episode(self) -> None:
        schema = json.loads((STUDIO_ROOT / "schemas" / "episode_state.schema.json").read_text(encoding="utf-8"))
        required_root = set(schema["required"])
        allowed_root = set(schema["properties"].keys())

        with tempfile.TemporaryDirectory() as tmp:
            ep_dir = Path(tmp)
            ep = create_episode(
                "ep01_forensik",
                title="Misteri Log Hilang",
                style_preset="cyber-forensics",
                aspect_ratio="9:16",
                target_duration_sec=30,
                num_scenes=4,
                character_presets=["char-host-analyst", "char-ai-bot"],
                episodes_dir=ep_dir,
            )

            self.assertTrue(required_root.issubset(ep.keys()))
            self.assertTrue(set(ep.keys()).issubset(allowed_root))
            self.assertEqual(ep["schema_version"], "3.0")
            self.assertEqual(ep["aspect_ratio"], "9:16")
            self.assertEqual(len(ep["scenes"]), 4)
            self.assertEqual(ep["scenes"][0]["scene_type"], "hook")
            self.assertEqual(ep["scenes"][-1]["scene_type"], "takeaway")
            self.assertEqual(ep["reference_sheet"]["status"], "pending")
            self.assertIn(ep["reference_sheet"]["status"], VALID_STATUSES)

            with self.assertRaises(FileExistsError):
                create_episode("ep01_forensik", episodes_dir=ep_dir)

            listed = list_episodes(episodes_dir=ep_dir)
            self.assertEqual(len(listed), 1)
            self.assertEqual(listed[0]["episode_id"], "ep01_forensik")
            self.assertEqual(listed[0]["done_count"], 0)

            mark_status("ep01_forensik", "S00", "copied", episodes_dir=ep_dir)
            mark_status("ep01_forensik", "S01", "done", episodes_dir=ep_dir)
            reloaded = load_episode("ep01_forensik", episodes_dir=ep_dir)
            self.assertEqual(reloaded["reference_sheet"]["status"], "copied")
            self.assertEqual(reloaded["scenes"][0]["status"], "done")

            with self.assertRaises(ValueError):
                mark_status("ep01_forensik", "S99", "done", episodes_dir=ep_dir)
            with self.assertRaises(ValueError):
                mark_status("ep01_forensik", "S01", "in_progress", episodes_dir=ep_dir)

    def test_draft_story_ai_with_transient_fallback_and_zero_key_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ep_dir = root / "episodes"
            env_file = root / ".env"
            env_file.write_text("GEMINI_API_KEY=your_gemini_api_key_here\n", encoding="utf-8")

            create_episode(
                "ep02_ai",
                title="AI Draft Test",
                style_preset="line-diagram",
                target_duration_sec=30,
                num_scenes=3,
                episodes_dir=ep_dir,
            )

            with mock.patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(RuntimeError):
                    draft_story_ai("ep02_ai", env_file=env_file, episodes_dir=ep_dir)

            ai_payload = {
                "title": "Cara Kerja Enkripsi",
                "environment": "clean futuristic telemetry room with glowing data streams",
                "characters": [
                    {
                        "id": "char-1",
                        "name": "Analis Raka",
                        "role": "Host",
                        "appearance": "young analyst in dark teal jacket with glasses",
                    }
                ],
                "scenes": [
                    {
                        "id": "S01",
                        "scene_type": "hook",
                        "title": "Kunci Rahasia",
                        "duration_sec": 10,
                        "narration": "Pernah penasaran bagaimana pesanmu tetap aman di internet?",
                        "visual_prompt": "Analis Raka holds a glowing padlock hologram in the telemetry room",
                        "camera_notes": "Close-up push-in",
                        "negative_prompt": "blurry, watermark",
                    },
                    {
                        "id": "S02",
                        "scene_type": "diagram",
                        "title": "Proses Acak",
                        "duration_sec": 10,
                        "narration": "Teks biasa diubah menjadi kode acak oleh algoritma kunci.",
                        "visual_prompt": "Analis Raka gestures toward transforming geometric cipher blocks",
                        "camera_notes": "Medium shot pan right",
                        "negative_prompt": "cluttered text",
                    },
                    {
                        "id": "S03",
                        "scene_type": "takeaway",
                        "title": "Aman Terjaga",
                        "duration_sec": 10,
                        "narration": "Hanya penerima dengan kunci yang tepat yang bisa membukanya.",
                        "visual_prompt": "Analis Raka unlocks the glowing vault cleanly",
                        "camera_notes": "Slow pull-back",
                        "negative_prompt": "blurry",
                    },
                ],
            }
            fake_client = _FakeClient(
                [
                    RuntimeError("503 UNAVAILABLE high demand"),
                    "```json\n" + json.dumps(ai_payload) + "\n```",
                ]
            )
            with mock.patch("studio_os.episodes.time.sleep", return_value=None):
                res = draft_story_ai(
                    "ep02_ai",
                    episodes_dir=ep_dir,
                    client=fake_client,
                )

            self.assertEqual(res["model"], "gemini-3.5-flash")
            self.assertEqual(len(fake_client.models.calls), 2)
            ep = load_episode("ep02_ai", episodes_dir=ep_dir)
            self.assertEqual(ep["title"], "Cara Kerja Enkripsi")
            self.assertEqual(len(ep["scenes"]), 3)
            self.assertIn("Analis Raka", ep["reference_sheet"]["prompt"])

    def test_draft_story_ai_rejects_non_dict_json_payload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep_dir = Path(tmp) / "episodes"
            create_episode(
                "ep02_nondict",
                title="Non Dict Test",
                style_preset="line-diagram",
                target_duration_sec=30,
                num_scenes=3,
                episodes_dir=ep_dir,
            )
            fake_client = _FakeClient([json.dumps(["unexpected", "array"])])
            with self.assertRaises(RuntimeError):
                draft_story_ai("ep02_nondict", episodes_dir=ep_dir, client=fake_client)

    def test_validate_episode_rejects_invalid_payloads(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep_dir = Path(tmp)
            valid = create_episode(
                "ep_valid_chk",
                title="Valid Check",
                style_preset="cyber-forensics",
                num_scenes=3,
                episodes_dir=ep_dir,
            )
            self.assertIs(validate_episode(valid), valid)

            cases = []
            bad_unknown = dict(valid)
            bad_unknown["unexpected_field"] = True
            cases.append(bad_unknown)

            bad_version = dict(valid)
            bad_version["schema_version"] = "3.1"
            cases.append(bad_version)

            bad_status = dict(valid)
            bad_status["reference_sheet"] = {**valid["reference_sheet"], "status": "in_progress"}
            cases.append(bad_status)

            bad_empty_scenes = dict(valid)
            bad_empty_scenes["scenes"] = []
            cases.append(bad_empty_scenes)

            bad_scene_id = dict(valid)
            bad_scene_id["scenes"] = [{**valid["scenes"][0], "id": "BAD1"}]
            cases.append(bad_scene_id)

            bad_scene_dur = dict(valid)
            bad_scene_dur["scenes"] = [{**valid["scenes"][0], "duration_sec": 99}]
            cases.append(bad_scene_dur)

            for bad_payload in cases:
                with self.assertRaises(ValueError):
                    save_episode(bad_payload, episodes_dir=ep_dir)


if __name__ == "__main__":
    unittest.main()
