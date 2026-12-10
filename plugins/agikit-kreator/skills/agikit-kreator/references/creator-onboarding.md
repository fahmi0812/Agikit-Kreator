# Creator Onboarding & Zero Re-Setup Profile (`creator-profile.json`)

Baca playbook ini **hanya** jika Stage 0 mendeteksi `creator_profile.status` bernilai `"missing"` atau `"global_available"` *(Mode Standalone)*, atau saat kreator meminta mengganti/mengatur ulang profil channel.

---

## 1. Aturan 3-Tier Auto-Detect (Sekali Setup, Seterusnya Otomatis)
1. **`locked` (`<ROOT>/creator-profile.json` berstatus `"locked"`):**
   - **JANGAN** tanya setup lagi. Tampilkan ringkasan 1 baris (`Channel | Bahasa | Rasio | Style | Karakter | Jalur Default`) lalu langsung masuk **Stage 1**.
2. **`inferred_from_episodes` (sudah ada episode di `<ROOT>/episodes/` atau `projects/*/BIBLE.md`):**
   - **Skip onboarding otomatis**, warisi default (`style_preset`, `aspect_ratio`, `character`) dari episode terakhir, dan tawarkan 1 opsi ringkas untuk menyimpannya permanen ke `<ROOT>/creator-profile.json`.
3. **`global_available` (Mode Standalone tanpa profil lokal, tetapi ditemukan `~/.agikit-kreator/profile.json`):**
   - **Wajib konfirmasi 1× (`ask_question`):** *"Ditemukan profil global `<channel_name>`. Gunakan profil ini di folder aktif, atau buat profil baru?"* — jangan menyuntikkan profil global diam-diam agar brand proyek/klien berbeda tidak tercampur.
4. **`missing` (Pengguna Baru Pertama Kali):**
   - Ajukan **1 pertanyaan `ask_question`**:
     - `Setup Profil Kreator Cepat (1 menit)`
     - `Skip Setup & Langsung Produksi`

---

## 2. Quick Setup 1 Menit (Tanya Ringkas, Simpan Permanen)
Kumpulkan maksimal 6–7 field inti dalam 1–2 putaran singkat (beri opsi default yang masuk akal agar kreator tidak mengetik panjang):
1. `channel_name` & `niche` (topik utama konten)
2. `language` (`id` | `en`) & `default_aspect` (`9:16` Shorts/Reels/TikTok | `16:9` Long-Form)
3. `default_style_preset` (`cyber-forensics` | `chalk-doodle` | `paper-comic` | `retro-console` | `line-diagram`)
4. `default_characters` (`char-host-analyst`, `char-ai-bot`, `char-storybook-hero` — rekomendasikan 1–2 karakter tetap demi konsistensi)
5. `default_path` (`A` Google Flow | `B` Animasi Kode 0-Kredit) & `target_platforms`

Simpan sebagai JSON berstatus `"status": "locked"` ke `<ROOT>/creator-profile.json` (berdasarkan `<plugin_root>/templates/creator-profile.template.json`).

---

## 3. Batas Aman Update & Multi-Mesin
- **Dilarang keras** menyimpan profil di dalam `~/.gemini/config/plugins/agikit-kreator/` karena folder plugin dihapus-salin bersih oleh `install.py --fix` / `doctor --fix` setiap update.
- Bila kreator ingin memakai profil yang sama di folder kosong mana saja (*Mode Standalone Anywhere*), tawarkan menyalin salinan ter-lock ke **`~/.agikit-kreator/profile.json`**.
- File `<ROOT>/creator-profile.json`, `BRAND-BIBLE.local.md`, `QA-RULEBOOK.local.md`, dan `CONTENT-BANK.csv` **semua di-gitignore** — aman dari konflik `git pull` maupun kebocoran ke repo publik.
- Biarkan `studio/BRAND-BIBLE.md` tetap sebagai acuan upstream (*read-only*); catatan editorial khusus channel disimpan ke `<ROOT>/BRAND-BIBLE.local.md`.
