# Stage 5 — Verifikasi Video, Humanize & Multi-Platform Distribution Pack

Gunakan playbook ini **hanya setelah Gate 3 menyetujui `renders/final.mp4`** atau saat kreator meminta paket distribusi & affiliate. *(Path `studio/...` berlaku di Mode Full Studio; pada Mode Standalone ganti `studio/` menjadi `./`.)*

---

## 1. Pre-Publish Video Verification Gate (Wajib)
Jalankan 4 cek ini sebelum file keluar ke platform mana pun:
1. **Cek Teknis (`ffprobe`), Clean Audio (`-14 LUFS`) & Optimasi Bitrate:** Verifikasi resolusi (`1080x1920` untuk `9:16` atau `1920x1080` untuk `16:9`), pixel format `yuv420p`, `30/60fps`, audio stream aktif tanpa bisu/clipping dengan target loudness **`-14 LUFS` / `-1 dBTP`** (konsisten lintas YouTube/TikTok/Meta), dan durasi sesuai target. Khusus **`9:16` berdurasi `60–180s` (YT Shorts 1–3m / TikTok CRP)**, wajib **0 musik klaim pihak ketiga** (pakai Flow Music/Lyria atau audio bebas klaim agar 100% porsi Creator Pool utuh & bebas pembatasan claimant). Untuk upload X/IG/TikTok, downscale **Lanczos `1080p` 60fps** dari master tinggi mencegah kompresi ulang agresif; untuk YouTube Long-Form `16:9`, unggah master `4K` bila tersedia demi bitrate VP9/AV1 lebih tinggi.
   ```bash
   ffprobe -v error -show_entries format=duration -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate -of json "studio/episodes/<ep_id>/renders/final.mp4"
   ```
2. **Aturan 1 Master Bersih (0 Watermark):** Selalu gunakan `studio/episodes/<ep_id>/renders/final.mp4` yang 100% bebas watermark platform lain (TikTok, Shopee, IG, CapCut) agar jangkauan tidak ditekan saat lintas-posting.
3. **Visual, Safe-Zone Keranjang & Gate Kepatuhan Affiliate/AIGC/Komersial (`QA-11..QA-12, QA-14`):**
   - Cek `12-frame` contact sheet: pastikan **Frame `0.0s`** langsung menampilkan visual penuh (tanpa *fade-in* gelap agar jadi cover instan), gerak/progres visual kontinu (bukan slideshow statis atau klip digandakan), serta bebas teks rusak, objek meleleh, atau *black frame*.
   - Pastikan caption & titik fokus berada di dalam zona aman UI — bebas dari ~20% area bawah dan sisi kanan tempat tombol like serta **keranjang kuning TikTok** / **keranjang oren Shopee**.
   - **Akurasi PDP, Anti-Fake AIGC & Bukti BTS:** *Never Fake the Product* (tampilan fisik & klaim produk wajib persis sesuai **PDP** nyata; *Mascot ≠ Fake Buyer*), dilarang dokter/ahli AI palsu, *before/after* AI dipercepat (*time-compressed*), kisah simpati fabrikasi, harga coret palsu, atau klaim medis/finansial instan. Khusus **TikTok Shop LIVE**: 0 suara AI, 0 video loop, dan layar statis/avatar tidak boleh `>50%`. Simpan **1 foto/klip BTS produk fisik mentah** per episode sebagai bukti banding 30 hari (CHR/CPL).
   - **Provenance Pasca-`ffmpeg` & Disclosure Komersial:** Re-encode `ffmpeg` menghapus header C2PA/IPTC sementara SynthID/classifier tetap terdeteksi — untuk aset **fotorealistis AI**, wajib aktifkan toggle manual (**YouTube *Altered/Synthetic*** — khusus simulasi realistis/impersonasi, bukan TTS umum/animasi 2D; **TikTok `AIGC`**; **Meta `AI info`** mencakup gambar fotorealistis sejak Des 2026). Untuk konten affiliate/sponsor, nyalakan disclosure komersial native (YT *Paid Promotion*, IG/Threads *Paid Partnership* + `#ad`/`#affiliate` di atas *"more"* & `0–3s` di Reels, TikTok *Commercial Content*).
4. **Verifikasi Manusia 15 Detik:** Kreator menonton `final.mp4` 1× di layar kecil — **3 detik pertama dalam keadaan *mute***, lalu putar ulang dengan suara — sebelum upload.

---

## 2. Humanize Pass (Anti-AI-Slop & Anti-Spam)
- Gunakan kaidah skill **`humanizer-id`** / **`humanizer-en`** yang sudah terpasang untuk menyunting naskah VO & caption: hapus klise AI (*"Di era digital saat ini..."*, *"Bukan hanya X, melainkan Y..."*) dan nada *hard-sell* robotik.
- Utamakan **suara asli kreator** untuk ketahanan monetisasi YPP 2025–2027, TikTok CRP/Shop LIVE, serta kepercayaan audiens affiliate.
- **Anti-Duplicate Copy:** Dilarang menyalin-tempel caption identik ke seluruh platform; bedakan sudut pandang, panjang kalimat, dan ajakan per platform.

---

## 3. Generate Distribution & Affiliate Pack (`publish_pack.md`)
Simpan paket distribusi tepat di sebelah `prompts.md` & `prompts.html` (tersimpan di root folder episode, terpisah dari folder media berat `renders/`):
`studio/episodes/<ep_id>/publish_pack.md`

Ambil nama produk/SKU & link dari `studio/CONTENT-BANK.csv`, lalu isi **6 blok ter-humanize** yang siap pakai:
1. **YouTube Shorts & Long-Form (Checklist Studio Desktop):**
   - **Judul & Intent Deskripsi:** Untuk Shorts umum: hook di kata awal, `≤50` karakter, maks 1 kata `ALL-CAPS`, **0 hashtag di judul**. Khusus **Story-Short (`60–105s`)**: judul **`5–8 kata`**, opsional 1 emoji, **tanpa nama tokoh/subjek** (tahan rasa ingin tahu hingga *delayed reveal*). *Story/Feed Shorts* → deskripsi minimal & 0 spam hashtag; *Tutorial/Forensics/Search Shorts* → deskripsi & kata kunci natural.
   - **Packaging Long-Form `16:9`:** Judul **`<60` karakter**, teks thumbnail **`≤3` kata**, masukkan **kata kunci utama di 2 baris awal deskripsi**, susun **chapter timestamp mengikuti beat cerita**, dan lewati daftar spam 15 tag.
   - **Custom Thumbnail (`9:16`, 0 kredit) & `Related Video`:** Gunakan/edit `anchors/S01_anchor.png` bertemplate konsisten dengan fokus di **zona tengah `4:5`** (aman crop Home/Subs); tautkan **`Related Video`** ke Long-Form induk memakai angle **Curiosity-Teaser** (bukan rangkuman datar).
   - **AI Disclosure (SynthID/C2PA) & CTA Hygiene:** Centang *Altered or synthetic content* (`14328491`) secara jujur untuk simulasi realistis / impersonasi orang nyata (TTS umum & animasi 2D bergaya dikecualikan; abai berulang berisiko suspensi YPP; topik sensitif memicu label di dalam player). Veo/Lyria menyematkan **SynthID** (`youtube.com/verify-ai`), sedangkan `ffmpeg` menghapus C2PA/IPTC — aktifkan toggle manual untuk visual fotorealistis AI. Dilarang menyelipkan CTA *"subscribe"* di tengah video — gunakan **0-CTA Loop-First** (`15–35s`, 1 siklus cerita utuh) atau opsional **1-word comment trigger** bernilai di akhir non-loop (`35–60s`).
   - **YT Shopping Affiliate, Non-Clickable Links & Pengingat YPP 2027:** Tautan deskripsi/komentar Shorts **tidak dapat diklik** (`9054257`) → arahkan konversi lewat **YouTube Shopping Affiliate** (`500+` subs YPP, termasuk **Shopee ID**), **`Related Video`** ke Long-Form, atau **Profile Links**; centang *Paid Promotion* (`154235`) bila ada kompensasi/affiliate berbayar. **YPP 2027:** partner lama wajib setujui syarat baru sebelum **31 Jan 2027**; mulai **1 Feb 2027**, syarat baru Ad YPP naik menjadi **8K jam / 20M Shorts** + lantai bergulir **10M Shorts/90h** untuk Shorts Creator Pool (tier Shopping `500` subs tetap utuh).
2. **TikTok:**
   - **Shop Affiliate (`15–35s`) vs CRP (`>60s`):** Untuk **TikTok Shop Affiliate**, gunakan *Means-End / Non-Ad Opener* (0 hard-sell di `0–2s`), pilih 1 dari **5 Format Non-Ad** (`Visual Shock`, `Real Demo ≤8s`, `Mistake + Fix`, `Real Before/After`, `Forbidden`), dan sisipkan *call-out* natural ke **keranjang kuning** (*tag produk dipilih manual*). Untuk **Creator Rewards Program (CRP)**, wajib `>60s` (`1080p+`), tanpa *Photo Mode* atau loop statis, dan **hanya berlaku di 8 negara (US/UK/FR/DE/JP/KR/BR/MX — Indonesia tidak termasuk; dilarang bypass VPN)**; operasional Studio menegakkan batas **5 pelanggaran unoriginalitas/30h**.
   - **CHR, CPL, Pembekuan Komisi & Bukti Banding:** Pertahankan skor **CHR / *Rating Kinerja Kreator*** (`0–1.000`, awal `200`, jaga Hijau `≥200`; Oranye `151–199`, Merah `≤150` dibatasi, Hitam `0` ban permanen; berlaku sejak Okt 2025 US / Jan 2026 ID). Pelanggaran memicu **CPL** (*cap* harian post berkeranjang yang menyembunyikan keranjang kuning di atas batas) hingga pembekuan komisi **≤90 hari**. Manfaatkan ***Fitur Otorisasi Konten*** (ID) untuk iklan/banding per video dan arsipkan **1 foto/klip BTS produk fisik mentah** (batas banding 30 hari).
   - **Anti-Bait & Off-Platform Shopping (13 Sep 2025):** Hindari *engagement bait* kosong dan **jangan cantumkan CTA checkout/toko eksternal** (`Lynk.id/Mayar/Gumroad/Polar.sh`) di dalam video/LIVE TikTok pasar Shop (**ID & US**) karena memicu de-amplifikasi FYF; aktifkan *Commercial Content* & toggle `AIGC` bila relevan.
3. **Shopee Video:** Angle *masalah → bukti visual nyata → solusi* + nama/SKU produk dari `CONTENT-BANK.csv` (*tag **keranjang oren** dipilih manual*, bedakan *Searcher* vs *Stumbler* pada kata pembuka).
4. **Instagram Reels & Facebook Reels (Meta CMP):**
   - **Instagram Reels:** Terapkan 1 dari **4 Formula Caption** (*The Choice*: pilih mana?, *The "When"*: ketika..., *The Fact*: fakta singkat, *The Send*: kirim ke teman yang...) tanpa *engagement bait* kosong pada `The Choice`/`The Send`, dirancang sebelum/bersamaan produksi video. Patuhi **batas keras maks 5 hashtag** (berlaku 18 Des 2025, total caption + komentar pertama), optimalkan **Watch Time + Sends per Reach** (bukan sekadar views; dukung Reels ≤3m & *Trial Reels*; cek *Account Status* untuk originalitas Reels + foto/karosel sejak 30 Apr 2026). Untuk link/kode affiliate, aktifkan native ***Paid Partnership*** + tulis `#ad`/`#affiliate` di awal caption di atas *"more"* (serta disclosure `0–3s` di Reels, jangan di komentar pertama).
   - **Facebook Reels / Content Monetization Program (CMP):** Program monetisasi terpadu *invite-only* (berlaku 31 Agu 2025+); jaga originalitas (*Content Protection*), dilarang caption panjang tak relevan / *hashtag stuffing* (Apr 2025), serta hindari format terlarang CMP (**static video, slideshow, artificial looping video, text montage, static poll, engagement bait**). Aktifkan label **`AI info`** untuk video/gambar fotorealistis AI (efektif 2 Des 2026; abai berisiko *non-recommendable* lintas profil).
5. **Threads:** Cerita atau opini pendek ter-humanize — **tautan di post utama tidak lagi diturunkan jangkauannya** (dikonfirmasi Mosseri, Jun 2025; mendukung hingga 5 bio link & analitik klik). Menaruh link di balasan pertama (*reply*) kini murni pilihan UX/keterbacaan, bukan syarat jangkauan. Tetap sertakan `#affiliate`/`#ad` & *Paid Partnership* bila promosi (*catatan: Threads belum memiliki pool payout per-view langsung*).
6. **X (Twitter):** Mini-thread 2–3 post (`Post 1`: video + hook kuat tanpa link; `Post 2`: poin inti/breakdown; `Post 3`: link affiliate/CTA).

---

## 4. Batas Aman Upload & Anti-Banned (*Draft-Only / Human Final Click*)
- **Dilarang keras** memakai otomasi browser *full-auto publish* atau mengklik tag produk keranjang kuning/oren secara massal di **Shopee Video** & **TikTok Affiliate** (risiko tinggi *shadowban* 0 views dan pembekuan komisi), dan **dilarang** melewati CAPTCHA/OTP.
- Jika kreator meminta bantuan browser pada platform web ramah-draft (**YouTube Studio**, **TikTok Studio Web**, **Meta Business Suite**, **X**, **Threads**), batas maksimal agent adalah **mengisi form hingga status `Draft` / `Preview`** lalu langsung berhenti bila muncul login/CAPTCHA — **kreator sendiri** yang menempel keranjang affiliate lalu menekan **`Publish` / `Schedule`** (dianjurkan **`Schedule`** di jam tetap agar transcoding **1080p HD** selesai sebelum tayang).

---

## 5. Update Master Bank (`studio/CONTENT-BANK.csv`) & Audit 48 Jam
1. Catat atau perbarui baris episode di `studio/CONTENT-BANK.csv` (`ep_id`, `created_date`, `title`, `format`, `path_mode`, `hook_3s`, `affiliate_product`, `affiliate_link`, `status`: `idea|draft|rendered|published`, dan URL per platform).
2. **Audit 48 Jam — *Retention-Query* (`>30s`) & Loop Perbaikan 3 Episode:** Isi metrik retensi (`engaged_views`, `stayed_watch_pct`, `apv_pct`, `notes`) sesuai disiplin **Ship-First SOP (3–5 episode)** di `studio/BRAND-BIBLE.md` — catat **`CTR` (Long-Form), peran funnel (`TOF`/`MOF`/`BOF`), Saves/Shares/Comments, detik persis drop-off kurva retensi, pertanyaan berulang di komentar**, dan hasil **uji A/B 2 slot jam UTC (1 minggu)** di kolom `notes`. Jawab pertanyaan retensi ***"cerita/beat mana yang paling kuat menahan penonton melewati detik ke-30 (`>30s`)?"*** lalu turunkan menjadi **5 perbaikan konkret untuk 3 episode berikutnya**.
3. **Pemicu Remake `≥2×` Median & Batas Aman Uji Hook (`1 Body × 3–5 Hooks`):**
   - Setiap kali 1 episode menembus **`≥2×` median channel sendiri**, susun **3 konsep *Part 2* / *sibling* dengan *body* segar** (eksekusi & visual baru, bukan potong-ulang rekaman lama).
   - Isolasi variabel **`1 Body × 3–5 Hooks`** dibatasi ketat **hanya untuk *IG Trial Reels*, iklan berbayar / *Spark Ads*, atau seleksi internal pra-publish** — **dilarang keras** mengunggah ulang *body* nyaris duplikat ke feed organik **YouTube Shorts** atau **TikTok** (`QA-14`, YouTube Help `2801973`).

---

## 6. Audience Comment-to-Product Loop (Produk Digital *Platform-Agnostic*, Opsional Fase 2)
Gunakan alur ini **hanya setelah ≥3–5 episode tayang** dan mulai ada sinyal interaksi nyata — **dilarang** mengarang ebook AI generik sebelum memvalidasi kebutuhan audiens:
1. **Kumpulkan Sinyal Permintaan Tanpa Scraper:** Kreator menyalin-tempel **10–20 komentar/DM teratas** (dilarang memasang scraper otomatis pihak ketiga/Apify) dari episode dengan **Saves & Comments** tertinggi di `CONTENT-BANK.csv`, lalu catat pola masalah berulang di `<ROOT>/trend-bank.local.md` (*Audience Demand*).
2. **Validasi 1 Produk Bernilai Nyata:** Jika 1 masalah muncul berulang di ≥3 video/komentar, rancang 1 produk digital downloadable yang konkret & langsung terpakai (*planner, template spreadsheet, checklist SOP, toolkit, atau panduan terstruktur* — bukan teks generik bertele-tele).
3. **Susun Aset & Jual Bebas Vendor (*No Lock-In* & Platform Split):** Susun dokumen/template nyata secara lokal (dapat memanfaatkan skill **`genoffice`** untuk PDF/DOCX/XLSX/PPTX) + tulis halaman penawaran & bio link ter-*humanize*, lalu unggah manual ke toko digital pilihan kreator (**Lynk.id, Mayar, Gumroad, Polar.sh, Utas, Stan Store, atau Pocketsflow** — tetap **Draft-Only / Human Final Click**). **Pemisahan Distribusi CTA:** letakkan CTA toko eksternal di **Threads, X (`Post 3`), YouTube Long-Form / Profile (atau `Related Video`), dan bio IG**; untuk **TikTok (ID/US)** pertahankan video/LIVE tetap edukatif & **non-transaksional** tanpa ajakan checkout ke luar aplikasi (aturan 13 Sep 2025).
