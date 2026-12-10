# Creator Onboarding & Zero Re-Setup Profile (`creator-profile.json`)

Baca playbook ini **hanya** jika Stage 0 mendeteksi `creator_profile.status` bernilai `"missing"` atau `"global_available"` *(Mode Standalone)*, atau saat kreator meminta mengganti/mengatur ulang profil channel.

---

## 1. Aturan 3-Tier Auto-Detect (Sekali Setup, Seterusnya Otomatis)
1. **`locked` (`<ROOT>/creator-profile.json` berstatus `"locked"`):**
   - **JANGAN** tanya setup lagi. Tampilkan ringkasan 1 baris (`Channel | Goal | Bahasa | Rasio | Style | Karakter | Jalur Default`) lalu langsung masuk **Stage 1**.
2. **`inferred_from_episodes` (sudah ada episode di `<ROOT>/episodes/` atau `projects/*/BIBLE.md`):**
   - **Skip onboarding otomatis**, warisi default (`style_preset`, `aspect_ratio`, `character`) dari episode terakhir, dan tawarkan 1 opsi ringkas untuk menyimpannya permanen ke `<ROOT>/creator-profile.json`.
3. **`global_available` (Mode Standalone tanpa profil lokal, tetapi ditemukan `~/.agikit-kreator/profile.json`):**
   - **Wajib konfirmasi 1× (`ask_question`):** *"Ditemukan profil global `<channel_name>`. Gunakan profil ini di folder aktif, atau buat profil baru?"* — jangan menyuntikkan profil global diam-diam agar brand proyek/klien berbeda tidak tercampur.
4. **`missing` (Pengguna Baru Pertama Kali):**
   - Ajukan **1 pertanyaan `ask_question`** yang ramah pemula:
     - `Pilih Starter Pack / Kompas Pemula (Direkomendasikan — 1 menit, cocok meski belum punya arah/karakter)`
     - `Setup Profil Custom (Sudah tahu niche, gaya & karakter)`
     - `Skip Setup & Langsung Produksi`
   - Jika memilih **Starter Pack / Kompas Pemula**, baca [./starter-packs.md](./starter-packs.md) untuk menawarkan **kartu tujuan** (`faceless_0_credit`, `affiliate_product`, `digital_product`, `story_series`, `deep_dive_tech`, atau `compass_3q` Kompas 3 Pertanyaan) + **3 Mode Karakter** (`none` / `preset` / `custom_builder` 30 detik).

---

## 2. Quick Setup 1 Menit (Tanya Ringkas, Simpan Permanen)
Kumpulkan field inti secara ringkas (isi otomatis dari Starter Pack bila kreator memilih Pack, cukup konfirmasi nama channel/topik agar pemula tidak mengetik panjang):
1. `creator_goal` (`faceless_0_credit` | `affiliate_product` | `digital_product` | `story_series` | `deep_dive_tech` | `custom`), `channel_name`, & `niche`
2. `language` (`id` | `en`) & `default_aspect` (`9:16` Shorts/Reels/TikTok | `16:9` Long-Form)
3. `default_style_preset` (`cyber-forensics` | `chalk-doodle` | `paper-comic` | `retro-console` | `line-diagram`)
4. `character_mode` (`none` tanpa karakter | `preset` bawaan | `custom_builder` 30 detik) + `default_characters` (`[]` bila `none`, atau `char-host-analyst` / `char-ai-bot` / `char-storybook-hero`) + `custom_character_brief` (opsional)
5. `default_path` (`A` Google Flow | `B` Animasi Kode 0-Kredit) & `target_platforms`

Simpan sebagai JSON berstatus `"status": "locked"` ke `<ROOT>/creator-profile.json` (berdasarkan `<plugin_root>/templates/creator-profile.template.json`).

---

## 3. Batas Aman Update & Multi-Mesin
- **Dilarang keras** menyimpan profil di dalam `~/.gemini/config/plugins/agikit-kreator/` karena folder plugin dihapus-salin bersih oleh `install.py --fix` / `doctor --fix` setiap update.
- Bila kreator ingin memakai profil yang sama di folder kosong mana saja (*Mode Standalone Anywhere*), tawarkan menyalin salinan ter-lock ke **`~/.agikit-kreator/profile.json`**.
- File `<ROOT>/creator-profile.json`, `BRAND-BIBLE.local.md`, `QA-RULEBOOK.local.md`, `trend-bank.local.md`, `VIDEO-DESIGN.local.md`, dan `CONTENT-BANK.csv` **semua di-gitignore** — aman dari konflik `git pull` maupun kebocoran ke repo publik.
- Biarkan `studio/BRAND-BIBLE.md` tetap sebagai acuan upstream (*read-only*); catatan editorial khusus channel disimpan ke `<ROOT>/BRAND-BIBLE.local.md`.
