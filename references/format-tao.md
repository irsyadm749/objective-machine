# Format TAO enam unsur (v1.4)

Setiap TAO ditulis dengan enam unsur wajib + metadata. Jangan menyerahkan TAO yang
kehilangan salah satunya. **Langkah kerja dan dokumen bersifat generik** (lihat
`langkah-generik.md`); hanya pemicu yang spesifik dari hasil sampling crawl.

## Struktur JSON

```json
{
  "issue": "...",
  "sampling": { "metode": "...", "cakupan": "...", "batasan": "..." },
  "taos": [
    {
      "id": "TAO-01",
      "title": "...",
      "jenis": "efektivitas | ekonomi | efisiensi | kepatuhan | pengendalian",
      "entitas": "...",
      "periode": "...",
      "ruang_lingkup": {
        "entitas": "...",
        "periode": "...",
        "wilayah": "...",
        "pengecualian": "..."
      },
      "skor": 3.8,
      "skor_komponen": {
        "independensi": 4, "data": 4, "ketepatan": 3, "kriteria": 5, "kemudahan_uji": 3
      },
      "status": "kandidat | pantau | gugur",
      "prioritas": "tinggi | sedang | pantau",
      "materialitas": { "nilai": "tinggi | sedang | rendah", "alasan": "..." },
      "pemicu": [
        { "sumber": "media A", "tanggal": "2026-02-15",
          "url": "https://...", "cara": "crawl | wayback | search", "dikonfirmasi": "ya | tidak" }
      ],
      "catatan_istilah": "opsional: bila istilah rujukan pengguna berbeda dari istilah hukum",
      "pertanyaan": "...",
      "kriteria": [
        {
          "nama": "...", "jenis": "PP", "nomor": "16", "tahun": "2021",
          "pasal": "...", "ukuran": "...", "status": "berlaku | diubah | belum ditemukan",
          "status_diverifikasi": "ya | tidak",
          "sumber": "https://...", "relevansi": "..."
        }
      ],
      "kondisi": "...",
      "langkah_kerja": ["..."],
      "dokumen": [{ "nama": "...", "pemilik": "...", "kegunaan": "..." }],
      "simpulan": { "confirm": "...", "refute": "...", "insufficient": "..." }
    }
  ]
}
```

## Cara mengisi tiap unsur

**Pertanyaan.** Mulai dengan "Sejauh mana…", "Apakah…", atau "Bagaimana…". Satu TAO satu
pertanyaan; jangan menumpuk tiga pertanyaan dalam satu butir. Sebut entitas, lokasi, periode.

**Ruang lingkup.** Batas eksplisit: entitas, periode, wilayah, dan pengecualian. Tanpa ini
auditor berbeda akan menafsirkan cakupan berbeda.

**Kriteria.** Penggaris, bukan kesimpulan. Cari sendiri di JDIH (lihat `kriteria.md`); isi
nomor, tahun, pasal, **ukuran/tolok ukur** (mis. "PBG diterbitkan sebelum konstruksi",
"selisih ≤ 1%"), status, URL, relevansi. Bila belum ditemukan, tulis
`status: "belum ditemukan"` dan jadikan penetapan kriteria langkah pertama survey
pendahuluan.

**Pemicu.** Setiap pemicu berupa objek dengan `sumber`, `tanggal`, `url`, `cara`
(`crawl`/`wayback`/`search`), dan `dikonfirmasi` (`ya`/`tidak`). Sumber yang hanya berupa
cuplikan pencarian dan tidak pernah dibuka penuh ditulis `dikonfirmasi: tidak` dan **tidak
dihitung** sebagai konfirmasi independen; TAO wajib punya minimal satu pemicu terkonfirmasi.

**Kondisi.** Dugaan dari sinyal sampling: "terdapat indikasi…", "dilaporkan…". Jangan
menulis "terjadi penyimpangan".

**Langkah kerja.** Generik, berurutan dari termurah: telaah regulasi → minta data → uji data
→ uji petik → wawancara → observasi → simpulkan. Sebut jenis data dan tujuan, bukan nama
instansi/pejabat.

**Dokumen.** Konkret dan dapat diminta, pemilik ditulis peran (unit pengelola program,
pemerintah daerah, pengawas internal), bukan nama orang/instansi spesifik.

**Simpulan sementara.** Nyatakan tiga arah: confirm, refute, insufficient. TAO tetap netral.

## Skor dan prioritas

- `skor_komponen` lima komponen 1–5; `skor` = rata-rata (dibulatkan 1 desimal). Validator
  menolak bila tidak cocok.
- `prioritas` mengikuti aturan: skor ≥ 3,5 → tinggi; skor 3,0–3,4 dengan materialitas tinggi
  → tinggi; skor 2,5–3,4 → sedang; skor < 2,5 → pantau.

## Contoh terisi (generik)

```json
{
  "id": "TAO-01",
  "title": "Ketepatan penyaluran bantuan pangan daerah",
  "jenis": "efektivitas",
  "entitas": "unit pengelola program bantuan pangan",
  "periode": "2026",
  "ruang_lingkup": {
    "entitas": "unit pengelola program bantuan pangan",
    "periode": "TA 2026",
    "wilayah": "kabupaten/kota sampel",
    "pengecualian": "bantuan dari sumber anggaran lain"
  },
  "skor": 3.8,
  "skor_komponen": { "independensi": 4, "data": 4, "ketepatan": 3, "kriteria": 4, "kemudahan_uji": 4 },
  "status": "kandidat",
  "prioritas": "tinggi",
  "materialitas": { "nilai": "tinggi", "alasan": "nilai bantuan dan jumlah penerima besar" },
  "pemicu": ["laporan media lokal, 3 penerbit, Feb 2026"],
  "pertanyaan": "Sejauh mana penyaluran bantuan pangan daerah pada tahun 2026 sesuai dengan daftar penerima, jadwal, dan ketentuan yang berlaku?",
  "kriteria": [
    {
      "nama": "Peraturan Menteri X Nomor 1 Tahun 2026 tentang Petunjuk Teknis Bantuan Pangan",
      "jenis": "Permen", "nomor": "1", "tahun": "2026",
      "pasal": "Pasal 10", "ukuran": "penyaluran sesuai daftar penerima dan jadwal",
      "status": "berlaku",
      "sumber": "https://portal-resmi.example/peraturan/1-2026",
      "relevansi": "Dasar pelaksanaan dan tolok ukur penyaluran"
    }
  ],
  "kondisi": "Terdapat indikasi keterlambatan dan ketidaksesuaian penerima (dugaan).",
  "langkah_kerja": [
    "Telaah kriteria dan regulasi terkait; pastikan status berlaku",
    "Minta daftar penerima dan rekapitulasi penyaluran dari unit pengelola program",
    "Uji kesesuaian daftar dengan bukti terima melalui uji petik",
    "Wawancara pelaksana, penerima manfaat, dan pengawas internal",
    "Analisis, triangulasi, dan simpulkan"
  ],
  "dokumen": [
    { "nama": "Daftar penerima dan rekapitulasi penyaluran", "pemilik": "unit pengelola program", "kegunaan": "Uji kesesuaian" },
    { "nama": "Bukti terima penyaluran", "pemilik": "unit pelaksana lapangan", "kegunaan": "Uji ketepatan" }
  ],
  "simpulan": {
    "confirm": "Terdapat ketidaksesuaian penerima dan keterlambatan; rekomendasi perbaikan pengendalian.",
    "refute": "Penyaluran sesuai ketentuan.",
    "insufficient": "Status pantau dengan permintaan data."
  }
}
```

## Matriks prioritas

Validator tidak membuat matriks; `scripts/render_tao.py` menghasilkannya dari `tao.json`.
