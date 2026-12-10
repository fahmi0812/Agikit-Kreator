# Story & Visual Craft — Otak Cerita Anti-Slop, 5-Block Formula & NB3 Rules

Referensi ini dipakai bersama di **Stage 2** sebelum membakar kredit gambar atau video apa pun. *(Path `studio/...` berlaku di Mode Full Studio; pada Mode Standalone ganti `studio/` menjadi `./`.)*

---

## 1. Anti-Slop Story Workflow (5 Langkah Ringkas)
Jangan langsung menyuruh AI mengarang skrip penuh yang generik. Sesuaikan otomatis dengan `creator_goal` di `creator-profile.json` (bila `affiliate_product` aktifkan Filter 3 Pertanyaan Produk & 5 Format Non-Ad; bila `digital_product` ikuti rasio 3-Tier Funnel **TOF 60% / MOF 30% / BOF 10%**; bila `faceless_0_credit` utamakan Jalur B 0-kredit), warisi `<ROOT>/VIDEO-DESIGN.local.md` bila tersedia, dan pakai Resep Beat + **Combinatorial Remix Matrix** + `<ROOT>/trend-bank.local.md` di [./starter-packs.md](./starter-packs.md) dengan aturan **Anti-Repeat** terhadap 5–10 episode terakhir di `CONTENT-BANK.csv`. Tentukan peran funnel episode (`TOF_attraction` | `MOF_community` | `BOF_authority`) sebelum menulis skrip, lalu gunakan urutan ini:
0. **Outlier-vs-Flop Contrast (~5 menit, opsional):** Bandingkan 1 video *outlier* vs 1 video *flop* di niche target untuk membedah pola rasa penasaran & sudut pandang; boleh memakai NotebookLM gratis (`$0`, maks 50 sumber transkrip) khusus analisis hook & reset perhatian verbal (dilarang keras kloning transkrip/template massal), padukan dengan `12-Frame Breakdown` untuk ritme visual, dan tetap wajib 2–3 sumber primer terverifikasi sesuai `BRAND-BIBLE.md`.
1. **Socratic Sparring:** Ajukan 2–3 pertanyaan tajam ke user tentang konflik utama, target audiens, dan *payoff* akhir sebelum membuat struktur adegan.
   - **Filter 3 Pertanyaan (khusus episode produk/affiliate):** (1) bisa didemo bekerja dalam `≤10` detik? (2) target *Searchers* (`YouTube`/`Pinterest`/`Etsy`) atau *Stumblers* (`Reels`/`Shorts`/`Threads`)? (3) bisa diperluas menjadi seri `v2–v30`?
   - **Filter 3 Syarat Cerita & Atribusi Fakta (khusus episode kisah/edukasi/sejarah):** (1) benar & terverifikasi sumber primer dulu, (2) jarang diketahui (*little-known*), (3) memiliki 1 momen yang terasa mustahil (*impossible-sounding moment*). Jika detail menarik masih diperdebatkan sumber, beri atribusi jujur (*"catatan menyebut..."* / *"they say..."*) alih-alih menyatakannya sebagai fakta mutlak.
2. **Hook Room (3–5 Opsi):** Buat 3–5 variasi hook 2 detik pertama (*curiosity gap*, *contrarian claim*, *visual shock*, *abstract personification* ala `Talent vs Money vs Hard Work vs Luck`).
   - **Larang *Lead-In* Produk/Logo (`0–2s`) & *Authority Shortcut*:** jangan buka dengan foto/logo produk karena penonton langsung melabeli sebagai iklan lalu *swipe*; gunakan frame 1 untuk orientasi instan (*siapa / di mana / anomali apa*) tanpa basa-basi.
   - **3-Second Mute-Test (`QA-11`):** `S01` (0–3s) wajib memicu ketegangan atau rasa ingin tahu secara visual meski ditonton tanpa suara (hindari slide teks statis).
   - **Loop-First Ending (khusus Shorts `9:16` 15–35s):** Hilangkan CTA penutup (*like & subscribe*) dan sambungkan kalimat terakhir **1 siklus narasi utuh** kembali mulus ke `S01` untuk mendorong APV >100% — **dilarang menggandakan klip berulang (*duplicate loop padding*) di dalam `.mp4`** (melanggar *Artificial Looping Video* Meta CMP & unoriginalitas TikTok).
   - **Profil Pacing Story-Short (`60–105s`) & Long-Form (`16:9`):** Untuk kisah naratif `60–105s`, jatuhkan VO instan di **`0.1s`**, hadirkan beat visual/gerak kamera baru tiap **`1.5–2.5s`** (utamakan gerak kamera halus daripada *hard cut* konstan), sisipkan **pertanyaan *re-hook* rasa penasaran di `~15s`**, tunda pengungkapan **nama tokoh/subjek utama hingga ~1/3 durasi**, dan tutup dengan **1 baris moral + *hard-stop*** (tanpa outro). Untuk **Long-Form `16:9`**, buka ulang **curiosity loop baru tiap ~2 menit** agar retensi terjaga. **Peringatan Zona Aman Caption (`QA-11`):** pada `9:16`, kunci caption 2–4 kata di zona *lower-center* **`62–72%` tinggi layar** (di atas area aman 20% bawah UI) — **jangan pernah menaruh caption di `~80%`** karena bertabrakan dengan judul/keranjang Shorts.
   - **Hook Policy Guardrail (`QA-14`):** Klaim *Before/After* wajib rekaman nyata (0 AI *time-compressed* before/after), dilarang dokter/ahli AI palsu atau kisah simpati fabrikasi, dan setiap hook wajib dibayar lunas di dalam video (0 umpan kosong *"tonton sampai habis"* / *engagement bait*). Pacing `>61s` khusus untuk akun TikTok CRP di 8 negara eligible (Indonesia tidak termasuk CRP); untuk Shorts YT `>60s–3m`, wajib **0 musik klaim pihak ketiga**.
3. **Draft Terstruktur ke `episode.json`:** Isi `narration`, `visual_prompt`, dan `camera_notes` sesuai pacing (`125` WPM ringkas, `150` WPM sedang, `175` WPM padat).
   - **Konektor Kausal `TAPI / MAKA` (*BUT / THEREFORE*) & Batas Beat:** sambungkan tiap scene lewat konflik/akibat (dilarang kronologis datar *"lalu... kemudian..."*), jangan memutus rantai `setup → trigger → reaction` di tengah, dan pastikan `durasi ≥ VO + 1–2s` agar reaksi visual tidak tercekik.
   - **Kata Konkret (*Uji Tutup Mata*) & *Means-End Framing*:** setiap kalimat narasi harus bisa langsung terbayang secara visual saat mata ditutup, dan arahkan sudut pandang pada dampak nyata di hidup penonton (waktu, risiko, stres, disiplin), bukan daftar fitur kering.
4. **First-Time Reader Audit (sebelum Gate 1):** Potong kalimat filler, pastikan visual dan narasi tidak mengulang hal yang sama secara kaku, lalu loloskan 3 uji cepat:
   - **Uji *Chekhov's Gun*:** tiap detail/properti yang disorot wajib punya *payoff*; potong scene yang tidak memberi info atau tensi baru.
   - **Uji *Retellability* 1 Kalimat:** inti cerita harus mudah diceritakan ulang penonton ke temannya dalam 1 kalimat tajam.
   - **Uji *Replaceability* & Disclosure Komersial (`QA-14`):** Jika video bisa diunggah di channel orang lain tanpa ada yang sadar, sudut pandangnya masih terlalu generik — revisi agar aman dari **YPP *Inauthentic Content*, Meta Originality (FB 2025–2026 / IG Apr 2026), & TikTok Unoriginality**. Untuk naskah affiliate/sponsor, sisipkan 1 *beat* disclosure natural di verbal/layar (mis. `0–3s` di Reels/Shorts) agar selaras dengan *Paid Promotion / Paid Partnership*.

---

## 2. Formula 5-Block Prompt + Foley Isolation Suffix
Tulis prompt ke dalam `visual_prompt` & `camera_notes` menggunakan susunan 5 blok padat ini (semua dalam bahasa Inggris untuk prompt generator):

1. **[Camera & Composition Lock]:** Ukuran shot, sudut lensa, gerakan kamera, dan zona aman teks bila ada (`clean top 25% negative space for typography`).
2. **[Subject & Wardrobe/Material]:** Karakter/objek sesuai `S00`, detail bahan/ekspresi nyata, tanpa menyebutkan nama merek berhak cipta (`sanitize_prompt()` akan membersihkan di `studio export`).
3. **[1 Clear Continuous Action]:** Tulis **1 aksi tunggal kontinu** per klip (terutama klip 2–8s agar tidak morphing).
4. **[Environment, Backdrop & Lighting]:** Latar kontras matte, arah cahaya utama, hindari putih-di-atas-putih (aturan `QA-03`).
5. **[Style & Hard Exclusions]:** Mood preset + larangan keras (`no text overlays, no watermarks, no distorted logos, no bare hands` bila shot makanan).

**Foley Isolation Suffix (wajib bila klip butuh suara asli Google Flow/Veo):**
> `Pure close-up ASMR foley ONLY: [describe exact physical sound]. Strictly NO background music, NO piano, NO voices.`

**Prompt Hygiene (`QA-12`):**
- **Larang Dialog Kutip di `visual_prompt`:** Semua ucapan/dialog tetap hanya di `narration`; selalu sertakan `no text on screen` di Block 5 agar model video tidak me-render teks acak.
- **Prop-Fate Lock:** Untuk setiap properti yang dipegang, dilempar, atau melayang, nyatakan secara eksplisit posisi akhirnya (*di mana benda itu mendarat/kembali*) agar tidak menghilang di tengah klip.

---

## 3. Kamus Ringkas Gerak Kamera & Anti-Pola
Patuhi 4 aturan sinematografi ini pada setiap klip:
1. Maksimal **1 gerak kamera utama per beat 5–8 detik**.
2. Dilarang pan >90° dan dilarang orbit 360° pada wajah atau keramaian.
3. Sambung posisi akhir kamera `SXX` ke posisi awal `S(XX+1)` agar antar-cut mengalir.
4. Tulis aksi fisik yang terlihat kamera, bukan kata sifat kabur.

| Gerak Kamera | Cocok Untuk | Frasa Prompt Ringkas | Jangan Dipakai (*When NOT to use*) |
|---|---|---|---|
| **Push-in** | Membangun ketegangan, fokus detail | `slow steady dolly push-in toward [subject]` | Saat butuh ruang konteks luas |
| **Pull-out** | *Reveal* skala, resolusi akhir | `smooth pull-out revealing [wide context]` | Di detik 0–2 pembuka (*hook*) |
| **Pan** | Menyambung dua objek horisontal | `gentle horizontal pan left-to-right to [target]` | Pan >90° atau di latar penuh teks |
| **Tilt** | Menunjukkan tinggi objek/gedung | `controlled tilt up from [base] to [top]` | Bersama gerak subjek cepat menyamping |
| **Dolly / Truck** | Menyelusuri baris diagram/rak | `lateral tracking dolly gliding past [row]` | Ruang sempit tanpa kedalaman latar |
| **Follow / Tracking** | Karakter berjalan/aksi kontinu | `smooth side tracking shot matching pace of [subject]` | Aksi statis di meja kerja |
| **Crane / Pedestal** | Naik/turun level visual | `rising crane pedestal revealing [layout]` | Shot wajah *close-up* ketat |
| **Slow Arc / Orbit (<90°)** | Dimensi 3D objek/produk | `subtle 30-degree arc orbit around [object]` | Orbit 360° pada wajah/keramaian |
| **Static Locked-Off** | Diagram, teks presisi, komparasi | `locked-off tripod frame, zero camera movement` | Transisi aksi klimaks berenergi tinggi |
| **Subtle Handheld** | Realisme dokumenter/forensik | `micro handheld breathing stability, eye-level` | Shot produk mewah atau UI mikro |
| **POV / FPV** | Imersi langsung / aksi cepat | `first-person POV gliding forward into [space]` | Penjelasan data/tabel terstruktur |
| **Whip-Pan** | Transisi cepat antar waktu/lokasi | `fast whip-pan blur right into [next scene]` | Lebih dari 1× dalam 1 klip pendek |
| **Rack Focus** | Pindah perhatian depan ↔ belakang | `shallow depth rack focus from [fg] to [bg]` | Latar *flat* atau animasi 2D |
| **Aerial Dive / Speed-Ramp** | Pembuka skala besar ke subjek | `aerial dive ramping speed onto [subject]` | Ruang tertutup kecil |
| **Match-Cut / Loop-Back Pull** | Menutup Shorts kembali ke `S01` | `pull back through frame occlusion matching S01 start` | Video ber-CTA statis di akhir |

**Static Framing, Angle, Gaze, Lighting & Pose Quick-Tokens (untuk `SNN_anchor.png` / Block 1):**
- **Aturan Anti-Monotoni 3-Beat:** Variasikan framing, sudut, dan cahaya tiap beat berurutan — dilarang mengulang pose berdiri *eye-level* yang sama 3 kali berturut-turut.
- *Distance:* `extreme close-up · close-up · upper body · cowboy shot · full body · wide shot`
- *Angle:* `eye-level · from below (low-angle) · from above (high-angle) · dutch angle · POV`
- *Direction/Gaze:* `front view · side profile · from behind · looking at viewer · looking back · looking up`
- *Lighting:* `rim light · backlighting · window light · chiaroscuro · soft lighting · sunset`
- *Pose/Lens:* `contrapposto · leaning forward · arms up · head rest · foreshortening · fisheye`

---

## 4. Nano Banana 3 & Aturan Fisika Visual (`QA-01..QA-06, QA-12`)
- **Pemisahan `S00` vs `SNN_anchor.png` (`QA-01`):**
  - `S00` adalah *Master Identity Turnaround* (multi-sudut) → dipakai untuk menjaga konsistensi karakter saat membuat gambar, atau *Ingredients* mode, **BUKAN** Start Frame video *Frames-to-Video (I2V)*.
  - Untuk setiap shot `I2V`, buat **`SNN_anchor.png`** full-frame tunggal (`anchors/SNN_anchor.png`) sebelum membuka Google Flow.
- **Kapabilitas Native NB3 di Google Flow:** Mendukung hingga **14 gambar referensi** (maks 10 objek/produk + 4 karakter/gaya), **Editable Layer Decomposition** (memecah karakter/properti/latar untuk perbaikan bedah *The Fixer* tanpa reroll seluruh anchor), dan **Live Editable SVG Export** (`<text>`/`<g>` vektor bersih untuk langsung dipakai di **Jalur B**).
- **Tips NB3 *Pose-Transfer* & Spec `S00_master.png` Series:** Untuk pose aksi yang membandel, unggah `S00` + sketsa/foto pose acuan ke NB3 dan tutup prompt dengan kalimat pengunci `QA-06`. Khusus **Series**, kemas `S00_master.png` berisi **3-view turnaround + 4–6 ekspresi kunci + 2–4 prop ikonik + 4–5 swatch warna HEX dilukis langsung di kanvas** agar pigmen tidak *drift* (hindari >15 panel kecil agar detail wajah tetap tajam; tetap patuh `QA-01` dilarang I2V langsung).
- **Opsi Ringkas `S00` Episode Tunggal (`2×3` Grid):** Untuk episode satuan tanpa beban Series penuh, buat turnaround `2×3` ringan di latar solid `#CFD5DF` (`QA-03`): baris atas **3 *full-body* (*front / left / back*)** + baris bawah **3 *close-up headshot*** — tetap patuh `QA-01` (bukan Start Frame I2V) dan *Absence Lock* (`QA-12`).
- **Explicit Absence Lock (`QA-12`):** Pada kartu karakter `S00` / `BIBLE.md`, kunci juga atribut yang **tidak ada** (`no glasses, no hat, no handheld props`) agar model tidak mengarang aksesori.
- **No-Real-Person-Likeness Lock (`QA-14`):** Dilarang membuat prompt wajah atau suara fotorealistis yang meniru orang nyata tanpa izin tertulis (terdeteksi **YouTube Likeness Detection Okt 2025** & **TikTok Likeness Detection wajah Nov 2026**, serta larangan impersonasi wajah/suara di TikTok Shop). Gunakan tokoh fiktif orisinal atau preset 2D bergaya.
- **Tag Disclosure AI (Gate 1 / `BIBLE.md` — BUKAN `episode.json`):** Catat `AI Disclosure: stylized_exempt | realistic_synthetic` pada ringkasan **Gate 1**, `BIBLE.md`, atau `publish_pack.md` — **jangan pernah menambahkan field baru ke `episode.json`** (`episode_state.schema.json` menerapkan `additionalProperties: false`).
- **Trik Latar `#CFD5DF` (`QA-03`):** Saat butuh cutout/stiker/layer transparan (atau latar gelap), hindari `#FFFFFF` agar sclera mata, gigi, dan highlight tidak terpotong; pakai solid cool-slate `#CFD5DF`.
- **Kalimat Pengunci Edit (`QA-06`):** Setiap edit gambar diakhiri: `Keep [subject/face/wardrobe/lighting] unchanged. Change nothing else.`
- **4 Kategori Fisika Materi (`QA-04`):**
  - *Cairan encer (susu, teh, kopi):* gelombang kontinu bertumpu gravitasi.
  - *Saus kental (karamel, puree, krim keju cair):* mengalir lambat, pita halus menempel permukaan.
  - *Padat tebal (greek yogurt padat, blok keju, es krim keras):* blok matte solid disendok rapi, **jangan** jadi cipratan susu encer.
  - *Krim kocok / mousse:* puncak lembut mengembang seperti awan.
  - *Biji kopi / kacang utuh:* bergulir dalam kondisi **100% kering**, jangan mengapung di kolom gelembung air.

---

## 5. Continuity Bible Ringan (`studio/projects/<slug>/BIBLE.md`)
Khusus **Series / Episodik** atau **Movie (Multi-Act/Chapter)**, buat `studio/projects/<slug>/BIBLE.md` dengan template ringkas ini sebelum membuat episode pertama:

```markdown
# Project Bible — <Judul Series/Movie>
- **Format:** Series | Movie (Multi-Act)
- **Style Preset & Aspect:** `<preset_id>` · `<16:9|9:16>`
- **Master Identity Ref:** `studio/projects/<slug>/S00_master.png` *(3-view + 4–6 ekspresi + 2–4 prop + 4–5 swatch HEX di kanvas)*

## Karakter Tetap
- **<Nama> (`<id>`):** Deskripsi fisik (termasuk rambut/siluet), pakaian, palet warna HEX konsisten sesuai swatch di `S00_master.png`.
- **Absence Lock:** no glasses, no hat, no extra handheld props
- **Likeness Lock (`QA-14`):** 100% fiktif (0 kemiripan wajah/suara orang nyata tanpa izin tertulis).

## Aturan Dunia & Visual
- Lokasi utama, waktu/cuaca, larangan visual khusus.
- **AI Disclosure:** `stylized_exempt` | `realistic_synthetic` *(simpan di sini / Gate 1 / `publish_pack.md`, jangan tambah key ke `episode.json`)*

## Log Episode & Carryover State
- `ep01_...` (Act 1 Ch 1): Ringkasan akhir adegan + posisi/prop terakhir + optional `last_frame` bridge image.
```

Setiap kali memulai chapter berikutnya (`studio new --id <ep_next> ...`), baca `BIBLE.md` terlebih dahulu agar karakter dan *carryover state* diwariskan ke `episode.json` baru.
