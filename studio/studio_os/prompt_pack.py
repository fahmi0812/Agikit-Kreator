"""Sequential copy-paste prompt pack compiler & exporters (Markdown + self-contained HTML)."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

from studio_os.core import atomic_write_text
from studio_os.presets import DEFAULT_STYLE_PRESET, load_preset

TRADEMARK_RE = re.compile(r"\b(pixar|disney|dreamworks|ghibli|marvel|dc comics)\b", re.IGNORECASE)
_SAFETY_REPLACEMENTS: list[tuple[re.Pattern[str], str]] = [
    (TRADEMARK_RE, "3D animated storybook"),
    (re.compile(r"\bsuperman\b", re.IGNORECASE), "caped flying comic hero"),
    (re.compile(r"\b(batman|badman|bat-man)\b", re.IGNORECASE), "masked dark-caped comic hero"),
    (re.compile(r"\b(spiderman|spider-man)\b", re.IGNORECASE), "agile masked comic hero"),
    (re.compile(r"\b(ironman|iron man)\b", re.IGNORECASE), "armored futuristic comic hero"),
    (re.compile(r"\bhulk\b", re.IGNORECASE), "giant green cartoon hero"),
    (
        re.compile(r"\b(berantem brutal|tarung brutal|pukulan brutal|tawuran)\b", re.IGNORECASE),
        "playful cartoon rivalry",
    ),
    (
        re.compile(r"\b(berantem|bertarung|berkelahi|gelut|hantam|menghantam|baku hantam)\b", re.IGNORECASE),
        "playful cartoon rivalry",
    ),
    (
        re.compile(r"\b(brutal|sadis|kejam|bengis|violent|violence|gore|gory)\b", re.IGNORECASE),
        "dramatic stylized action",
    ),
    (
        re.compile(
            r"\b(mukul|memukul|pukul|digebuk|gebuk|gebukin|menghajar|hajar|tampar|menampar|tendang|menendang|"
            r"punch|punching|beat up|beating|fight|fighting)\b",
            re.IGNORECASE,
        ),
        "slapstick cartoon action",
    ),
    (re.compile(r"\b(darah|berdarah|blood|bloody|bleeding)\b", re.IGNORECASE), "dramatic comic dust cloud"),
    (
        re.compile(
            r"\b(bunuh|membunuh|dibunuh|tewas|mati|pembunuhan|kill|killing|murder|dead|death|corpse)\b",
            re.IGNORECASE,
        ),
        "dramatic stylized cartoon defeat",
    ),
    (
        re.compile(
            r"\b(senjata|pistol|senapan|tembak|menembak|pisau|pedang|bom|ledakan|gun|knife|sword|shoot|shooting|weapon)\b",
            re.IGNORECASE,
        ),
        "playful cartoon prop",
    ),
]


def sanitize_prompt(text: str, *, preserve_newlines: bool = False) -> str:
    """Clean trademark and safety/content-policy trigger words (ID & EN) from prompts."""
    out = str(text or "")
    for pat, repl in _SAFETY_REPLACEMENTS:
        out = pat.sub(repl, out)
    if preserve_newlines:
        lines = [" ".join(line.split()) for line in out.splitlines()]
        while lines and not lines[0]:
            lines.pop(0)
        while lines and not lines[-1]:
            lines.pop()
        return "\n".join(lines)
    return " ".join(out.split()).strip()


def build_reference_prompt(episode: dict[str, Any], preset: dict[str, Any] | None = None) -> str:
    """Build Prompt #00 (Character & Environment Master Reference Sheet)."""
    aspect = str(episode.get("aspect_ratio") or "16:9")
    chars = episode.get("characters") or []
    char_parts: list[str] = []
    for char in chars:
        name = str(char.get("name") or "Character").strip()
        role = str(char.get("role") or "").strip()
        appearance = str(char.get("appearance") or name).strip()
        label = f"{name} ({role})" if role else name
        char_parts.append(f"{label}: {appearance}")

    chars_block = "; ".join(char_parts) if char_parts else "consistent lead character design"
    env = str(episode.get("environment") or episode.get("topic") or episode.get("title") or "clean studio set").strip()
    modifier = str((preset or {}).get("prompt_modifier") or "").strip()

    segments = [
        "Master Character & Environment Reference Sheet (#00), multi-angle character turnaround (front, three-quarter, side expression) plus key environment establishing frame",
        f"Characters: {chars_block}",
        f"Environment: {env}",
        modifier,
        f"Aspect ratio {aspect}, clean unlabelled reference layout, no text overlay, no watermarks, consistent colors and wardrobe across all panels",
    ]
    return sanitize_prompt(". ".join(part for part in segments if part))


def compile_prompts(
    episode: dict[str, Any],
    *,
    presets_dir: Path | None = None,
) -> dict[str, Any]:
    """Compile ordered prompt pack: S00 Reference Sheet + S01..SNN scene prompts."""
    style_id = str(episode.get("style_preset") or DEFAULT_STYLE_PRESET)
    preset = load_preset(style_id, presets_dir=presets_dir, expected_kind="style")
    modifier = str(preset.get("prompt_modifier") or "").strip()
    preset_neg = str(preset.get("negative_prompt") or "").strip()
    aspect = str(episode.get("aspect_ratio") or "16:9")

    ref_data = episode.get("reference_sheet") or {}
    ref_raw = str(ref_data.get("prompt") or "").strip()
    ref_prompt = sanitize_prompt(ref_raw) if ref_raw else build_reference_prompt(episode, preset)
    if modifier and modifier.lower() not in ref_prompt.lower():
        ref_prompt = sanitize_prompt(f"{ref_prompt}. {modifier}")
    ref_neg = sanitize_prompt(str(ref_data.get("negative_prompt") or preset_neg))

    items: list[dict[str, Any]] = [
        {
            "id": "S00",
            "kind": "reference_sheet",
            "scene_type": "reference",
            "title": "Reference Sheet #00 — Karakter & Lingkungan",
            "duration_sec": None,
            "narration": "",
            "camera_notes": "Generate gambar referensi ini terlebih dahulu, lalu lampirkan sebagai acuan konsistensi di S01..SNN.",
            "prompt": ref_prompt,
            "negative_prompt": ref_neg,
            "status": str(ref_data.get("status") or "pending"),
        }
    ]

    continuity_lock = (
        "Maintain strict visual, facial, wardrobe, palette, and environment consistency with Reference Sheet #00"
    )
    for idx, scene in enumerate(episode.get("scenes") or [], 1):
        sid = str(scene.get("id") or f"S{idx:02d}")
        visual = str(scene.get("visual_prompt") or "").strip()
        cam = str(scene.get("camera_notes") or "").strip()
        scene_neg = str(scene.get("negative_prompt") or preset_neg).strip()

        parts = [continuity_lock, visual, cam, modifier, f"Aspect ratio {aspect}"]
        compiled = sanitize_prompt(". ".join(p for p in parts if p))
        items.append(
            {
                "id": sid,
                "kind": "scene",
                "scene_type": str(scene.get("scene_type") or "spotlight"),
                "title": str(scene.get("title") or f"Adegan {idx}"),
                "duration_sec": scene.get("duration_sec"),
                "narration": str(scene.get("narration") or "").strip(),
                "camera_notes": cam,
                "prompt": compiled,
                "negative_prompt": sanitize_prompt(scene_neg),
                "status": str(scene.get("status") or "pending"),
            }
        )

    return {
        "episode_id": str(episode.get("episode_id") or ""),
        "title": str(episode.get("title") or ""),
        "style_preset": str(preset["id"]),
        "style_name": str(preset.get("name") or preset["id"]),
        "aspect_ratio": aspect,
        "target_duration_sec": episode.get("target_duration_sec"),
        "story_length": episode.get("story_length"),
        "items": items,
    }


def _fence_for(text: str) -> str:
    return "````" if "```" in text else "```"


def render_markdown(pack: dict[str, Any]) -> str:
    """Render sequential copy-paste prompt pack to Markdown (`prompts.md`)."""
    lines: list[str] = [
        f"# Prompt Pack: {pack.get('title') or pack.get('episode_id')}",
        "",
        f"- **Episode ID:** `{pack.get('episode_id')}`",
        f"- **Style Preset:** `{pack.get('style_preset')}` ({pack.get('style_name')})",
        f"- **Aspect Ratio:** `{pack.get('aspect_ratio')}`",
    ]
    if pack.get("target_duration_sec"):
        lines.append(
            f"- **Target Durasi / Ritme:** {pack.get('target_duration_sec')} detik ({pack.get('story_length') or 'sedang'})"
        )
    lines.extend(
        [
            "",
            "> **Alur Manual:** Generate **S00 (Reference Sheet #00)** terlebih dahulu, lalu pakai hasilnya sebagai gambar referensi saat men-generate **S01..SNN** secara berurutan.",
            "",
        ]
    )

    for item in pack.get("items") or []:
        sid = item.get("id", "S00")
        title = item.get("title", "")
        status = item.get("status", "pending")
        dur = item.get("duration_sec")
        meta = f"[{status}]" + (f" · ~{dur}s" if dur else "")
        lines.append(f"## {sid} — {title} {meta}".strip())
        lines.append("")
        if item.get("narration"):
            lines.append(f"**Narasi:** {item['narration']}")
            lines.append("")
        if item.get("camera_notes"):
            lines.append(f"**Kamera / Catatan:** {item['camera_notes']}")
            lines.append("")
        prompt_text = str(item.get("prompt") or "")
        fence = _fence_for(prompt_text)
        lines.append("**Visual Prompt (Copy-Paste):**")
        lines.append(f"{fence}text")
        lines.append(prompt_text)
        lines.append(fence)
        lines.append("")
        neg_text = str(item.get("negative_prompt") or "")
        if neg_text:
            neg_fence = _fence_for(neg_text)
            lines.append("**Negative Prompt:**")
            lines.append(f"{neg_fence}text")
            lines.append(neg_text)
            lines.append(neg_fence)
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_html(pack: dict[str, Any]) -> str:
    """Render 100% self-contained offline HTML prompt sheet (`prompts.html`)."""
    ep_id = str(pack.get("episode_id") or "")
    ep_title = html.escape(str(pack.get("title") or ep_id), quote=True)
    style_label = html.escape(f"{pack.get('style_name') or pack.get('style_preset')} ({pack.get('aspect_ratio')})", quote=True)
    storage_key_json = (
        json.dumps(f"fk_v3_progress_{ep_id}")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )
    items = pack.get("items") or []

    cards_html: list[str] = []
    for idx, item in enumerate(items):
        sid = html.escape(str(item.get("id") or f"S{idx:02d}"), quote=True)
        title = html.escape(str(item.get("title") or ""), quote=True)
        kind_badge = "MASTER REF #00" if item.get("kind") == "reference_sheet" else html.escape(str(item.get("scene_type") or "scene").upper(), quote=True)
        dur = item.get("duration_sec")
        dur_html = f'<span class="pill">~{html.escape(str(dur), quote=True)}s</span>' if dur else ""
        narration = str(item.get("narration") or "").strip()
        cam = str(item.get("camera_notes") or "").strip()
        prompt_esc = html.escape(str(item.get("prompt") or ""), quote=True)
        neg_raw = str(item.get("negative_prompt") or "").strip()
        neg_esc = html.escape(neg_raw, quote=True)
        is_done_initial = item.get("status") == "done"
        checked_attr = " checked" if is_done_initial else ""

        narration_html = (
            f'<div class="meta-block"><span class="label">Narasi</span><p class="narration">{html.escape(narration, quote=True)}</p></div>'
            if narration
            else ""
        )
        cam_html = (
            f'<div class="meta-block"><span class="label">Kamera / Catatan</span><p class="cam">{html.escape(cam, quote=True)}</p></div>'
            if cam
            else ""
        )
        neg_html = (
            f'<div class="neg-box"><div class="row-between"><span class="label">Negative Prompt</span>'
            f'<button type="button" class="btn-ghost copy-btn" data-target="neg-{idx}">Salin Negative</button></div>'
            f'<pre id="neg-{idx}" class="prompt-pre neg-pre">{neg_esc}</pre></div>'
            if neg_raw
            else ""
        )
        card_cls = "card ref-card" if item.get("kind") == "reference_sheet" else "card"

        cards_html.append(
            f'<article class="{card_cls}" data-item-id="{sid}">'
            f'<header class="card-head">'
            f'<div class="card-title-group"><span class="sid">{sid}</span><span class="pill accent">{kind_badge}</span>{dur_html}<h2>{title}</h2></div>'
            f'<label class="done-toggle"><input type="checkbox" class="done-cb" data-item-id="{sid}"{checked_attr}><span>Selesai</span></label>'
            f'</header>'
            f'{narration_html}'
            f'{cam_html}'
            f'<div class="prompt-box">'
            f'<div class="row-between"><span class="label">Visual Prompt</span>'
            f'<button type="button" class="btn-primary copy-btn" data-target="prompt-{idx}">Salin Prompt</button></div>'
            f'<pre id="prompt-{idx}" class="prompt-pre">{prompt_esc}</pre>'
            f'</div>'
            f'{neg_html}'
            f'</article>'
        )

    total_count = len(items)
    joined_cards = "\n".join(cards_html)
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{ep_title} — Fokus Kreator v3 Prompt Sheet</title>
<style>
  :root {{
    --bg: #0b0f17;
    --surface: #131b2e;
    --surface-2: #1a243d;
    --border: #2a395c;
    --text: #f8fafc;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --accent-2: #22c55e;
    --warn: #f59e0b;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
  }}
  .wrap {{ max-width: 960px; margin: 0 auto; padding: 24px 16px 64px; }}
  .topbar {{
    position: sticky; top: 0; z-index: 10;
    background: rgba(11, 15, 23, 0.94);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border);
    padding: 14px 16px;
    margin: 0 -16px 24px;
    display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
  }}
  .title-box h1 {{ margin: 0; font-size: 1.25rem; }}
  .subtitle {{ color: var(--muted); font-size: 0.875rem; margin-top: 2px; }}
  .controls {{ display: flex; align-items: center; gap: 12px; }}
  .progress-pill {{
    background: var(--surface-2); border: 1px solid var(--border);
    border-radius: 999px; padding: 6px 12px; font-size: 0.875rem; font-weight: 600;
  }}
  .btn-primary, .btn-ghost {{
    cursor: pointer; border-radius: 8px; font-size: 0.85rem; font-weight: 600; padding: 7px 12px; border: 1px solid transparent;
  }}
  .btn-primary {{ background: var(--accent); color: #06131f; }}
  .btn-primary:hover {{ filter: brightness(1.08); }}
  .btn-ghost {{ background: var(--surface-2); color: var(--text); border-color: var(--border); }}
  .btn-ghost:hover {{ border-color: var(--accent); }}
  .cards {{ display: flex; flex-direction: column; gap: 16px; }}
  .card {{
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px;
    transition: opacity 0.15s ease, border-color 0.15s ease;
  }}
  .card.ref-card {{ border-color: var(--warn); }}
  .card.is-done {{ opacity: 0.65; border-color: var(--accent-2); }}
  .card-head {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; margin-bottom: 12px; }}
  .card-title-group {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }}
  .card-title-group h2 {{ margin: 0; font-size: 1.05rem; }}
  .sid {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-weight: 700; color: var(--accent); font-size: 0.95rem; }}
  .pill {{
    font-size: 0.72rem; font-weight: 700; letter-spacing: 0.04em;
    padding: 2px 8px; border-radius: 999px; background: var(--surface-2); border: 1px solid var(--border); color: var(--muted);
  }}
  .pill.accent {{ color: var(--text); border-color: var(--accent); }}
  .done-toggle {{ display: inline-flex; align-items: center; gap: 6px; cursor: pointer; font-size: 0.875rem; font-weight: 600; }}
  .done-toggle input {{ width: 16px; height: 16px; accent-color: var(--accent-2); cursor: pointer; }}
  .meta-block {{ margin-bottom: 10px; }}
  .meta-block p {{ margin: 2px 0 0; }}
  .narration {{ color: #e2e8f0; }}
  .cam {{ color: var(--muted); font-size: 0.9rem; }}
  .label {{ font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); font-weight: 700; }}
  .row-between {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px; }}
  .prompt-box, .neg-box {{ margin-top: 10px; }}
  .prompt-pre {{
    margin: 0; padding: 12px; border-radius: 8px; background: #080c14; border: 1px solid var(--border);
    white-space: pre-wrap; word-break: break-word; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.875rem;
  }}
  .neg-pre {{ color: var(--muted); font-size: 0.8rem; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <div class="title-box">
      <h1>{ep_title}</h1>
      <div class="subtitle">Episode <code>{html.escape(ep_id, quote=True)}</code> &middot; {style_label}</div>
    </div>
    <div class="controls">
      <div id="progress-counter" class="progress-pill">0 / {total_count} Selesai</div>
      <button id="reset-checklist-btn" type="button" class="btn-ghost">Reset Checklist</button>
    </div>
  </div>
  <main class="cards">
{joined_cards}
  </main>
</div>
<script>
(function () {{
  var STORAGE_KEY = {storage_key_json};
  var checkboxes = Array.prototype.slice.call(document.querySelectorAll('.done-cb'));
  var counterEl = document.getElementById('progress-counter');
  var resetBtn = document.getElementById('reset-checklist-btn');

  function loadProgress() {{
    try {{
      var raw = window.localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {{}};
    }} catch (err) {{
      return {{}};
    }}
  }}

  function saveProgress(map) {{
    try {{
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(map));
    }} catch (err) {{
      /* ignore localStorage quota/private-mode errors */
    }}
  }}

  function syncUI(savedMap) {{
    var doneCount = 0;
    checkboxes.forEach(function (cb) {{
      var id = cb.getAttribute('data-item-id');
      if (Object.prototype.hasOwnProperty.call(savedMap, id)) {{
        cb.checked = Boolean(savedMap[id]);
      }}
      var card = cb.closest('.card');
      if (card) {{
        card.classList.toggle('is-done', cb.checked);
      }}
      if (cb.checked) {{
        doneCount += 1;
      }}
    }});
    if (counterEl) {{
      counterEl.textContent = doneCount + ' / ' + checkboxes.length + ' Selesai';
    }}
  }}

  function fallbackCopy(text) {{
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.select();
    try {{
      document.execCommand('copy');
    }} finally {{
      document.body.removeChild(ta);
    }}
  }}

  function copyFromTarget(btn) {{
    var targetId = btn.getAttribute('data-target');
    var targetEl = targetId ? document.getElementById(targetId) : null;
    if (!targetEl) return;
    var text = targetEl.textContent || '';
    var orig = btn.textContent;
    function markCopied() {{
      btn.textContent = 'Disalin!';
      window.setTimeout(function () {{ btn.textContent = orig; }}, 1400);
    }}
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {{
      navigator.clipboard.writeText(text).then(markCopied, function () {{
        fallbackCopy(text);
        markCopied();
      }});
    }} else {{
      fallbackCopy(text);
      markCopied();
    }}
  }}

  var state = loadProgress();
  syncUI(state);

  checkboxes.forEach(function (cb) {{
    cb.addEventListener('change', function () {{
      var id = cb.getAttribute('data-item-id');
      state[id] = cb.checked;
      saveProgress(state);
      syncUI(state);
    }});
  }});

  if (resetBtn) {{
    resetBtn.addEventListener('click', function () {{
      state = {{}};
      try {{ window.localStorage.removeItem(STORAGE_KEY); }} catch (err) {{}}
      checkboxes.forEach(function (cb) {{ cb.checked = false; }});
      syncUI(state);
    }});
  }}

  document.querySelectorAll('.copy-btn').forEach(function (btn) {{
    btn.addEventListener('click', function () {{ copyFromTarget(btn); }});
  }});
}})();
</script>
</body>
</html>
"""


def export_episode(
    episode_id: str,
    *,
    episodes_dir: Path | None = None,
    presets_dir: Path | None = None,
) -> dict[str, Any]:
    """Compile episode prompts and export `prompts.md` and `prompts.html` atomically."""
    from studio_os.episodes import get_episode_path, load_episode

    episode = load_episode(episode_id, episodes_dir=episodes_dir)
    pack = compile_prompts(episode, presets_dir=presets_dir)
    ep_dir = get_episode_path(episode_id, episodes_dir=episodes_dir).parent
    md_path = ep_dir / "prompts.md"
    html_path = ep_dir / "prompts.html"

    atomic_write_text(md_path, render_markdown(pack))
    atomic_write_text(html_path, render_html(pack))
    return {
        "episode_id": pack["episode_id"],
        "prompts_md": str(md_path),
        "prompts_html": str(html_path),
        "item_count": len(pack["items"]),
        "pack": pack,
    }
