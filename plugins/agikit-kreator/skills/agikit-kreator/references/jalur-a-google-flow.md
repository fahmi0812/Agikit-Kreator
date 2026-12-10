# Jalur A — Google Flow Video (Veo 3.1 & Gemini Omni 1.2 Flash) + Flow Music (Lyria)

Gunakan playbook ini untuk **Short/TVC, Series, dan Movie** setelah **Gate 1** disetujui — seluruh mesin video & musik native berada di ekosistem Google Flow tanpa langganan MCP pihak ketiga. *(Path `studio/...` berlaku di Mode Full Studio; pada Mode Standalone ganti `studio/` menjadi `./`.)*

---

## 1. Disiplin Kredit 70/30 & Risk Matrix
Sebelum membuka Google Flow, tandai setiap scene di blueprint:
- **`static_4k` (0 kredit video, `QA-02`):** Opening title card, infografik, diagram, atau final KV end-card → generate gambar via `image-generator` saja, **jangan** bakar kredit Veo. **Syarat Gerak Kontinu:** setiap `static_4k` yang masuk video wajib diberi gerak kontinu (`pan/zoom/parallax/callout` dinamis) + progres narasi agar tidak terbaca sebagai *static video / slideshow* yang didemonetisasi di Meta CMP, TikTok FYF/CRP, atau YPP.
- **Video Clip `x1` (low-risk):** Fluida tunggal, gerakan kamera lambat, objek stabil (`T2V` atau `I2V` dengan `SNN_anchor.png`).
- **Video Clip `x3` (high-risk):** Interaksi tangan bersarung, memotong makanan, transisi morphing kompleks, ekspresi karakter ketat.
- **Arbitrase Kredit Google Flow Pro:**
  - Habiskan lebih dulu **50 kredit gratis harian** (*non-rollover*, cukup untuk 2 klip 8s `720p` = 48 cr/hari) sebelum menyentuh kuota `1.000/bln`.
  - Untuk **Omni 1.2 Flash**, draf di **`360p` (1 cr/dtk)** lalu gunakan **Upscale `1080p`** (**0 cr untuk ≤10 dtk, +1 cr/dtk selebihnya = +5 cr untuk 15 dtk**) daripada langsung *generate* `720p` (3 cr/dtk).
  - Paket Google AI Pro juga menyertakan kredit Developer Program **\$10/bln** (klaim di AI Studio) bila memakai Gemini API (`gemini-omni-1.2-flash`).

---

## 2. Gate 2 — Kunci Visual Anchor (`S00` & `SNN_anchor.png`, 0 Kredit Video)
1. Generate `S00` *Master Identity Turnaround* via `image-generator` dan simpan salinannya ke `studio/episodes/<ep_id>/anchors/S00.png`.
2. Untuk setiap shot yang akan masuk mode *Frames-to-Video (I2V)*, generate **1 gambar full-frame tunggal** (`studio/episodes/<ep_id>/anchors/SNN_anchor.png`) dengan mengacu pada `S00.png`. **DILARANG** memakai kolase multi-panel `S00.png` langsung sebagai Start Frame I2V (`QA-01`).
3. **GATE 2 (`ask_question`):** Tampilkan preview `S00.png` & anchor ke user. Pilihan:
   - `Approve Visual Anchor & Buka Google Flow`
   - `Regenerate Anchor Tertentu`
   - `Pakai Mode Manual Copy-Paste (Buka prompts.html saja)`

---

## 3. Preflight Browser & Disposable Single-Shot Actuator
Buka `https://flow.google.com/` lewat built-in `browser` subagent (`Model="flash"`):
1. **Preflight Session Gate (WAJIB sebelum generate shot mana pun):**
   - Jika muncul halaman Login Google atau CAPTCHA/anti-bot check → **BERHENTI seketika**, laporkan ke user, dan minta user login / menyelesaikan verifikasi langsung di panel browser (dilarang keras mencoba bypass login/CAPTCHA).
   - Lanjutkan hanya setelah user mengonfirmasi sesi Google Flow sudah siap.
2. **Aturan Staging Upload & Download:**
   - Untuk mengunggah gambar anchor ke Flow, salin `anchors/SNN_anchor.png` ke `<Artifact Directory>/browser_sandbox/uploads/<filename>` dan kirim nama file tunggal `<filename>` ke prompt `browser` subagent (ingat `uploads/` terhapus otomatis saat lintas domain atau turn selesai).
   - Jangan simpan screenshot akun/billing/login pribadi ke dalam folder workspace.
3. **Disposable Single-Shot Loop (Anti Double-Spend):**
   - Eksekusi **1 shot per konfirmasi** (atau mini-batch eksplisit yang batas maksimal kredit/klipnya sudah disetujui user di Gate 1/2). Untuk proyek **`>12` scene**, terapkan **Act-1 Pilot Gate**: selesaikan dan loloskan Gate 3 untuk Act 1 end-to-end beserta laporan bakar kredit sebelum *batch* Act 2–N.
   - **Aturan Prompt I2V Anchor-Delta (`QA-13`) & Mode *First + Last Keyframe*:** Saat memakai *Frames-to-Video (I2V)* dengan `SNN_anchor.png`, masukkan **hanya perubahan gerak/transisi** (`visual_prompt` aksi + `camera_notes` + foley suffix) — **jangan** ulang deskripsi tekstur statis yang sudah ada di gambar anchor dan **jangan** tempel boilerplate `"Reference Sheet #00"` (tetap biarkan `prompts.html` hasil `studio export` utuh sebagai fallback manual T2V/*Ingredients*). Bila butuh transisi atau *reveal* terkontrol, aktifkan mode opsional **First + Last Keyframe** (`SNN_anchor.png` → `SNN_end.png`).
   - **Gotcha Operasional Flow & Gemini Omni 1.2 Flash:**
     - Cek bilah bawah durasi (`8s`/`15s`) dan laporkan estimasi biaya + sisa kredit ke user sebelum klik *Generate* (menu `+` Flow sering kembali ke gambar *Recent* sehingga video ref terlepas).
     - Saat menyertakan *video reference*, lampirkan **hanya gambar karakter tunggal** (sheet komposit multi-karakter mengunci kamera frontal). Pada adegan multi-karakter, ikat identitas via **ciri pakaian/visual** (bukan posisi kiri/kanan) dan tulis prompt ringkas (hindari dinding larangan `MUST/FORBID` berlebihan yang memicu gagal validasi).
     - Bila memakai Gemini Omni API: paksa `360p` dulu (default `720p` boros), pastikan durasi ref video `≥ target + 0.1–0.2s`, dan strip track audio via `ffmpeg` bila ditolak lalu *remux* setelah selesai.
     - **Batasan Keamanan:** Dilarang memakai wrapper tidak resmi yang melakukan *minting/bypass* reCAPTCHA (`gflow-cli`) atau mengubah footage berhak cipta/orang nyata menjadi *depth-map* untuk mengakali moderasi.
   - **Mitigasi *Face-Block* Flow, Likeness Detection (`QA-14`) & Fallback Native `Gemini Omni 1.2 Flash`:** Google Flow I2V sering memblokir upload wajah manusia fotorealistis, sementara platform menjalankan **YouTube Likeness Detection (Okt 2025)**, **TikTok Likeness Detection wajah (Nov 2026)**, serta larangan impersonasi/ahli AI di TikTok Shop → utamakan karakter fiktif dengan preset bergaya (`cyber-forensics`, `paper-comic`, `chalk-doodle`) atau mode *Ingredients-to-Video* (0 kemiripan wajah/suara orang nyata tanpa izin tertulis). Untuk klip hingga **15 detik**, draft cepat `360p`/`720p` → upscale `1080p`/`4K`, atau edit V2V percakapan atas footage *orisinal* sendiri, gunakan **Gemini Omni 1.2 Flash** native di Google Flow.
   - Pilih model (`Veo 3.1 Fast` untuk hemat kredit, `Gemini Omni 1.2 Flash` untuk klip 15s/V2V, atau sesuai preferensi user), sesuaikan rasio (`9:16` / `16:9`), pilih jumlah varian (`1` atau `3`), masukkan prompt, dan tekan Generate.
   - Setelah download selesai (pastikan **bukan** file `.crdownload` parsial), verifikasi stream video dengan `ffprobe`, pindahkan bersih ke:
     `studio/episodes/<ep_id>/renders/SXX_vN.mp4`
   - Perbarui progres resmi di disk:
     ```bash
     cd studio && uv run studio mark "<ep_id>" "SXX" done
     ```
4. **Protokol Error / Rate Limit / UI Drift (Instant Fallback):**
   - Jika shot gagal, retry maksimal **1×** saja setelah cek status render apakah sudah masuk agar tidak double-spend kredit.
   - Jika Google Flow mengubah UI secara drastis, memunculkan CAPTCHA, atau terkena limit kuota → **hentikan loop browser segera**, laporkan daftar shot yang sudah `done` vs `pending`, dan arahkan user ke `studio/episodes/<ep_id>/prompts.html` sebagai fallback copy-paste siap pakai.

---

## 4. VO-First Audio-Arc, Flow Music (Lyria) & Native ASMR Mixing
- **Default VO Tahan Kebijakan YPP, TikTok CRP & Shop LIVE:** Gunakan **Suara Manusia Sendiri** sebagai standar utama untuk mencegah risiko *Inauthentic Content* YPP, penolakan unoriginalitas TikTok CRP, serta larangan suara AI pada **TikTok Shop LIVE** (jika memakai AI VO eksternal untuk video non-LIVE, wajib paket komersial berbayar + audit *line-by-line* + tanpa meniru suara orang nyata). Gunakan BGM orisinal **Flow Music (Lyria)** yang menjaga porsi Creator Pool YT tetap **100%** (bebas klaim di Shorts `>60s` dan menyematkan watermark **SynthID**; dilarang pakai lagu pop *sped-up* bajakan).
- **Urutan Sinkronisasi VO-First (Wajib agar Audio/Visual tidak meleset):**
  1. Rekam VO (`vo_raw.wav`) → jalankan `ffmpeg silenceremove` untuk membuang jeda kosong **sebelum** mengukur durasi visual.
  2. Ukur timestamp tiap beat suara → kunci durasi & window trim klip video mengikuti ritme VO.
  3. Ambil BGM orisinal dari **Flow Music (Lyria)** (`renders/bgm.mp3`), terapkan `sidechaincompress` *ducking* di bawah VO + angkat volume saat klimaks lalu mastering **`loudnorm` `-14 LUFS` / `-1 dBTP`** agar volume konsisten lintas YT/TikTok/Meta, jaga `0.0–1.0s` bebas SFX keras, dan pertahankan `QA-07` pada prompt video Veo agar foley native (cipratan, kerenyahan, langkah kaki) tetap bersih tanpa tabrakan musik.

---

## 5. Perintah Ad-Hoc `ffmpeg` / `ffprobe` (QA & 0-Credit Trim)
Semua operasi media memanfaatkan `ffmpeg` & `ffprobe` sistem (0 paket Python tambahan). Selalu kutip path dengan `'...'` di bash/zsh (aman dari spasi & `!`); di PowerShell gunakan `"..."`.

> **Catatan C2PA/IPTC Strip & SynthID (`QA-14`):** Re-encode `ffmpeg -c:v libx264` otomatis menghapus metadata C2PA/IPTC, tetapi watermark **SynthID** (Veo/Lyria/NB3) & classifier platform tetap terdeteksi — **jangan pernah dipakai untuk bypass**. Untuk aset **fotorealistis AI**, wajib tandai episode di Gate 1 & `publish_pack.md` agar toggle manual diaktifkan di Stage 5 (YT *Altered/Synthetic*, TikTok `AIGC`, Meta `AI info` Des 2026).

- **Cek stream & durasi asli klip (`ffprobe`):**
  ```bash
  ffprobe -v error -show_entries format=duration -show_entries stream=codec_type,width,height -of json 'studio/episodes/<ep_id>/renders/S01_v1.mp4'
  ```
- **Buat 12-Frame Contact Sheet (`4x3`, aman untuk klip berdurasi pendek):**
  *(Hitung interval dari durasi asli `D`: `fps = 12 / D`)*
  ```bash
  ffmpeg -y -i 'studio/episodes/<ep_id>/renders/S01_v1.mp4' -vf 'fps=12/8,scale=360:-2,tile=4x3' -frames:v 1 -update 1 'studio/episodes/<ep_id>/qa/S01_sheet12.png'
  ```
- **0-Credit Trim Window Rescue (potong akurat & aman untuk klip tanpa audio stream):**
  ```bash
  ffmpeg -y -ss 1.2 -to 3.6 -i 'studio/episodes/<ep_id>/renders/S01_v1.mp4' -map 0:v:0 -map '0:a?' -c:v libx264 -pix_fmt yuv420p -c:a aac 'studio/episodes/<ep_id>/renders/S01_trimmed.mp4'
  ```
- **Ekstrak Frame Terakhir (Bridge I2V ke Shot/Chapter Berikutnya):**
  ```bash
  ffmpeg -y -sseof -0.1 -i 'studio/episodes/<ep_id>/renders/S01_trimmed.mp4' -frames:v 1 -update 1 'studio/episodes/<ep_id>/anchors/S01_last.png'
  ```
- **Potong Jeda Kosong VO (`silenceremove` — jalankan sebelum timing visual):**
  ```bash
  ffmpeg -y -i 'studio/episodes/<ep_id>/renders/vo_raw.wav' -af 'silenceremove=stop_periods=-1:stop_duration=0.25:stop_threshold=-38dB' 'studio/episodes/<ep_id>/renders/vo_tight.wav'
  ```
- **Ducking BGM Flow Music di Bawah VO (`sidechaincompress`):**
  ```bash
  ffmpeg -y -i 'studio/episodes/<ep_id>/renders/bgm.mp3' -i 'studio/episodes/<ep_id>/renders/vo_tight.wav' -filter_complex '[0:a]volume=0.35[bg];[bg][1:a]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=250[ducked];[ducked][1:a]amix=inputs=2:duration=longest:normalize=0[out]' -map '[out]' -c:a aac -b:a 192k 'studio/episodes/<ep_id>/renders/mix.m4a'
  ```
- **Mastering Loudness Siaran (`-14 LUFS` / `-1 dBTP`, 0 deps tambahan — jalankan setelah ducking agar konsisten di YT/TikTok/Meta):**
  ```bash
  ffmpeg -y -i 'studio/episodes/<ep_id>/renders/mix.m4a' -af 'loudnorm=I=-14:TP=-1:LRA=11' -c:a aac -b:a 192k 'studio/episodes/<ep_id>/renders/mix_master.m4a'
  ```
- **Concat Klip Final (`concat` demuxer → `assembled.mp4`):**
  *(buat `renders/clips.txt` berisi `file 'S01_trimmed.mp4'` dst., pastikan resolusi/fps sama atau re-encode ringan)*
  ```bash
  ffmpeg -y -f concat -safe 0 -i 'studio/episodes/<ep_id>/renders/clips.txt' -i 'studio/episodes/<ep_id>/renders/mix_master.m4a' -map 0:v:0 -map 1:a:0 -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart 'studio/episodes/<ep_id>/renders/assembled.mp4'
  ```
- **Burn-in Caption `.ass` (jalankan dari dalam `renders/` agar bebas error path spasi/Windows `C:\` di filter `ass=`):**
  ```bash
  cd 'studio/episodes/<ep_id>/renders' && ffmpeg -y -i assembled.mp4 -vf 'ass=captions.ass' -c:v libx264 -pix_fmt yuv420p -c:a copy -movflags +faststart final.mp4
  ```
- **0-Credit Micro-Slow VO-Timing Rescue (`0.83×–0.85×` ringan, saat baris VO sedikit melampaui klip ~3s — hapus `-af 'atempo=0.83'` jika klip bisu; untuk selisih lebih panjang, sisipkan 1 beat `static_4k` bergerakan kontinu daripada membakar kredit regenerate):**
  ```bash
  ffmpeg -y -i 'studio/episodes/<ep_id>/renders/S01_trimmed.mp4' -vf 'setpts=PTS/0.83' -af 'atempo=0.83' -c:v libx264 -pix_fmt yuv420p -c:a aac 'studio/episodes/<ep_id>/renders/S01_microslow.mp4'
  ```
- **Optical-Flow Slow-Mo Rescue (`minterpolate` + `atempo`, khusus klip 2–4s terlalu cepat — hapus `-af atempo=0.75` jika klip tanpa audio):**
  ```bash
  ffmpeg -y -i 'studio/episodes/<ep_id>/renders/S01_trimmed.mp4' -vf 'setpts=PTS/0.75,minterpolate=fps=24:mi_mode=mci' -af 'atempo=0.75' -c:v libx264 -pix_fmt yuv420p -c:a aac 'studio/episodes/<ep_id>/renders/S01_slow.mp4'
  ```
- **Crossfade Sinematik (`xfade` + `acrossfade`, KHUSUS Long-Form `16:9` — DILARANG di pembuka `9:16` Shorts `0.0s`; ganti ke `-map '[v]'` saja jika klip bisu):**
  ```bash
  ffmpeg -y -i clip1.mp4 -i clip2.mp4 -filter_complex '[0:v][1:v]xfade=transition=fade:duration=0.7:offset=<dur1_minus_0.7>[v];[0:a][1:a]acrossfade=d=0.7[a]' -map '[v]' -map '[a]' -c:v libx264 -pix_fmt yuv420p -c:a aac joined.mp4
  ```

---

## 6. Stage 4 *The Fixer* — Matriks Diagnosa & Pairwise A/B QA (`QA-13`)
**Aturan Keras:** Dilarang *blind reroll* prompt identik — diagnosa gejala terlebih dulu dan ubah minimal 1 variabel target (maksimal 1× revisi per gate, `QA-09`).

| Gejala | Penyebab Umum | Rollback & Perbaikan Pertama |
|---|---|---|
| Cacat di frame pertama / komposisi salah | Anchor I2V kurang presisi | Rollback ke `anchors/SNN_anchor.png` (pakai NB3 *editable layer* untuk perbaikan parsial) |
| Wajah / kostum karakter berubah | Ref identitas atau absensi bocor | Rollback ke `anchors/S00.png` + kunci *Absence Lock* (`QA-12`) |
| Teks acak/rusak muncul di layar | Dialog bertanda kutip di `visual_prompt` | Hapus kutipan ucapan dari `visual_prompt`, tambah `no text on screen` (`QA-12`) |
| Properti menghilang / melayang aneh | Posisi akhir benda tidak dikunci | Nyatakan *prop fate* eksplisit (`QA-12`) |
| Awal bagus tapi paruh akhir meleset | Drift temporal klip video | **0-credit `ffmpeg` trim** (`QA-08`), jangan generate ulang |
| Gerak kamera membingungkan / wajah meleleh | Multi-gerak atau orbit 360° wajah | Kurangi menjadi 1 gerak kamera/beat & hindari orbit 360° pada wajah |

**Pairwise A/B QA:** Saat membandingkan `SXX_v1.mp4` vs `SXX_v2.mp4`, nilai secara berdampingan dalam dua urutan (`v1 vs v2` lalu `v2 vs v1`) untuk mencegah bias posisi; cek cacat keras (*hard defects*) sebelum menilai estetika.
