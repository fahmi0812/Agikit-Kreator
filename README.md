<p align="center">
  <img src="./assets/logo.png" alt="Agikit Kreator — Kreator Nih Boss" width="300" />
</p>

<h1 align="center">Agikit Kreator</h1>

<p align="center">
  <strong>KREATOR NIH BOSS</strong> — <em>Cross-OS Story-First AI Creative Production Studio & Self-Healing Antigravity Plugin</em> (<code>/agikit-kreator</code>)
</p>

<p align="center">
  <img src="https://img.shields.io/badge/OS-Linux%20%7C%20macOS%20%7C%20Windows%20%7C%20WSL2-0F172A?style=flat-square" alt="OS Support" />
  <img src="https://img.shields.io/badge/Python-3.12%20(0%20Mandatory%20Deps)-38BDF8?style=flat-square" alt="Python 3.12 Zero Mandatory Deps" />
  <img src="https://img.shields.io/badge/Antigravity-Plugin%20%2Fagikit--kreator-F59E0B?style=flat-square" alt="Antigravity Plugin" />
  <img src="https://img.shields.io/badge/License-MIT-22C55E?style=flat-square" alt="MIT License" />
</p>

---

## 1. AI Auto-Install & Self-Heal Prompt (1-Click Copy-Paste)

Salin prompt di bawah ini lalu **tempel langsung ke Antigravity** *(atau Claude Code, Codex, Cursor, Windsurf)*. Agen AI akan otomatis mendeteksi OS kamu, memasang `agikit-kreator`, menyesuaikan folder Antigravity, memperbaiki error yang muncul, dan memverifikasi semuanya sampai siap pakai:

```text
Install and self-heal Agikit Kreator (https://github.com/fahmi0812/Agikit-Kreator.git) on this machine and configure Antigravity automatically:

1. Detect my active OS (Linux, macOS, Windows PowerShell/CMD, or WSL2), shell, and Antigravity global plugins directory (~/.gemini/config/plugins on Linux/macOS/WSL2, %USERPROFILE%\.gemini\config\plugins on Windows).
2. Clone https://github.com/fahmi0812/Agikit-Kreator.git into a sensible workspace folder (or `git pull` if it is already cloned there). Always quote paths safely for my OS/shell.
3. Run the zero-dependency cross-OS installer & self-healer:
   - Linux / macOS / WSL2: python3 scripts/install.py --fix --json
   - Windows: py -3 scripts/install.py --fix --json
4. Inspect the JSON report:
   - If `uv`, `python_3_12`, or `ffmpeg_bin` is missing/outdated or any command fails, adapt to my OS using the `fix_commands` returned in the JSON output (ask my permission first if system-level package installation such as apt/brew/winget requires elevation), then re-run `install.py --fix --json`.
   - Once `uv` is ready, run `cd studio && uv run studio doctor --fix --json` (also verifying `python_3_12` and `plugin_installed`) and `uv run python -m unittest discover -s tests -v`. Fix any failing local check and verify all tests pass.
5. Verify the plugin `agikit-kreator` is cleanly installed without symlinks and discovered by Antigravity. Never manually edit `~/.gemini/config/config.json`, and never read or print `.env` or credential files.
6. Report the detected OS, plugin path, test/doctor status, and tell me I can immediately run `/agikit-kreator`.
```

---

## 2. Kompatibilitas OS & Instalasi Manual

| Platform | Shell | Lokasi Plugin Antigravity | Perintah Install & Self-Heal |
|---|---|---|---|
| **Linux** *(Ubuntu/Debian/Fedora/Arch)* | `bash` / `zsh` | `~/.gemini/config/plugins/agikit-kreator` | `python3 scripts/install.py --fix --json` |
| **macOS** *(Apple Silicon / Intel)* | `zsh` / `bash` | `~/.gemini/config/plugins/agikit-kreator` | `python3 scripts/install.py --fix --json` |
| **Windows 10 / 11** *(Native)* | `PowerShell` / `CMD` | `%USERPROFILE%\.gemini\config\plugins\agikit-kreator` | `py -3 scripts/install.py --fix --json` |
| **WSL2** *(Windows Subsystem for Linux)* | `bash` / `zsh` | `~/.gemini/config/plugins/agikit-kreator` | `python3 scripts/install.py --fix --json` |

### Langkah Manual Singkat
```bash
git clone https://github.com/fahmi0812/Agikit-Kreator.git
cd Agikit-Kreator
python3 scripts/install.py --fix --json   # Windows: py -3 scripts/install.py --fix --json
cd studio && uv run studio doctor --fix --json
```

> **Windows-Safe:** Seluruh repo bebas POSIX symlink (`CLAUDE.md` adalah file biasa yang identik dengan `AGENTS.md`, dan `scripts/install.py` menyalin plugin via *clean copy* tanpa symlink).

---

## 3. Alur Kerja Stage 0–5 (`/agikit-kreator`)

```mermaid
flowchart TD
    S0["Stage 0: Auto-Detect OS + Profil Kreator (Zero Re-Setup) + Self-Heal (--fix)"] --> S1{"Stage 1: Pilih Mode"}
    S1 -->|Produksi Baru| S2["Stage 2: Otak Cerita Anti-Slop (Outlier-vs-Flop + 3s Mute-Test + Loop-First + Kamus Kamera)"]
    S2 --> G1{"Gate 1: Approve Cerita?"}
    G1 -->|Approve: Jalur A| JA["Jalur A: Google Flow (S00 vs SNN_anchor, Veo 3.1 / Omni 1.2 Flash + Flow Music Lyria)"]
    G1 -->|Approve: Jalur B| JB["Jalur B: Animasi Kode 0-Kredit (window.renderAt + NB3 Live SVG + ffmpeg image2pipe)"]
    JA --> S4["Stage 4: QA 12-Frame Sheet, VO-First Ducking, The Fixer (No Blind Reroll)"]
    JB --> S4
    S4 --> G3{"Gate 3: Approve Final?"}
    G3 -->|Approve| S5["Stage 5: Verifikasi Video (0 Watermark) + Humanize + publish_pack.md (6 Platform Draft-Only)"]
    S5 --> Bank["studio/CONTENT-BANK.csv (Ide, Affiliate, Status, Metrik Retensi)"]
```

---

## 4. Fitur Unggulan & Self-Healing

- **Zero Mandatory Dependencies:** `studio/pyproject.toml` hanya memakai Python `3.12` stdlib murni (`dependencies = []`) — tidak ada bloat Playwright/Puppeteer/TTS lokal.
- **Self-Healing & Update Aman (`scripts/install.py --fix` & `uv run studio doctor --fix`):** Mendeteksi OS (`Linux`/`macOS`/`Windows`/`WSL2`), mendeteksi salinan plugin **`OUTDATED`**, menyinkronkan plugin tanpa symlink via *staging swap*, memulihkan direktori & `CONTENT-BANK.csv` dari `templates/`, serta menjaga `creator-profile.json`, `CONTENT-BANK.csv`, `QA-RULEBOOK.local.md`, `trend-bank.local.md`, `VIDEO-DESIGN.local.md`, dan `intake/references/` tetap *gitignored* agar aman saat `git pull`.
- **Ramah Pemula (Bank Starter Pack + Kompas 3 Pertanyaan + 3-Tier Funnel + 30-Day Trend Bank):** Pemula tanpa karakter maupun referensi cukup memilih Starter Pack (`Faceless 0-Modal`, `Affiliate Produk Nyata`, `Produk Digital`, `Cerita/Series`, `Deep-Dive Tech`, atau `Kompas 3 Pertanyaan`) + 3 mode karakter (`Tanpa Karakter`, `Preset`, atau `Mini Character Builder 30 Detik`), dipadukan **3-Tier Content Funnel (`TOF/MOF/BOF`)**, **Combinatorial Remix Matrix** anti-bosan, *Comment-to-Product Loop* (*platform-agnostic*), dan **`trend-bank.local.md` (TTL 30 hari)**.
- **Zero Re-Setup, Auto-Folder Referensi & Multi-Reference Video Design System:** Profil kreator otomatis terdeteksi lintas sesi (termasuk fallback opsional `~/.agikit-kreator/profile.json` untuk Standalone), dan 2–5 video referensi di `studio/intake/references/<slug>/` (*gitignored*) dapat disintesis menjadi **`VIDEO-DESIGN.local.md`** (*Design System Video* reusable lintas episode Jalur B & Jalur A).
- **Mode Standalone Anywhere:** Jika `/agikit-kreator` dipanggil di folder kosong di mesin lain tanpa repo utama, plugin otomatis memakai `plugins/agikit-kreator/scripts/kreator_env.py` dan template bawaan di `plugins/agikit-kreator/templates/` (`creator-profile.template.json`, `BRAND-BIBLE.template.md`, `QA-RULEBOOK.default.md`, `trend-bank.template.md`, `VIDEO-DESIGN.template.md`, & `CONTENT-BANK.template.csv`).
- **Offline Prompt Pack (`prompts.html`):** Cadangan copy-paste 1 klik yang tetap berjalan murni via `file://` tanpa internet maupun CDN.
- **Draft-Only / Human Final Click:** Stage 5 menghasilkan `publish_pack.md` ter-*humanize* untuk YouTube Shorts, TikTok, Shopee Video, Instagram Reels, Threads, dan X dengan menjaga keranjang affiliate & tombol Publish di kendali manusia agar akun aman dari *shadowban*.
- **Kepatuhan Monetisasi & Provenance AI 2025–2027 (`QA-14`):** Terkalibrasi terhadap aturan lintas platform terbaru YouTube (YPP 2025–2027, *Inauthentic Content*, SynthID/C2PA), Meta (IG/FB Originality, *CMP*, batas 5 hashtag IG, label *"AI info"* Des 2026), dan TikTok (CHR/CPL Shop, Likeness Detection, & *post-`ffmpeg` AI disclosure*).

### Perintah CLI Inti (`cd studio && uv run studio <cmd>`)
- `uv run studio doctor --fix --json` — cek OS, environment, serta perbaiki otomatis folder & plugin.
- `uv run studio presets --json` — daftar 5 style & 3 character preset.
- `uv run studio new --id <ep_id> --title "..." --style cyber-forensics --aspect 9:16` — buat episode baru.
- `uv run studio draft-ai <ep_id>` — susun draf via Gemini *(opsional: `uv sync --extra gemini` + `GEMINI_API_KEY`)*.
- `uv run studio export <ep_id>` — hasilkan `prompts.md` & `prompts.html`.
- `uv run studio mark <ep_id> <S00|S01> done` — perbarui status adegan.

---

## Dokumentasi Lanjutan
- [AGENTS.md](./AGENTS.md) · [CLAUDE.md](./CLAUDE.md)
- [studio/ARCHITECTURE.md](./studio/ARCHITECTURE.md)
- [studio/BRAND-BIBLE.md](./studio/BRAND-BIBLE.md)
- [studio/QA-RULEBOOK.md](./studio/QA-RULEBOOK.md)
- [plugins/agikit-kreator/README.md](./plugins/agikit-kreator/README.md)
