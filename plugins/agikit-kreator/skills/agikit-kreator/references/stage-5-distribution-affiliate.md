# Stage 5 — Verifikasi Video, Humanize & Multi-Platform Distribution Pack

Gunakan playbook ini **hanya setelah Gate 3 menyetujui `renders/final.mp4`** atau saat kreator meminta paket distribusi & affiliate.

---

## 1. Pre-Publish Video Verification Gate (Wajib)
Jalankan 4 cek ini sebelum file keluar ke platform mana pun:
1. **Cek Teknis (`ffprobe`):** Verifikasi resolusi (`1080x1920` untuk `9:16` atau `1920x1080` untuk `16:9`), pixel format `yuv420p`, `30/60fps`, audio stream aktif tanpa bisu/clipping, dan durasi sesuai target.
   ```bash
   ffprobe -v error -show_entries format=duration -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate -of json "studio/episodes/<ep_id>/renders/final.mp4"
   ```
2. **Aturan 1 Master Bersih (0 Watermark):** Selalu gunakan `studio/episodes/<ep_id>/renders/final.mp4` yang 100% bebas watermark platform lain (TikTok, Shopee, IG, CapCut) agar jangkauan tidak ditekan saat lintas-posting.
3. **Visual, Safe-Zone Keranjang & Kepatuhan Affiliate (`QA-11..QA-12`):**
   - Cek `12-frame` contact sheet: bebas teks rusak, objek meleleh, atau *black frame*.
   - Pastikan caption & titik fokus berada di dalam zona aman UI — bebas dari ~20% area bawah dan sisi kanan tempat tombol like serta **keranjang kuning TikTok** / **keranjang oren Shopee**.
   - **Bebas *Overclaim*:** Hindari klaim medis, jaminan finansial, atau hasil instan berlebihan yang memicu penolakan moderasi affiliate.
4. **Verifikasi Manusia 15 Detik:** Kreator menonton `final.mp4` 1× di layar kecil — **3 detik pertama dalam keadaan *mute***, lalu putar ulang dengan suara — sebelum upload.

---

## 2. Humanize Pass (Anti-AI-Slop & Anti-Spam)
- Gunakan kaidah skill **`humanizer-id`** / **`humanizer-en`** yang sudah terpasang untuk menyunting naskah VO & caption: hapus klise AI (*"Di era digital saat ini..."*, *"Bukan hanya X, melainkan Y..."*) dan nada *hard-sell* robotik.
- Utamakan **suara asli kreator** untuk ketahanan monetisasi YPP 2025–2026 serta kepercayaan audiens affiliate.
- **Anti-Duplicate Copy:** Dilarang menyalin-tempel caption identik ke seluruh platform; bedakan sudut pandang, panjang kalimat, dan ajakan per platform.

---

## 3. Generate Distribution & Affiliate Pack (`publish_pack.md`)
Simpan paket distribusi tepat di sebelah `prompts.md` & `prompts.html` (tidak ikut ter-gitignore di `renders/`):
`studio/episodes/<ep_id>/publish_pack.md`

Ambil nama produk/SKU & link dari `studio/CONTENT-BANK.csv`, lalu isi **6 blok ter-humanize** yang siap pakai:
1. **YouTube Shorts:** Judul *curiosity* singkat, deskripsi ringkas, dan *pinned comment* (patuhi kebijakan link eksternal Shorts).
2. **TikTok:** Caption pendek *punchy* + *call-out* natural ke **keranjang kuning** (*tag produk dipilih manual oleh kreator*).
3. **Shopee Video:** Angle *masalah → bukti visual → solusi* + nama/SKU produk dari `CONTENT-BANK.csv` (*tag **keranjang oren** dipilih manual oleh kreator*).
4. **Instagram Reels:** Caption cerita/edukasi ringkas yang layak disimpan (*save-worthy*).
5. **Threads:** Cerita atau opini pendek **tanpa link di post utama**; letakkan link affiliate di **balasan pertama (*reply*)** agar jangkauan tidak jatuh.
6. **X (Twitter):** Mini-thread 2–3 post (`Post 1`: video + hook kuat tanpa link; `Post 2`: poin inti/breakdown; `Post 3`: link affiliate/CTA).

---

## 4. Batas Aman Upload & Anti-Banned (*Draft-Only / Human Final Click*)
- **Dilarang keras** memakai otomasi browser *full-auto publish* atau mengklik tag produk keranjang kuning/oren secara massal di **Shopee Video** & **TikTok Affiliate** (risiko tinggi *shadowban* 0 views dan pembekuan komisi), dan **dilarang** melewati CAPTCHA/OTP.
- Jika kreator meminta bantuan browser pada platform web ramah-draft (**YouTube Studio**, **TikTok Studio Web**, **Meta Business Suite**, **X**, **Threads**), batas maksimal agent adalah **mengisi form hingga status `Draft` / `Preview`** lalu langsung berhenti bila muncul login/CAPTCHA — **kreator sendiri** yang menempel keranjang affiliate lalu menekan **`Publish` / `Schedule`**.

---

## 5. Update Master Bank (`studio/CONTENT-BANK.csv`)
1. Catat atau perbarui baris episode di `studio/CONTENT-BANK.csv` (`ep_id`, `created_date`, `title`, `format`, `path_mode`, `hook_3s`, `affiliate_product`, `affiliate_link`, `status`: `idea|draft|rendered|published`, dan URL per platform).
2. Setelah tayang, isi 4 metrik retensi (`engaged_views`, `stayed_watch_pct`, `apv_pct`, `notes`) sesuai disiplin **Ship-First SOP (3–5 episode)** di `studio/BRAND-BIBLE.md`.
