# Brand Bible — Solo Cyber, AI & System Forensics Studio

> **Status:** Draft siap dikunci bersama sebelum Episode #1 (`ep01_`).

---

## 1. Identitas Channel
- **Nama Channel:** `[TBD — diisi setelah diskusi]`
- **Tagline / Premis:** `[TBD — mis. "Visualizing how cyber attacks, AI failures, and hidden systems actually work."]`
- **Bahasa Utama:** `English-First` *(opsi ekspansi track audio/subtitle Indonesia setelah Ep #3–#5 stabil)*
- **Format & Ritme:** Long-Form `16:9` (5–8 menit, 1 episode per 10–14 hari) + 2–3 cutdown Shorts `9:16` (45–60 detik) dari video utama.

---

## 2. Target Audiens & Monetisasi Organik
- **Audiens Inti:** Software engineer, security analyst, AI builder, dan penggemar *tech mystery / post-mortem* global.
- **Sumber Pendapatan:**
  1. AdSense Long-Form global (`RPM` tinggi kategori Tech/Cyber/Edutainment).
  2. Sponsor & affiliate B2B organik (cloud/VPS, VPN, password manager, DevSecOps, lab keamanan) saat membahas mitigasi teknis.
  3. Produk digital turunan di `Polar.sh` / `Gumroad` (komponen diagram atau template riset).

---

## 3. Estetika Visual Anti-Slop (Fokus Kreator v3 Lean)
- **Alur Produksi Visual:** *Story-First Sequential Prompt Studio* (`episode.json` → `prompts.md` & `prompts.html`) dengan **Reference Sheet #00** untuk mengunci konsistensi visual lintas adegan secara manual di tool video/gambar pilihan kreator, tanpa mesin render lokal maupun otomasi browser berat.
- **Palet Warna:**
  - Background Utama: `[TBD — mis. #0B0F17 Deep Obsidian]`
  - Surface / Node: `[TBD — mis. #131B2E Slate Navy]`
  - Aksen Utama (Sistem Aman / Data): `[TBD — mis. #38BDF8 Cyan]`
  - Aksen Bahaya (Exploit / Anomali): `[TBD — mis. #F43F5E Crimson]`
  - Teks Utama: `[TBD — mis. #F8FAFC Off-White]`
- **Tipografi:** `[TBD — 1 font Display/Sans + 1 font Monospace untuk kode/terminal]`
- **Aturan Anti-Slop & Konsistensi Visual v3:**
  - **Reference Sheet #00 Wajib Pertama:** Generate **S00 (Reference Sheet #00)** terlebih dahulu dan lampirkan terus sebagai acuan konsistensi karakter serta latar saat men-generate `S01..SNN`.
  - **Preset Gaya & Karakter Konsisten:** Gunakan salah satu dari 5 preset gaya visual (`cyber-forensics`, `chalk-doodle`, `paper-comic`, `retro-console`, `line-diagram`) dan preset karakter tetap (`char-host-analyst`, `char-ai-bot`, `char-storybook-hero`) dengan aspect ratio eksplisit (`16:9` atau `9:16`).
  - **Kunci 1–2 Karakter Tetap & Anti-Redesign:** Pilih 1–2 karakter berulang (mis. duo `char-host-analyst` + `char-ai-bot`) untuk membangun kedekatan lintas episode, dan **jangan me-redesign karakter** yang sudah mencetak traksi.
  - **Visual Grammar & Komposisi Adegan:** Setiap adegan berfokus pada satu aksi/konsep visual yang jelas (`S01` bertipe `hook`, adegan tengah bertipe `spotlight`/`diagram`/`compare`/`timeline`, ditutup `takeaway`). Hindari HUD sudut yang ramai, counter statis, layout slide deck polos, dan teks kecil yang sulit dibaca.
  - **Sanitasi Aman Merek & Kebijakan:** Seluruh prompt ekspor wajib melewati `sanitize_prompt()` (bebas merek berhak cipta dan pemicu kebijakan).
  - Maksimal 1 aksen warna dominan per adegan; jaga keterbacaan elemen visual utama pada frame `16:9` maupun `9:16`.

---

## 4. Garis Merah Kebijakan YouTube & Keamanan (NON-NEGOTIABLE)
1. **Defensive Forensics Only:** Bedah arsitektur serangan, studi kasus *post-mortem* publik, dan mekanisme pertahanan/mitigasi.
2. **Dilarang Keras:** Tutorial langkah demi langkah cara meretas target nyata, distribusi *exploit payload* aktif, atau panduan membuat *deepfake* penipuan.
3. **Wajib Sumber Primer:** Setiap klaim teknis dan kronologi insiden harus merujuk pada CVE, laporan resmi, atau dokumen riset yang terverifikasi.

---

## 5. Checklist Kualitas Sebelum Produksi & Publish (`<ep_id>`)
- [ ] Topik dan klaim teknis dalam `episode.json` merujuk minimal 2–3 sumber primer terverifikasi (CVE, laporan resmi, atau dokumen riset) serta mematuhi garis merah *Defensive Forensics Only*.
- [ ] Adegan pembuka (`S01`, tipe `hook`) langsung memicu rasa ingin tahu di detik-detik awal tanpa klaim hype kosong.
- [ ] `studio/episodes/<ep_id>/episode.json` valid terhadap skema v3 (`schemas/episode_state.schema.json`), karakter & latar terkunci konsisten, dan telah diekspor lewat `uv run studio export <ep_id>` menjadi `prompts.md` & `prompts.html`.
- [ ] Seluruh prompt pada `prompts.md` & `prompts.html` bersih dari merek berhak cipta maupun pemicu kebijakan (`sanitize_prompt`) serta bebas dari kebocoran informasi sensitif.
- [ ] Eksekusi manual berurutan selesai: **S00 (Reference Sheet #00)** digenerate terlebih dahulu, lalu **S01..SNN** digenerate dengan melampirkan acuan #00 dan ditandai `done` (`uv run studio mark <ep_id> <S00|S01..> done` atau checklist `prompts.html`).
- [ ] Lulus **3-Second Mute-Test** di `S01`, caption/fokus aman di zona `9:16`, dan untuk Shorts `15–35s` memakai **Loop-First Ending** (tanpa CTA penutup yang memicu swipe-away).

---

## 6. Audit Retensi Pasca-Publish & Disiplin *Ship-First SOP*
- **4 Metrik Audit per Episode (YouTube Analytics):**
  1. **Engaged Views** (*Advanced Mode* — metrik resmi YPP & payout sejak Mar 2025, bukan sekadar *public views* 0 detik).
  2. **Stayed to Watch (*Viewed vs. Swiped Away*):** target ≥70% (Shorts <30s: **≥75–80%**).
  3. **Average Percentage Viewed (APV):** target **>100% (110–130%)** pada Shorts 15–30s (*loop-first*, tanpa end-CTA), ≥75% pada Shorts 45–60s.
  4. **3-Second Drop-Off:** bila jatuh tajam, evaluasi `S01` (*mute-test*) dan pastikan `0.0–1.0s` bebas SFX keras.
- **Keaslian Audio & Proteksi Monetisasi YPP 2025–2026:** 100% visual orisinal + **suara manusia sendiri** (atau VO komersial berbayar) + **Flow Music (Lyria)** agar porsi Creator Pool tetap **100%**; dilarang *scraping* klip pihak ketiga (*SaveTT*), kloning template massal, atau membakar lagu pop *sped-up* bajakan.
- **Disiplin *Ship-First SOP*:** Rilis dan sempurnakan **3–5 episode v3.0 nyata di Channel #1** hingga retensi stabil sebelum menambah otomatisasi baru, merekrut editor, atau membuka Channel #2.
- **Audit 48 Jam:** Buka kurva retensi 48 jam setelah tayang dan catat **detik persis tebing drop-off** ke kolom `notes` `studio/CONTENT-BANK.csv`.
- **Aturan Anti-Hapus:** **Dilarang menghapus dan mengunggah ulang Shorts yang stagnan** (~1–2K views) — memicu filter duplikat dan menghilangkan efek tarik katalog saat Short berikutnya meledak.
- **Disiplin *Power-Law* & *Pin Hit → Part 2*:** Bandingkan performa terhadap median channel sendiri (1 hit biasanya menyumbang >45% total views); begitu 1 episode menembus baseline, **sematkan (*Pin*)** dan segera produksi **Part 2**.
