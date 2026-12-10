---
updated_at: YYYY-MM-DD
derived_from_references: []
niche: ""
default_aspect: "9:16"
---

# Video Design System Lokal (`VIDEO-DESIGN.local.md`, Gitignored)

> File ini adalah **Design System Video** khas channel Anda yang disintesis dari 2–5 video referensi (`intake/references/`) atau dikunci secara manual. Dipakai lintas episode oleh **Jalur B (Animasi Kode)** dan **Jalur A (Visual Grammar)** agar konsisten tanpa merancang ulang dari nol, dan tetap *gitignored* agar aman saat `git pull`.

## 1. Palet Warna 60-30-10 (HEX)
- **60% Background Utama:** `#0B0F17` *(matte gelap/kontras, anti white-on-white)*
- **30% Surface / Panel / Kartu:** `#131B2E`
- **10% Aksen Utama (1 Warna Dominan per Adegan):** `#38BDF8`
- **Aksen Kontras / Bahaya (Opsional):** `#F43F5E`
- **Teks Utama:** `#F8FAFC`

## 2. Tipografi & Safe-Zone Teks
- **Font Judul / Hook:** *(mis. Inter ExtraBold / Plus Jakarta Sans Bold)*
- **Font Body / Label / Kode:** *(mis. Inter Medium / JetBrains Mono)*
- **Gaya Caption (Jalur B):** Maks 2–4 kata per frasa, tebal + stroke gelap & drop shadow halus.
- **Zona Aman (`9:16`):** Bebas 20% area bawah (judul/keranjang) & sisi kanan (tombol aksi); fokus utama di zona tengah `4:5`.

## 3. Pacing, Transisi & Motion Rules
- **Target ASL (Rata-Rata Durasi per Cut):** `1.8s – 3.0s` (Shorts) atau `4.0s – 6.0s` (Long-Form).
- **Hook Window (`0–2s`):** Visual langsung penuh di Frame `0.0s` (tanpa fade-in gelap, lulus 3-Second Mute-Test).
- **Gaya Transisi Utama:** *(mis. snappy hard cut, whip-pan <1×/klip, zoom punch 1.0 → 1.06)*
- **Komponen Animasi Reusable (Jalur B):** *(mis. kartu statistik pop-in, panah SVG garis putus-putus, progress bar atas, callout label)*

## 4. Pembeda Orisinal (*Anti-Kloning*) & Larangan (`Avoid:`)
- **Ciri Khas Channel Sendiri:** *(jelaskan 2–3 elemen yang sengaja diubah dari referensi sumber agar tampil orisinal)*
- **Avoid:** Teks kecil sulit dibaca, >1 aksen warna tabrakan, HUD sudut ramai, slide deck polos, watermark.
