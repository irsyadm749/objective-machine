---
name: susun-tao-audit
description: >-
  Susun Tentative Audit Objective (TAO/TEO) dari hasil web crawling berita massa dan media
  sosial: kumpulkan sinyal, uji keterverifikasi dengan rubrik berjangkar, lalu rumuskan TAO
  lengkap (pertanyaan, kriteria, kondisi, langkah kerja tim pemeriksa, dokumen yang
  diperlukan, dan simpulan sementara) dalam JSON yang tervalidasi. Gunakan skill ini setiap
  kali pengguna menyebut TAO, TEO, tujuan audit sementara, audit objective dari
  berita/media sosial, sentimen publik untuk perencanaan audit, atau meminta daftar
  kandidat area audit dari informasi publik — termasuk bila pengguna hanya meminta "cari
  isu untuk diaudit" dari berita atau media sosial.
metadata:
  versi: "1.7.0"
  bahasa: "id"
---

# Susun TAO dari web crawling

Skill ini mengubah hasil crawling berita massa dan media sosial menjadi **kandidat Tentative
Audit Objective (TAO/TEO)** yang siap diuji tim pemeriksa. TAO adalah hipotesis awal, bukan
temuan. Skill ini menolong memilih **ke mana tim harus melihat** dan **bagaimana
membuktikannya**, bukan membuktikan kesalahan.

Dua hal yang menentukan mutu keluaran:

1. **Sumber publik hanya menunjuk arah.** Ia boleh menyalakan lampu kuning, tidak boleh
   menjadi dasar simpulan audit. TAO dari sumber publik wajib membawa jalur verifikasi.
2. **Setiap TAO memuat enam unsur**: pertanyaan, kriteria, kondisi, langkah kerja tim
   pemeriksa, dokumen yang diperlukan, dan simpulan sementara. Keluaran JSON diperiksa
   `scripts/validate_tao.py`; TAO yang kehilangan satu unsur ditolak.

## Prasyarat

Skill membawa crawler di `scripts/crawl.py` (Trafilatura + opsi Crawl4AI). Periksa:

```bash
command -v uv && uv --version
```

- **Ada `uv`** → jalankan crawler (Bagian 1). Ini jalur utama yang terintegrasi.
- **Tidak ada `uv`** → jangan mengarang hasil crawl. Pakai alat pencarian web dan pengambil
  halaman yang tersedia di lingkungan agent (web search / fetch / browser), catat URL dan
  tanggal akses, dan sampaikan bahwa crawling penuh butuh `uv`.
- **Situs render JavaScript** → tambahkan `--js` dengan `uv run --with crawl4ai ...` (atau
  pakai browser automation yang tersedia di lingkungan agent).
- **Pencarian kriteria** memakai alat pencarian web + pengambil halaman yang tersedia di
  lingkungan agent, atau akses langsung portal JDIH; tidak butuh alat tambahan.

Selalu arahkan `--output` ke workspace sesi (mis. `./crawl_out`), **bukan** ke folder skill.

## Alur kerja

### 1. Kumpulkan sumber

```bash
uv run scripts/crawl.py "<seed1>" "<seed2>" \
  --depth 1 --max-pages 30 --same-domain \
  --include '/berita|/news|/artikel|/opini' \
  --wayback --emit-sources-md --output crawl_out
```

- `--wayback` menanyakan CDX API web.archive.org untuk snapshot terdekat bila situs memblokir robots.txt atau gagal. Bila tidak ada arsip, manifest mencatat `robots-blocked; no-archive-snapshot` — sumber itu **tidak boleh** dihitung sebagai pemicu terkonfirmasi.
- `--emit-sources-md` menulis `sumber_log.md` langsung dari manifest (jangan ditulis tangan).
- Crawler menandai duplikat/sindikasi (`duplicate_of`) lewat kemiripan isi.
- Manifest `index.jsonl` memuat tanggal, penulis, sitename, status, galat, dan `via_wayback`.

**Sampling, bukan sensus.** Crawl adalah sampel berita/media, bukan seluruh populasi. Catat
kriteria pemilihan seed (mis. rentang tanggal, portal terpilih, kata kunci), jumlah yang
diperiksa, dan batas cakupan. Jangan menyimpulkan "seluruh wilayah" dari sampling ini —
cukup "sinyal muncul pada sampel portal berikut".

Untuk media sosial, pakai hanya sumber publik yang dapat diakses tanpa melanggar ToS
(pencarian publik, agregator, unggahan publik). Bila adapter nyata tidak tersedia,
nyatakan keterbatasan itu; jangan mengklaim cakupan media sosial yang tidak ada.

Jika hasil kosong/tipis, perbaiki query atau seed sebelum memaksakan TAO.

### 2. Normalisasi dan kronologi

- Buang duplikat/sindikasi; hitung sumber **per organisasi penerbit**. Telusuri yang paling awal.
- Pisahkan klaim faktual dari opini dan keluhan.
- Susun garis waktu memakai kolom `date`: kapan muncul, masih berlangsung?, sudah dijawab?
- Tandai pola tidak wajar (akun baru, teks identik, lonjakan serentak).

### 3. Uji keterverifikasi (berbasis sampling)

Pakai `references/verifikasi.md`: tangga bukti (1 sinyal → 2 terkonfirmasi → 3 bukti audit),
rubrik jangkar 1–5 untuk lima komponen, dan aturan penggabungan TAO.

- Pemicu dicatat sebagai objek `{sumber, tanggal, url, cara: crawl|wayback|search, dikonfirmasi}`. Hanya `crawl`, `wayback`, atau `search` yang `dikonfirmasi: ya` yang dihitung sebagai sumber independen.
- Tingkat 1 → status `pantau`, bukan TAO.
- Tingkat 2+ → kandidat TAO. Status `kandidat` wajib skor ≥ 2,5.
- Temuan pengawasan resmi (lembaga pengawasan resmi/inspektorat) = tingkat 2 kuat, bukan bukti audit.

### 4. Cari sendiri kriteria yang berlaku

Sebelum menulis TAO, jalankan `references/kriteria.md`: telusuri portal JDIH resmi
(lembaga peraturan pemerintah dan kementerian terkait) untuk peraturan yang mengikat isu. Ambil jenis, nomor, tahun,
pasal relevan, status (berlaku/diubah/dicabut), URL, dan relevansi. Jangan mengarang nomor;
bila belum ditemukan, tandai `status: belum ditemukan` dan jadikan penetapan kriteria langkah
pertama survey pendahuluan. Catat di `sumber_kriteria.md`.

Validator menolak kriteria tanpa nomor+tahun+URL dokumen (bukan root portal), relevansi, ukuran, dan `status_diverifikasi`, kecuali berstatus `belum ditemukan`. Bila istilah yang dirujuk pengguna berbeda dari istilah hukum, isi `catatan_istilah` di root JSON.

### 5. Rumuskan TAO dan tulis JSON

Ikuti `references/format-tao.md`, `references/langkah-generik.md`, dan
`assets/tao_template.json`. Isi tiap TAO:

1. `pertanyaan` — satu pertanyaan tajam; sebut jenis, entitas, lokasi, periode.
2. `kriteria` — daftar objek `{nama, jenis, nomor, tahun, pasal, status, sumber, relevansi}`
   hasil pencarian sendiri di Bagian 4.
3. `kondisi` — dugaan dari sinyal, bukan fakta.
4. `langkah_kerja` — urutan pengumpulan bukti yang **generik** (berlaku untuk auditor pemerintah
   di berbagai unit): telaah regulasi → minta data → uji data → uji petik → wawancara → observasi.
   Sebut jenis data dan tujuan, bukan nama instansi/sistem/pejabat tertentu. Pemicu sinyal
   tetap spesifik; prosedur tidak.
5. `dokumen` — daftar generik {nama, pemilik, kegunaan}; pemilik ditulis peran (unit
   pengelola program, pemilik anggaran, pengawas internal), bukan nama instansi.
6. `simpulan` — {confirm, refute, insufficient}.

Sertakan `skor`, `skor_komponen`, `status`, `prioritas` (skor × materialitas), dan `pemicu`.

### 6. Validasi, lint, dan serahkan

```bash
uv run scripts/sample_report.py crawl_out --update tao.json --sumber-log sumber_log.md
uv run scripts/validate_tao.py tao.json
uv run scripts/lint_overlap.py tao.json
```

- `sample_report.py` menurunkan blok `sampling` dan `sumber_log.md` langsung dari `index.jsonl`
  (jumlah seed, terekstrak, no-archive-snapshot, via wayback, duplikat) — jangan diketik tangan.
- `validate_tao.py` memeriksa enam unsur, skor/prioritas, ruang lingkup, provenance pemicu,
  kriteria (URL dokumen + `status_diverifikasi`), dan sampling.
- `lint_overlap.py` menandai TAO yang mirip; bila overlap ≥ ambang, isi `keputusan_merge`
  (`"gabung"` atau `"pisah: <alasan>"`) agar keputusan tercatat.

Perbaiki sampai `OK`, lalu render Markdown — jangan menyalin ulang manual:

```bash
uv run scripts/render_tao.py tao.json --out-dir .
```

Renderer menghasilkan `tao_kandidat.md` dan `matriks_verifikasi.md` langsung dari JSON tervalidasi.

Tutup dengan satu paragraf untuk kepala tim: TAO mana yang layak masuk survey pendahuluan,
mana yang ditahan, data resmi apa yang paling menentukan. Jangan menyodorkan angka
"sentimen publik" dari jumlah unggahan seolah itu survei.

## Prinsip yang tidak boleh dilanggar

- Sumber publik tidak pernah menjadi bukti audit; ia hanya pemantik.
- Jangan mengubah penghitung menjadi prevalensi.
- Satu isu, satu sumber asal; sindikasi bukan konfirmasi.
- Jangan memutuskan sebelum bukti resmi; TAO memuat dugaan dan langkah verifikasi.
- Kriteria harus ada sebelum kesimpulan; bila belum ditemukan, tulis belum terverifikasi.
- Hormati robots.txt, ToS, dan data pribadi; minimalkan data pribadi.

## Rujukan

- `references/format-tao.md` — template enam unsur, contoh terisi, cara mengisi.
- `references/verifikasi.md` — tangga bukti, rubrik jangkar, aturan merge, materialitas.
- `references/kriteria.md` — cara mencari dan memverifikasi peraturan; daftar contoh kriteria.
- `references/langkah-generik.md` — kaidah langkah kerja & dokumen generik untuk auditor pemerintah.
- `scripts/crawl.py` — crawler terintegrasi (metadata, wayback via CDX, dedupe, sumber_log).
- `scripts/validate_tao.py` — validator enam unsur + skor/prioritas/ruang lingkup/sampling.
- `scripts/render_tao.py` — render JSON → `tao_kandidat.md` + `matriks_verifikasi.md`.
- `scripts/sample_report.py` — turunkan blok `sampling` + `sumber_log.md` dari manifest crawl.
- `scripts/lint_overlap.py` — deteksi TAO tumpang tindih; wajibkan `keputusan_merge`.
- `assets/tao_template.json` — kerangka JSON.
