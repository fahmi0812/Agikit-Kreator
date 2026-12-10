# Architecture — Fokus Kreator v3 Lean (`studio/`)

> **Target Runtime:** Python `3.12` via `uv`, **0 dependensi wajib** (stdlib murni untuk alur inti; `google-genai>=1.0.0` opsional hanya untuk `studio draft-ai`).

---

## 1. Alur Data End-to-End (*Story-First, Manual Copy-Paste*)

```text
studio/presets/*.json (5 style + 3 character)
   │
   ▼  studio new / studio draft-ai (opsional Gemini)
studio/episodes/<ep_id>/episode.json  (tervalidasi schemas/episode_state.schema.json)
   │
   ▼  studio export <ep_id> (prompt_pack.py: sanitize_prompt + S00 + S01..SNN)
studio/episodes/<ep_id>/prompts.md & prompts.html (100% self-contained)
   │
   ▼  Kreator Copy-Paste Manual Berurutan
Generate S00 (Reference Sheet #00) -> Generate S01..SNN dengan acuan #00 -> studio mark done
```

---

## 2. Struktur Modul (`studio/studio_os/` & `studio/tools/`)

| Modul | Tanggung Jawab |
|---|---|
| `studio_os/core.py` | `STUDIO_ROOT`, `REPO_ROOT`, `resolve_safe_path` (anti path-traversal & secret denylist), `atomic_write_text` / `atomic_write_json` (`NamedTemporaryFile` + `os.replace`), `EnvVault` (zero-leak). |
| `studio_os/presets.py` | `list_presets` & `load_preset` untuk JSON polos di `studio/presets/` dengan validasi `SAFE_PRESET_ID_RE`. |
| `studio_os/episodes.py` | `compute_pacing_plan`, `STORY_GENRES`, CRUD `episode.json`, validasi schema stdlib (`validate_episode` dipanggil di `save_episode`), `mark_status` (`pending|copied|done`), serta `draft_story_ai` dengan lazy import `google.genai`. |
| `studio_os/prompt_pack.py` | `sanitize_prompt` (ID & EN, mendukung `preserve_newlines=True`), `build_reference_prompt` (S00), `compile_prompts` (S00 + S01..SNN dengan lock kontinuitas + preset modifier), `render_markdown` (pagar 4 backtick aman), `render_html` (offline, escape XSS, `DOM.textContent` + fallback clipboard `file://`, `localStorage` progress). |
| `studio_os/cli.py` | Entrypoint `uv run studio <doctor|presets|new|list|show|draft-ai|export|mark>`. |
| `tools/doctor.py` | Diagnostik `REQUIRED` (`python_3_12`, `uv`, `studio_presets`, `studio_episodes`, `schema_episode`) & `OPTIONAL` (`google_genai`, `GEMINI_API_KEY`, `ffmpeg_bin`, `plugin_installed`). |

---

## 3. Kontrak Data `episode.json` (`schemas/episode_state.schema.json`)

- JSON Schema **Draft 2020-12** dengan `additionalProperties: false` di root, `character`, `reference_sheet`, dan `scene` (ditegakkan saat `save_episode()` via `validate_episode()`).
- `aspect_ratio`: `"16:9"` atau `"9:16"`.
- `story_length`: `"ringkas"` (125 WPM), `"sedang"` (150 WPM), `"padat"` (175 WPM).
- `target_duration_sec`: integer `15..180`.
- `status` (`reference_sheet.status` dan `scenes[*].status`): hanya `["pending", "copied", "done"]`.

---

## 4. Batas Plugin Tipis (`/agikit-kreator`) & Pemisahan Data Kreator
- **Plugin Antigravity (`plugins/agikit-kreator/`):** Bertindak sebagai layer orkestrasi (*Stage 0 Preflight & Auto-Detect Profil Kreator + 1 Otak Cerita + Jalur A Google Flow Video/Music + Jalur B Animasi Kode 0-kredit + Stage 5 Distribusi*) memakai tool bawaan Antigravity + `ffmpeg` ad-hoc, tanpa menambah dependensi Python di `studio/pyproject.toml`. Mendukung **Mode Full Studio** maupun **Mode Standalone Anywhere**.
- **Kernel Stdlib Bersama (`plugins/agikit-kreator/scripts/kreator_env.py`):** Dipakai bersama oleh `scripts/install.py`, `studio/tools/doctor.py`, dan Mode Standalone untuk deteksi OS/package-manager, deteksi plugin **`OUTDATED`** (membandingkan hash pohon file dengan mengabaikan `.DS_Store`), *clean-copy* via *staging swap* bebas symlink, `probe_workspace()` 3-tier profil kreator, dan pemindai auto-folder referensi (`intake/references/`).
- **Pemisahan Kode Upstream vs Data Kreator (Anti-Konflik `git pull` & Anti-Leak):** Template kanonik tinggal di `plugins/agikit-kreator/templates/` (`CONTENT-BANK.template.csv`, `QA-RULEBOOK.default.md`, `creator-profile.template.json`, `BRAND-BIBLE.template.md`), sedangkan data aktif kreator (`studio/creator-profile.json`, `studio/CONTENT-BANK.csv`, `studio/QA-RULEBOOK.local.md`, `studio/BRAND-BIBLE.local.md`, `studio/projects/`, `studio/episodes/`, `studio/intake/references/`) sepenuhnya **gitignored** agar pembaruan plugin tidak pernah bentrok maupun membocorkan link affiliate pribadi.
- **Distribusi & Affiliate (`stage-5-distribution-affiliate.md`):** Menghasilkan `studio/episodes/<ep_id>/publish_pack.md` ter-*humanize* untuk 6 platform dengan batas aman **Draft-Only / Human Final Click**.
