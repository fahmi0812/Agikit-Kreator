# Agikit Kreator Plugin (`/agikit-kreator`)

Plugin resmi Antigravity untuk **[Agikit Kreator](https://github.com/fahmi0812/Agikit-Kreator)** — *Cross-OS Story-First Guided Creative Production Studio*.

## Fitur & Dual-Mode
1. **Mode Full Studio:** Otomatis terhubung ke `studio/` CLI (`uv run studio ...`, 8 preset, validasi JSON Schema, offline `prompts.html`, `doctor --fix`).
2. **Mode Standalone Anywhere:** Tetap berjalan penuh di folder kosong atau mesin mana saja menggunakan template bawaan di `./templates/` (`QA-RULEBOOK.default.md`, `CONTENT-BANK.template.csv`, `creator-profile.template.json`, `trend-bank.template.md`, & `VIDEO-DESIGN.template.md`).
3. **Alur 5 Tahap:**
   - **Stage 0–2:** Auto-detect OS + self-heal, Bank Starter Pack & Kompas Pemula 3 Pertanyaan, 3-Tier Funnel (`TOF/MOF/BOF`), 30-Day Local Trend Bank + Remix Matrix anti-boring, Multi-Reference `VIDEO-DESIGN.local.md`, Anti-Slop Socratic ideation, Hook Room (3s Mute-Test + Loop-First Ending), 5-Block Formula + Kamus Kamera, & `BIBLE.md`.
   - **Stage 3 — Jalur A:** Google Flow Video (`Veo 3.1` & `Gemini Omni 1.2 Flash`) + `Flow Music (Lyria)` + `S00`/`SNN_anchor.png` Gate + VO-first `ffmpeg`.
   - **Stage 3 — Jalur B:** Animasi Kode 0-Kredit (`window.renderAt` + `ffmpeg image2pipe` / Remotion).
   - **Stage 4–5:** Contact sheet 12-frame, *The Fixer*, *Humanize Pass*, verifikasi video pra-publish, 6-platform `publish_pack.md`, & `CONTENT-BANK.csv`.
4. **Kepatuhan Monetisasi & Provenance AI 2025–2027 (`QA-14`):** Guardrail lintas platform untuk YouTube (YPP 2025–2027, SynthID/C2PA, Shopping Affiliate), Meta (IG/FB Originality, *CMP*, maks. 5 hashtag IG, label *"AI info"* Des 2026), dan TikTok (CHR/CPL Shop, Likeness Detection, & *post-`ffmpeg` AI disclosure*).

## Instalasi Lintas OS (Clean Copy, Tanpa Symlink)
Dari root repo `Agikit-Kreator`:

- **Linux / macOS / WSL2:**
  ```bash
  python3 scripts/install.py --fix --json
  ```
- **Windows (PowerShell / CMD):**
  ```powershell
  py -3 scripts/install.py --fix --json
  ```

Atau salin manual folder `plugins/agikit-kreator/` ke:
- Linux / macOS / WSL2: `~/.gemini/config/plugins/agikit-kreator`
- Windows: `%USERPROFILE%\.gemini\config\plugins\agikit-kreator`
