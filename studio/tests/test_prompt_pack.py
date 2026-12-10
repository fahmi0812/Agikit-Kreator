"""Unit tests for prompt compilation, sanitization, Markdown/HTML export, and XSS safety."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from studio_os.episodes import create_episode, load_episode, save_episode
from studio_os.prompt_pack import (
    build_reference_prompt,
    compile_prompts,
    export_episode,
    render_html,
    render_markdown,
    sanitize_prompt,
)


class TestPromptPack(unittest.TestCase):
    def test_sanitize_prompt_id_and_en(self) -> None:
        raw = "Pixar Superman dan Batman berantem brutal penuh darah sambil bawa pistol dan sword, kill!"
        cleaned = sanitize_prompt(raw)
        low = cleaned.lower()
        for forbidden in ("pixar", "superman", "batman", "berantem", "brutal", "darah", "pistol", "sword", "kill"):
            self.assertNotIn(forbidden, low)
        self.assertIn("3D animated storybook", cleaned)
        self.assertIn("caped flying comic hero", cleaned)
        self.assertIn("masked dark-caped comic hero", cleaned)

    def test_compile_prompts_and_markdown_backtick_fence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep_dir = Path(tmp)
            ep = create_episode(
                "ep03_pack",
                title="Uji Prompt Pack",
                style_preset="paper-comic",
                aspect_ratio="16:9",
                num_scenes=3,
                episodes_dir=ep_dir,
            )
            ep["scenes"][0]["visual_prompt"] = "Hero shows code ```print('hi')``` and Pixar style"
            save_episode(ep, episodes_dir=ep_dir)

            pack = compile_prompts(load_episode("ep03_pack", episodes_dir=ep_dir))
            self.assertEqual(pack["items"][0]["id"], "S00")
            self.assertEqual(pack["items"][1]["id"], "S01")
            self.assertEqual(len(pack["items"]), 4)
            self.assertIn("Reference Sheet #00", pack["items"][1]["prompt"])
            self.assertIn("warm cream paper editorial comic", pack["items"][1]["prompt"])
            self.assertNotIn("Pixar", pack["items"][1]["prompt"])

            md = render_markdown(pack)
            self.assertIn("## S00 — Reference Sheet #00", md)
            self.assertIn("````text", md)

            ref_only = build_reference_prompt(ep)
            self.assertIn("Master Character & Environment Reference Sheet", ref_only)

    def test_render_html_self_contained_xss_safe_and_file_clipboard_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ep_dir = Path(tmp)
            ep = create_episode(
                "ep04_xss",
                title='Episode <script>alert("xss")</script>',
                style_preset="retro-console",
                num_scenes=3,
                episodes_dir=ep_dir,
            )
            ep["scenes"][0]["narration"] = '<img src=x onerror="alert(1)">'
            ep["scenes"][0]["visual_prompt"] = 'Hero looks at </pre><script>alert(2)</script>'
            save_episode(ep, episodes_dir=ep_dir)

            exported = export_episode("ep04_xss", episodes_dir=ep_dir)
            md_path = Path(exported["prompts_md"])
            html_path = Path(exported["prompts_html"])
            self.assertTrue(md_path.is_file())
            self.assertTrue(html_path.is_file())

            html_out = render_html(exported["pack"])
            self.assertNotIn("<script>alert", html_out)
            self.assertNotIn('onerror="alert', html_out)
            self.assertIn("&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;", html_out)
            self.assertIn("&lt;/pre&gt;&lt;script&gt;alert(2)&lt;/script&gt;", html_out)
            self.assertNotIn("https://", html_out)
            self.assertNotIn("http://", html_out)
            self.assertIn("targetEl.textContent", html_out)
            self.assertIn("navigator.clipboard", html_out)
            self.assertIn("document.execCommand('copy')", html_out)
            self.assertIn("fk_v3_progress_ep04_xss", html_out)
            self.assertIn("Reset Checklist", html_out)

    def test_render_html_escapes_script_tag_chars_in_storage_key(self) -> None:
        html_out = render_html(
            {
                "episode_id": "</script><script>alert(1)&",
                "title": "Escape Key Test",
                "style_preset": "retro-console",
                "aspect_ratio": "16:9",
                "items": [],
            }
        )
        self.assertIn('var STORAGE_KEY = "fk_v3_progress_\\u003c/script\\u003e\\u003cscript\\u003ealert(1)\\u0026";', html_out)
        self.assertNotIn("fk_v3_progress_</script>", html_out)

    def test_sanitize_prompt_preserve_newlines(self) -> None:
        raw = "\nPixar   hero\n  berantem   brutal\n\nClean   lighting  \n"
        single = sanitize_prompt(raw)
        self.assertNotIn("\n", single)
        self.assertNotIn("pixar", single.lower())

        multi = sanitize_prompt(raw, preserve_newlines=True)
        self.assertEqual(
            multi,
            "3D animated storybook hero\nplayful cartoon rivalry dramatic stylized action\n\nClean lighting",
        )


if __name__ == "__main__":
    unittest.main()
