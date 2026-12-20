# Kriteria: cari dan verifikasi peraturan

TAO tanpa kriteria bernomor adalah opini. Skill ini **wajib mencari sendiri** peraturan dan
ketentuan yang berlaku, bukan menyerahkan tugas itu ke pengguna.

## Langkah pencarian kriteria (lakukan sebelum menulis TAO)

1. **Identifikasi isu → kata kunci regulasi.** Turunkan kata kunci dari nama program, sektor,
   dan jenis ketentuan yang mungkin mengatur (undang-undang, peraturan pemerintah, peraturan
   presiden/instruksi, peraturan menteri, keputusan kepala daerah, standar layanan).
2. **Cari di portal resmi berurutan:**
   - Portal JDIH nasional (mis. portal JDIH pemerintah) — UU, PP, Perpres, Inpres.
   - Portal JDIH kementerian/lembaga yang membidangi isu — peraturan menteri/keputusan.
   - Portal JDIH pemerintah daerah — peraturan daerah/keputusan kepala daerah.
   - Situs resmi instansi pengelola program — petunjuk teknis dan pedoman.
3. **Ambil metadata**: jenis, nomor, tahun, judul, tanggal penetapan, status (berlaku /
   diubah / dicabut), dan URL. Verifikasi status — peraturan yang dicabut bukan kriteria.
4. **Verifikasi istilah yang dirujuk pengguna.** Bila pengguna menyebut istilah tertentu ("sesuai definisi X di UU Y"), buka teks UU itu dan pastikan istilah tersebut memang ada dan didefinisikan di situ. Bila berbeda (mis. UU memakai istilah lain), catat `catatan_istilah` di root JSON dan pakai istilah hukum yang benar sebagai kriteria.
5. **Baca baris status halaman JDIH** dan isi `status_diverifikasi: ya|tidak`. Status "berlaku s.d. dicabut" atau "diubah" tidak boleh ditulis sekadar `berlaku`; bila ragu, `status_diverifikasi: tidak`.
6. **Ambil pasal dan ukuran/tolok ukur** yang relevan bila teks tersedia (PDF/HTML JDIH),
   mis. pasal tentang kewajiban, batas waktu, persentase, atau daftar penerima. Jangan
   mengutip pasal yang belum dibaca.
7. **Catat sumber** di `sumber_kriteria.md` (URL + tanggal akses) agar dapat diaudit ulang.
8. **Bila tidak ditemukan** setelah pencarian: tulis eksplisit `status: belum ditemukan` pada
   kriteria dan jadikan langkah pertama survey pendahuluan "tetapkan kriteria". Jangan
   mengarang nomor peraturan.

## Bentuk entri kriteria (dipakai di JSON)

```json
{
  "nama": "Peraturan Menteri X Nomor 1 Tahun 2026 tentang Petunjuk Teknis Program Y",
  "jenis": "Permen",
  "nomor": "1",
  "tahun": "2026",
  "pasal": "Pasal 10",
  "ukuran": "penyaluran sesuai daftar penerima dan jadwal",
  "status": "berlaku",
  "status_diverifikasi": "ya",
  "sumber": "https://portal-resmi.example/peraturan/1-2026",
  "relevansi": "Dasar pelaksanaan dan tolok ukur"
}
```

Validator menolak kriteria yang tidak memuat nomor/tahun, sumber (URL **dokumen**, bukan root portal),
relevansi, ukuran, dan `status_diverifikasi` (kecuali ditandai `status: belum ditemukan`).

## Daftar kriteria yang sudah terverifikasi

Isi daftar ini **saat menjalankan skill untuk isu tertentu**, bukan dari ingatan. Untuk
setiap isu, tambahkan tabel:

| Peraturan | Status | Pasal/ukuran relevan | Sumber (URL) | Tanggal akses |
|---|---|---|---|---|

Contoh baris (placeholder):

| Peraturan | Status | Pasal/ukuran relevan | Sumber (URL) | Tanggal akses |
|---|---|---|---|---|
| Permen X No. 1/2026 tentang Juknis Program Y | berlaku | Pasal 10: penyaluran sesuai jadwal | https://portal-resmi.example/... | 2026-01-01 |
| Peraturan Z No. 4/2025 tentang Pengelolaan Anggaran | berlaku | Pasal 20: penggunaan anggaran | https://portal-resmi.example/... | 2026-01-01 |

Kriteria yang belum ditemukan ditulis eksplisit di kolom terpisah ("belum ditemukan") agar
tidak tampak sebagai kriteria sah.
