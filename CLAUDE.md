# AGENTS.md — Agikit Kreator (Fokus Kreator v3 Lean Universal Entrypoint)

Selamat datang di **Agikit Kreator** (*Fokus Kreator v3 Lean*) — studio perencanaan cerita & penyusun prompt video berurutan (*Story-First Sequential Video Prompt Studio*) tanpa otomasi browser berat atau render lokal.

Instruksi ini berlaku untuk **semua AI harness** (Antigravity, Claude Code, Codex, Cursor, Windsurf).

---

## 1. Langkah Wajib Pertama di Setiap Sesi (Self-Bootstrap & Self-Heal)
Sebelum melakukan pekerjaan produksi atau pengembangan apa pun, **WAJIB** jalankan:
```bash
cd studio && uv run studio doctor --json
```
- Jika ada item `REQUIRED` (`python_3_12`, `uv`, `studio_presets`, `studio_episodes`, `schema_episode`), `content_bank`, atau `plugin_installed` yang berstatus **`MISSING` atau `OUTDATED`**, jalankan auto-repair lintas OS:
  - `python3 scripts/install.py --fix --json` *(Windows: `py -3 scripts/install.py --fix --json`)* atau `cd studio && uv run studio doctor --fix --json`.
  - Jika `uv` atau `ffmpeg` belum terpasang, ikuti `fix_commands` sesuai OS aktif dengan izin user.
- Jika `google_genai` atau `GEMINI_API_KEY` (`OPTIONAL`) belum terpasang dan user ingin memakai `studio draft-ai`, rujuk [studio/SETUP-CHECKLIST.md](./studio/SETUP-CHECKLIST.md).
- **Jangan pernah** membaca, mencetak, atau menyalin isi `studio/.env`, `Kredensial/`, atau file kredensial apa pun ke log, terminal, atau Git.

---

## 2. Alur Kerja Inti v3 Lean (Manual-First & Opsional `/agikit-kreator`)
1. **Pilih Preset & Buat Episode:** `cd studio && uv run studio new --id <ep_id> --title "..." --style cyber-forensics --aspect 16:9`
2. **Draft Cerita (Opsional AI / Manual):** `uv run studio draft-ai <ep_id>` (atau edit `studio/episodes/<ep_id>/episode.json` langsung)
3. **Export Prompt Pack:** `uv run studio export <ep_id>` → menghasilkan `prompts.md` & `prompts.html` (*self-contained* dengan tombol 1-click Copy + checklist lokal)
4. **Eksekusi Berurutan:**
   - **Mode Manual:** Generate **S00 (Reference Sheet #00)** terlebih dahulu di tool video/gambar pilihan kreator, lalu salin-tempel **S01..SNN** secara berurutan dengan tetap melampirkan Reference Sheet #00, dan tandai progres via `uv run studio mark <ep_id> <S00|S01> done`.
   - **Mode Plugin Opsional (`/agikit-kreator`):** Di Antigravity, plugin `agikit-kreator` mengorkestrasi tool bawaan Antigravity (*Google Flow browser subagent*, *image generator*, *code animation*, `ffmpeg` ad-hoc) tanpa menambah dependensi apa pun ke `studio/pyproject.toml`, sambil tetap menjaga `prompts.html` sebagai fallback instan dan mendukung **Mode Standalone Anywhere**.

---

## 3. Peta Workspace & Zona
- **`studio/`** — Zona produksi aktif v3 Lean (lihat [studio/AGENTS.md](./studio/AGENTS.md), [studio/ARCHITECTURE.md](./studio/ARCHITECTURE.md), [studio/BRAND-BIBLE.md](./studio/BRAND-BIBLE.md), [studio/QA-RULEBOOK.md](./studio/QA-RULEBOOK.md)).
- **`studio/presets/`** — 5 preset gaya visual (`cyber-forensics`, `chalk-doodle`, `paper-comic`, `retro-console`, `line-diagram`) & 3 preset karakter (`char-host-analyst`, `char-ai-bot`, `char-storybook-hero`).
- **`studio/projects/`** — Continuity Bible (`<slug>/BIBLE.md`) untuk produksi Series & Movie lintas episode.
- **`studio/CONTENT-BANK.csv`, `studio/creator-profile.json`, `studio/QA-RULEBOOK.local.md`, `studio/trend-bank.local.md`, `studio/VIDEO-DESIGN.local.md`, & `studio/intake/references/`** — State kreator lokal yang *gitignored* (dibuat/dipulihkan aman dari `plugins/agikit-kreator/templates/` oleh `--fix`, sehingga `git pull` pembaruan plugin tidak konflik dan tidak membocorkan data affiliate pribadi ke repo publik).
- **`studio/schemas/episode_state.schema.json`** — Kontrak JSON Schema Draft 2020-12 untuk `episode.json` (divalidasi stdlib lewat `validate_episode`).
- **`scripts/install.py`** — Auto-installer & *self-healer* lintas OS (Linux/macOS/Windows/WSL2) berbasis Python stdlib murni.
- **`plugins/agikit-kreator/`** — Source plugin Antigravity (`/agikit-kreator`) yang disinkronkan bersih (*clean copy*, tanpa symlink) ke `~/.gemini/config/plugins/agikit-kreator/`.

---

## 4. Guardrails Non-Negotiable
1. **Zero Secret Leak:** Dilarang membaca/mencetak token/API key (`.env*`, `Kredensial/`, `*.log`, `credentials.json`).
2. **Safety & Trademark Sanitation:** Selalu pertahankan sanitasi kata merek & pemicu kebijakan (`sanitize_prompt`) di seluruh prompt ekspor.
3. **Zero Heavy Bloat:** Jangan tambahkan kembali dependensi browser automation, TTS/Whisper lokal, atau engine render ke `studio/pyproject.toml` tanpa izin eksplisit user.
4. **Defensive Forensics Only:** Dilarang tutorial exploit aktif atau deepfake penipuan.
