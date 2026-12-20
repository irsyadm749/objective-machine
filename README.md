# susun-tao-audit — Skill: Susun Tentative Audit Objective dari web crawling

Skill untuk agen AI (Cherry Studio / Claude-compatible) yang mengubah hasil crawling berita
massa dan media sosial menjadi **kandidat Tentative Audit Objective (TAO/TEO)** yang siap
diuji tim pemeriksa.

TAO yang dihasilkan memuat enam unsur wajib: pertanyaan, kriteria, kondisi (dugaan),
langkah kerja tim pemeriksa, dokumen yang diperlukan, dan simpulan sementara — dalam JSON
tervalidasi plus Markdown hasil render.

> Sumber publik hanya pemantik, bukan bukti audit. TAO adalah hipotesis yang harus
> diverifikasi ke dokumen/data resmi.

## Isi

```
susun-tao-audit/
├── SKILL.md                      # alur kerja utama
├── assets/
│   └── tao_template.json         # kerangka JSON (contoh generik)
├── references/
│   ├── format-tao.md             # template enam unsur + contoh generik
│   ├── verifikasi.md             # tangga bukti, rubrik 1-5, aturan merge, materialitas
│   ├── kriteria.md               # cara mencari & memverifikasi peraturan (JDIH)
│   └── langkah-generik.md        # kaidah langkah kerja & dokumen generik
├── evals/
│   └── evals.json                # 3 kasus uji perilaku skill
└── scripts/
    ├── crawl.py                  # crawler (Trafilatura, opsi Crawl4AI, wayback via CDX, dedupe)
    ├── sample_report.py          # sampling block + sumber_log.md dari manifest crawl
    ├── validate_tao.py           # validator JSON TAO (enam unsur, skor, provenance, kriteria)
    ├── lint_overlap.py           # deteksi TAO tumpang tindih (wajib keputusan_merge)
    └── render_tao.py             # render JSON -> tao_kandidat.md + matriks_verifikasi.md
```

## Prasyarat

- `uv` (Python runner) untuk menjalankan crawler dan validator.
- Koneksi internet untuk crawling dan pencarian kriteria.

## Cara pakai singkat

```bash
# 1. crawl sumber
uv run scripts/crawl.py "https://contoh-berita.example/isu" \
  --depth 1 --max-pages 30 --wayback --emit-sources-md --output crawl_out

# 2. turunkan blok sampling dari manifest crawl
uv run scripts/sample_report.py crawl_out --update tao.json --sumber-log sumber_log.md

# 3. tulis tao.json (lihat assets/tao_template.json), lalu validasi + lint
uv run scripts/validate_tao.py tao.json
uv run scripts/lint_overlap.py tao.json

# 4. render Markdown dari JSON tervalidasi
uv run scripts/render_tao.py tao.json --out-dir .
```

Atau minta agen yang memuat skill ini: "susun TAO untuk isu X dari berita dan media sosial".

## Sanitasi

Repositori ini berisi skill generik. Nama instansi, program nyata, nomor peraturan nyata,
dan contoh hasil kasus tertentu sengaja **tidak** disertakan; contoh dalam template bersifat
placeholder generik.

## Lisensi

MIT — silakan gunakan dan sesuaikan.
