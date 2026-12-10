# Stage 5 — Verifikasi Video, Humanize & Multi-Platform Distribution Pack

Gunakan playbook ini **hanya setelah Gate 3 menyetujui `renders/final.mp4`** atau saat kreator meminta paket distribusi & affiliate. *(Path `studio/...` berlaku di Mode Full Studio; pada Mode Standalone ganti `studio/` menjadi `./`.)*

---

## 1. Pre-Publish Video Verification Gate (Wajib)
Jalankan 4 cek ini sebelum file keluar ke platform mana pun:
1. **Cek Teknis (`ffprobe`) & Optimasi Bitrate:** Verifikasi resolusi (`1080x1920` untuk `9:16` atau `1920x1080` untuk `16:9`), pixel format `yuv420p`, `30/60fps`, audio stream aktif tanpa bisu/clipping, dan durasi sesuai target. Untuk upload X/IG/TikTok, downscale **Lanczos `1080p` 60fps** dari master tinggi mencegah kompresi ulang agresif; untuk YouTube Long-Form `16:9`, unggah master `4K` bila tersedia demi bitrate VP9/AV1 lebih tinggi.
   ```bash
   ffprobe -v error -show_entries format=duration -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate -of json "studio/episodes/<ep_id>/renders/final.mp4"
   ```
2. **Aturan 1 Master Bersih (0 Watermark):** Selalu gunakan `studio/episodes/<ep_id>/renders/final.mp4` yang 100% bebas watermark platform lain (TikTok, Shopee, IG, CapCut) agar jangkauan tidak ditekan saat lintas-posting.
3. **Visual, Safe-Zone Keranjang & Kepatuhan Affiliate (`QA-11..QA-12`):**
   - Cek `12-frame` contact sheet: pastikan **Frame `0.0s`** langsung menampilkan visual penuh (tanpa *fade-in* gelap agar jadi cover instan), serta bebas teks rusak, objek meleleh, atau *black frame*.
   - Pastikan caption & titik fokus berada di dalam zona aman UI — bebas dari ~20% area bawah dan sisi kanan tempat tombol like serta **keranjang kuning TikTok** / **keranjang oren Shopee**.
   - **Bebas *Overclaim* & Kepatuhan FTC/TikTok Shop AIGC:** *Never Fake the Product* (tampilan halaman/layar produk di video wajib tangkapan/rekaman asli produk nyata), *Mascot ≠ Fake Buyer* (karakter AI boleh memandu, dilarang berpura-pura jadi pembeli atau memberi testimoni palsu), dilarang harga coret palsu, hindari klaim medis/finansial instan, dan centang label konten AI secara jujur bila diminta platform.
4. **Verifikasi Manusia 15 Detik:** Kreator menonton `final.mp4` 1× di layar kecil — **3 detik pertama dalam keadaan *mute***, lalu putar ulang dengan suara — sebelum upload.

---

## 2. Humanize Pass (Anti-AI-Slop & Anti-Spam)
- Gunakan kaidah skill **`humanizer-id`** / **`humanizer-en`** yang sudah terpasang untuk menyunting naskah VO & caption: hapus klise AI (*"Di era digital saat ini..."*, *"Bukan hanya X, melainkan Y..."*) dan nada *hard-sell* robotik.
- Utamakan **suara asli kreator** untuk ketahanan monetisasi YPP 2025–2026 serta kepercayaan audiens affiliate.
- **Anti-Duplicate Copy:** Dilarang menyalin-tempel caption identik ke seluruh platform; bedakan sudut pandang, panjang kalimat, dan ajakan per platform.

---

## 3. Generate Distribution & Affiliate Pack (`publish_pack.md`)
Simpan paket distribusi tepat di sebelah `prompts.md` & `prompts.html` (tersimpan di root folder episode, terpisah dari folder media berat `renders/`):
`studio/episodes/<ep_id>/publish_pack.md`

Ambil nama produk/SKU & link dari `studio/CONTENT-BANK.csv`, lalu isi **6 blok ter-humanize** yang siap pakai:
1. **YouTube Shorts (Checklist Studio Desktop):**
   - **Judul & Intent Deskripsi:** Hook di kata awal, `≤50` karakter, maks 1 kata `ALL-CAPS`, **0 hashtag di judul**. *Story/Feed Shorts* → deskripsi minimal & 0 spam hashtag; *Tutorial/Forensics/Search Shorts* → deskripsi & kata kunci natural.
   - **Custom Thumbnail (`9:16`, 0 kredit) & `Related Video`:** Gunakan/edit `anchors/S01_anchor.png` bertemplate konsisten dengan fokus di **zona tengah `4:5`** (aman crop Home/Subs); tautkan **`Related Video`** ke Long-Form induk memakai angle **Curiosity-Teaser** (bukan rangkuman datar).
   - **AI Disclosure & CTA Hygiene:** Centang *Altered or synthetic content* secara jujur (hanya untuk visual/suara realistis tokoh/kejadian nyata; tidak menekan jangkauan). Dilarang menyelipkan CTA *"subscribe"* di tengah video — gunakan **0-CTA Loop-First** (`15–35s`) atau opsional **1-word comment trigger** di akhir khusus non-loop (`35–60s`).
2. **TikTok:** Caption pendek *punchy* + *call-out* natural ke **keranjang kuning** (*tag produk dipilih manual*). Gunakan *Means-End / Non-Ad Opener* (hindari hard-sell produk di `0–2s`) dan pilih 1 dari **5 Format Non-Ad** (`Visual Shock`, `Real Demo ≤8s`, `Mistake + Fix`, `Real Before/After`, `Forbidden`).
3. **Shopee Video:** Angle *masalah → bukti visual nyata → solusi* + nama/SKU produk dari `CONTENT-BANK.csv` (*tag **keranjang oren** dipilih manual*, bedakan *Searcher* vs *Stumbler* pada kata pembuka).
4. **Instagram Reels:** Terapkan 1 dari **4 Formula Caption** (*The Choice*: pilih mana?, *The "When"*: ketika..., *The Fact*: fakta singkat, *The Send*: kirim ke teman yang...) yang dirancang sebelum/bersamaan produksi video.
5. **Threads:** Cerita atau opini pendek **tanpa link di post utama**; letakkan link affiliate di **balasan pertama (*reply*)** agar jangkauan tidak jatuh.
6. **X (Twitter):** Mini-thread 2–3 post (`Post 1`: video + hook kuat tanpa link; `Post 2`: poin inti/breakdown; `Post 3`: link affiliate/CTA).

---

## 4. Batas Aman Upload & Anti-Banned (*Draft-Only / Human Final Click*)
- **Dilarang keras** memakai otomasi browser *full-auto publish* atau mengklik tag produk keranjang kuning/oren secara massal di **Shopee Video** & **TikTok Affiliate** (risiko tinggi *shadowban* 0 views dan pembekuan komisi), dan **dilarang** melewati CAPTCHA/OTP.
- Jika kreator meminta bantuan browser pada platform web ramah-draft (**YouTube Studio**, **TikTok Studio Web**, **Meta Business Suite**, **X**, **Threads**), batas maksimal agent adalah **mengisi form hingga status `Draft` / `Preview`** lalu langsung berhenti bila muncul login/CAPTCHA — **kreator sendiri** yang menempel keranjang affiliate lalu menekan **`Publish` / `Schedule`** (dianjurkan **`Schedule`** di jam tetap agar transcoding **1080p HD** selesai sebelum tayang).

---

## 5. Update Master Bank (`studio/CONTENT-BANK.csv`)
1. Catat atau perbarui baris episode di `studio/CONTENT-BANK.csv` (`ep_id`, `created_date`, `title`, `format`, `path_mode`, `hook_3s`, `affiliate_product`, `affiliate_link`, `status`: `idea|draft|rendered|published`, dan URL per platform).
2. Setelah tayang (audit 48 jam), isi 4 metrik retensi (`engaged_views`, `stayed_watch_pct`, `apv_pct`, `notes`) sesuai disiplin **Ship-First SOP (3–5 episode)** di `studio/BRAND-BIBLE.md` — catat **peran funnel (`TOF`/`MOF`/`BOF`), Saves/Shares/Comments, detik persis drop-off kurva retensi, pertanyaan berulang di komentar**, dan hasil **uji A/B 2 slot jam UTC (1 minggu)** di kolom `notes`.

---

## 6. Audience Comment-to-Product Loop (Produk Digital *Platform-Agnostic*, Opsional Fase 2)
Gunakan alur ini **hanya setelah ≥3–5 episode tayang** dan mulai ada sinyal interaksi nyata — **dilarang** mengarang ebook AI generik sebelum memvalidasi kebutuhan audiens:
1. **Kumpulkan Sinyal Permintaan Tanpa Scraper:** Kreator menyalin-tempel **10–20 komentar/DM teratas** (dilarang memasang scraper otomatis pihak ketiga/Apify) dari episode dengan **Saves & Comments** tertinggi di `CONTENT-BANK.csv`, lalu catat pola masalah berulang di `<ROOT>/trend-bank.local.md` (*Audience Demand*).
2. **Validasi 1 Produk Bernilai Nyata:** Jika 1 masalah muncul berulang di ≥3 video/komentar, rancang 1 produk digital downloadable yang konkret & langsung terpakai (*planner, template spreadsheet, checklist SOP, toolkit, atau panduan terstruktur* — bukan teks generik bertele-tele).
3. **Susun Aset & Jual Bebas Vendor (*No Lock-In*):** Susun dokumen/template nyata secara lokal (dapat memanfaatkan skill **`genoffice`** untuk PDF/DOCX/XLSX/PPTX) + tulis halaman penawaran & bio link ter-*humanize*, lalu unggah manual ke toko digital pilihan kreator (**Lynk.id, Mayar, Gumroad, Polar.sh, Utas, Stan Store, atau Pocketsflow** — tetap **Draft-Only / Human Final Click**).
