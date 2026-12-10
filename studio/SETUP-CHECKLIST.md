# Fokus Kreator v3 Lean — Setup & Optional AI Checklist

Checklist ini dipetakan langsung ke output `cd studio && uv run studio doctor --json`.

---

## 1. Kebutuhan Inti (`REQUIRED` — Otomatis Siap)
1. **Python 3.12 & `uv`:**
   ```bash
   cd studio && uv sync
   ```
2. **Struktur `studio/`:**
   - `studio/presets/` berisi minimal 1 preset JSON (bawaan: 5 style + 3 character).
   - `studio/episodes/` tersedia untuk menyimpan episode.
   - `studio/schemas/episode_state.schema.json` tersedia.

---

## 2. AI Story Drafting (`OPTIONAL` — Hanya jika memakai `studio draft-ai`)
Jika ingin menyusun naskah & prompt adegan otomatis memakai Gemini:

1. **Pasang extra `gemini`:**
   ```bash
   cd studio && uv sync --extra gemini
   ```
2. **Siapkan `studio/.env`:**
   ```bash
   cd studio && cp .env.example .env
   ```
   Isi `GEMINI_API_KEY` di `studio/.env` *(file ini ada di `.gitignore` — jangan pernah commit atau cetak isinya)*.

---

## 3. Verifikasi
```bash
cd studio
uv run studio doctor --json
uv run studio presets --json
```
- `uv run studio doctor --json` akan keluar dengan `exit 0` selama seluruh item `REQUIRED` berstatus `OK`.
- Tambahkan `--strict` (`uv run studio doctor --strict`) jika ingin memastikan item `OPTIONAL` (`google_genai` & `GEMINI_API_KEY`) juga siap.
