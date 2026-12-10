# AGENTS.md — Fokus Kreator v3 Lean (`studio/`)

Zona produksi ramping untuk menyusun cerita video, mengunci konsistensi lewat **Reference Sheet #00**, dan mengekspor prompt berurutan (`prompts.md` + `prompts.html`).

## Wajib Dibaca Sebelum Bekerja
- [../AGENTS.md](../AGENTS.md) — Aturan universal sesi (wajib jalankan `uv run studio doctor --json` di awal sesi).
- [SETUP-CHECKLIST.md](./SETUP-CHECKLIST.md) — Panduan opsional mengaktifkan `google-genai` dan `GEMINI_API_KEY` untuk `draft-ai`.
- [BRAND-BIBLE.md](./BRAND-BIBLE.md) — Identitas channel, metrik audit retensi, dan garis merah kebijakan konten.
- [QA-RULEBOOK.md](./QA-RULEBOOK.md) — Aturan QA visual lintas jalur (`QA-01..QA-13`).
- [CONTENT-BANK.csv](./CONTENT-BANK.csv) — Master Content Bank (ide, SKU/link affiliate, status 6 platform, & retensi).
- [ARCHITECTURE.md](./ARCHITECTURE.md) — Arsitektur v3 Lean, skema `episode.json`, dan kontrak kompilasi prompt.

## Perintah CLI Inti (`cd studio && uv run studio <cmd>`)
- `uv run studio doctor [--json] [--fix] [--strict]` — verifikasi `python_3_12`, `uv`, `studio_presets`, `studio_episodes`, `schema_episode`, serta item opsional (`google_genai`, `GEMINI_API_KEY`, `ffmpeg_bin`, `plugin_installed`); gunakan `--fix` untuk *self-heal* direktori & sinkronisasi plugin lintas OS.
- `uv run studio presets [--kind style|character] [--json]` — tampilkan preset gaya & karakter.
- `uv run studio new --id <ep_id> --title "..." --style cyber-forensics --aspect 16:9` — buat episode baru.
- `uv run studio list [--json]` / `uv run studio show <ep_id> [--json]` — lihat daftar atau detail episode.
- `uv run studio draft-ai <ep_id> [--topic-note "..."]` — susun cerita & visual prompt via Gemini *(opsional)*.
- `uv run studio export <ep_id>` — hasilkan `episodes/<ep_id>/prompts.md` & `episodes/<ep_id>/prompts.html`.
- `uv run studio mark <ep_id> <S00|S01..> <pending|copied|done>` — perbarui status item.
- `uv run python -m unittest discover -s tests -v` — jalankan seluruh test suite v3.

## Guardrails (NON-NEGOTIABLE)
- **Zero Secret Leak:** Jangan pernah membaca, mencetak, atau menaruh isi `.env*`, `Kredensial/`, atau `*.log` ke output, test, atau Git. Gunakan `.env` dummy di `tempfile.TemporaryDirectory()` saat menguji.
- **Safety & Trademark Sanitation:** Seluruh ekspor prompt wajib melewati `sanitize_prompt()`.
- **Offline HTML Safety:** `prompts.html` wajib bebas CDN eksternal dan bebas XSS (`html.escape(..., quote=True)` + `DOM.textContent`).
- **Defensive Forensics Only:** Dilarang tutorial exploit aktif atau deepfake penipuan.
