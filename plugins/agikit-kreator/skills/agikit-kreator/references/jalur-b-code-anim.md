# Jalur B — Animasi Kode 0-Kredit (Stickman, Explainer & Motion Graphic)

Gunakan playbook ini saat user memilih **Jalur B** — membuat video ber-ritme tinggi (Reels/Shorts 15–45 detik atau Explainer 60–90 detik) menggunakan kode deterministik dengan **0 kredit video AI**. *(Path `studio/...` berlaku di Mode Full Studio; pada Mode Standalone ganti `studio/` menjadi `./`.)*

---

## 1. Format Andalan Jalur B
1. **Abstract Concept Race / Stickman Metaphor (9:16, 15–30s):**
   - Mengubah konsep abstrak (*Talent vs Money vs Hard Work vs Luck*, *Focus vs Distraction*, *Fear vs Discipline*) menjadi karakter stickman atau ikon geometris glowing dengan warna kontras di atas latar gelap (`#0B0F17`).
   - Setiap 2–3 detik harus ada progres visual/kompetisi yang memancing rasa ingin tahu sampai detik akhir.
2. **Cyber-Forensics / Tech Explainer Diagram (16:9 atau 9:16, 30–90s):**
   - Alur paket data, arsitektur sistem, anatomi bug/enkripsi, kartu UI bergerak, garis panah animasi, dan sorotan kode yang bersih tanpa artefak teks AI.
3. **Kinetic Typography & Hook Cards:**
   - Teks punchy sinkron dengan beat/narasi untuk pembuka video atau disisipkan di antara klip statis/diagram.
4. **5 Primitif Hook Visual-Data (`0–3s`, 100% *brand-safe*) & Higienitas Layar:**
   - Pilih salah satu primitif kode: *(1) Value/Price Shock* (angka/biaya besar yang membelah ekspektasi), *(2) Big Split* (dua garis/metrik kontras bergerak serempak), *(3) Myth Cross-Out* (klaim umum dicoret cepat lalu diganti fakta inti), *(4) Scale/Size Shock* (*pan/zoom* batang perbandingan ekstrem), *(5) Map/System Zoom* (*focal zoom* `~3×` dari peta/sistem luas tepat ke satu anomali).
   - Terapkan disiplin **satu frasa atau angka besar dalam satu waktu** (*one big phrase/number at a time*) — hindari kotak *bullet* generik atau kartu *glowing* penuh teks, dan gunakan deskriptor tata bahasa visual murni tanpa slug gaya/nama kreator bermerek dagang.

> **Cross-Platform Compliance Box (`QA-02, QA-14`):**
> - **Anti-Text-Montage & Anti-Slideshow:** Selalu padukan *kinetic typography* dengan diagram/objek beranimasi kontinu + VO manusia orisinal agar tidak terkena larangan *Text Montage / Static Video* (Meta CMP) maupun *Inauthentic Content* (YPP).
> - **Status AI Disclosure Jalur B:** Animasi 2D bergaya murni (Canvas/SVG/Remotion) **dikecualikan** dari toggle AI realistis YouTube, Meta, & TikTok — **kecuali** mencampur footage fotorealistis AI atau kloning suara orang nyata *(catatan: BGM Flow Music/Lyria membawa SynthID)*.
> - **Clean Audio & Loop Asli:** Jaga **0 musik klaim pihak ketiga** pada explainer `9:16` `>60s` dan pastikan `qa/final_sheet12.png` menunjukkan progres visual kontinu dengan **0 pengulangan/duplikasi klip (*loop padding*)**.

---

## 2. Alur Produksi Deterministik (Tetap 0 Heavy Deps di `studio/`)
1. **Kunci Cerita & VO-First Timing di `episode.json`:** Tetap gunakan `uv run studio new` & `uv run studio export` agar naskah, durasi tiap beat (`S01..SNN`), dan progress tercatat di `studio/episodes/<ep_id>/`. Jika memakai narasi, rekam VO sendiri → jalankan `ffmpeg silenceremove` → ukur timestamp tiap kalimat terlebih dulu agar cue animasi di kode mengikuti beat suara.
2. **Spesifikasi Gaya Terukur (*Quantified Color & Timing Budget*):** Jika `<ROOT>/VIDEO-DESIGN.local.md` sudah ada (`workspace_state.video_design_local == true`), **warisi langsung** token warna HEX, tipografi, transisi, dan komponen reusable-nya agar semua episode seragam tanpa merancang ulang dari nol. Jika belum ada, cantumkan porsi area palet HEX secara eksplisit (mis. 70% latar `#0B0F17`, 20% panel `#131B2E`, 10% aksen tunggal `#38BDF8`), rasio ketebalan garis, proporsi durasi transisi, dan daftar `Avoid:` (tanpa menambah file JSON ke `studio/presets/`).
3. **Pilih Skill & Kontrak Render Deterministik:**
   - Untuk animasi React terstruktur & timeline kompleks: ikuti skill **`remotion`** atau **`motionmaxxing`** / **`gsap-timeline`** yang sudah terpasang (atau skill MIT eksternal opsional seperti `yihui-dev/awesome-opus5-5-videos` / `NiazMorshed2007/reanimate` bila dipasang sendiri oleh user tanpa mem-vendor ke repo). Boleh juga merujuk `XiaoyeCodes/code-animation-prompts` sebagai **skill eksternal opsional** yang dipasang user sendiri (*catatan lisensi: inti koleksinya non-MIT dan melarang bundling/resale komersial — dilarang menyalin atau mem-vendor 125 MB asetnya ke repo Agikit Kreator*).
   - Untuk halaman **HTML5 Canvas / SVG self-contained** (`studio/episodes/<ep_id>/scene.html`): standarkan ke **`window.renderAt = async (t) => { ... }`** (berbasis detik `float`), dukung query **`?export=1`** (matikan `requestAnimationFrame` & CSS autoplay serta kunci *seeded RNG*), dan tunggu **`await document.fonts.ready`** sebelum menangkap frame. Aset **Live Editable SVG** dari **Nano Banana 3** (Google Flow) dapat langsung dimasukkan ke `scene.html` / Remotion untuk explainer callout.
   - **Authoring Dual-Aspect Parametrik (`16:9` + `9:16`):** Turunkan layout, skala font, dan margin aman `QA-11` dari dimensi kanvas (`const isPortrait = height > width;`) sehingga **satu file scene** dapat di-render bersih untuk `16:9` dan `9:16` tanpa duplikasi kode.
4. **Integrasi Audio (Opsional):**
   - Padukan dengan voiceover sendiri (`vo_tight.wav`) atau BGM/SFX orisinal dari **Google Flow Music** (`renders/bgm.mp3`).

---

## 3. Render & Visual QA (`ffmpeg`)
Jangan pernah menambahkan Playwright, Chromium, atau library render lain ke dalam `studio/pyproject.toml` (`dependencies = []`). Playwright/Chromium tetap bersifat **eksternal/ad-hoc** di luar `studio/`.

**Pre-Render 4-Point Visual QA Gate (0 deps tambahan — jalankan sebelum pipe render penuh):**
Tangkap dan periksa **3–4 timestamp kunci** (`t=0.0s`, *mid-beat*, klimaks, dan akhir) pada setiap rasio target (`16:9` / `9:16`) untuk memverifikasi:
1. **0 teks terpotong/overflow** di tepi kanvas atau panel.
2. **0 tumpang tindih elemen** (*overlap* antar-label, objek, atau caption).
3. **0 tabrakan zona aman UI `9:16` (`QA-11`)** — area bawah ~20% (caption di zona *lower-center* `62–72%`, bukan `~80%`) dan kolom tombol kanan tetap bebas.
4. **0 frame kosong atau beku beruntun (`QA-02`)** — progres visual berubah nyata sebelum mulai mengalirkan seluruh frame ke `ffmpeg`.

**Jalur Utama — Streaming Pipe Tanpa File PNG Sementara (`ffmpeg -f image2pipe`):**
```bash
ffmpeg -y -f image2pipe -vcodec png -framerate 30 -i - \
  -i "studio/episodes/<ep_id>/renders/bgm.mp3" \
  -map 0:v:0 -map 1:a:0 -shortest \
  -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart \
  "studio/episodes/<ep_id>/renders/final.mp4"
```

**Fallback (bila Playwright tidak terpasang atau memakai export PNG berurutan):**
```bash
ffmpeg -y -framerate 30 -i "<frame_dir>/frame_%05d.png" \
  -i "studio/episodes/<ep_id>/renders/bgm.mp3" \
  -map 0:v:0 -map 1:a:0 -shortest \
  -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart \
  "studio/episodes/<ep_id>/renders/final.mp4"
```
*(Jika belum ada audio, hapus `-i ...bgm.mp3 -map 1:a:0 -shortest -c:a aac -b:a 192k` dan gunakan `-map 0:v:0`).*

**Spesifikasi Caption & Safe-Zone (`QA-11`, 0 biaya aplikasi tambahan):** Render caption langsung di kode/Remotion — maksimal **2–4 kata per frasa**, tidak bertumpuk antar-beat, font tebal dengan *stroke + drop shadow*, diposisikan di zona *lower-center* **`62–72%`** (aman dari ~20% area bawah — jangan `~80%` — serta bebas dari tombol sisi kanan Shorts `9:16`).

Setelah render selesai:
1. Buat 12-frame contact sheet (`qa/final_sheet12.png`) via `ffmpeg` untuk memverifikasi teks tidak terpotong di zona aman (margin atas/bawah Reels), transisi mulus, **progres visual kontinu di seluruh frame**, dan **0 duplikasi klip (*loop padding*)** (`QA-02, QA-14`).
2. Masuk **Gate 3**: minta persetujuan user sebelum menandai `uv run studio mark "<ep_id>" S01 done` (dan seterusnya).
