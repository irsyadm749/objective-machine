# Tangga bukti, rubrik, dan aturan penggabungan

## Tangga bukti

| Tingkat | Ciri | Boleh dipakai untuk |
|---|---|---|
| 1 — Sinyal | Satu sumber, anonim, opini, akun tidak jelas, tangkapan layar tanpa konteks | Memilih arah pencarian; status "pantau" |
| 2 — Terkonfirmasi | ≥ 2 sumber independen kredibel, atau **temuan pengawasan resmi** (lembaga pengawasan resmi/inspektorat), atau pengakuan pejabat resmi + dokumen pendukung awal | Kandidat TAO + rencana survey pendahuluan |
| 3 — Bukti audit | Dokumen/data resmi yang diperoleh pemeriksa, wawancara, observasi, data sistem | Simpulan dan rekomendasi |

Aturan gerbang: **TAO hanya dari tingkat 2 ke atas.** Tingkat 1 masuk daftar pantau.
"Temuan pengawasan resmi" adalah tingkat 2 yang kuat tetapi **bukan** bukti audit; ia tetap
perlu diverifikasi ke dokumen sumber.

## Rubrik jangkar (anchor) 1–5 per komponen

Nilai tiap komponen dengan jangkar berikut, lalu rata-rata dan bulatkan satu desimal.

**1. Independensi sumber**
- 1 = satu sumber/anonim
- 3 = dua penerbit berbeda namun mengutip narasumber yang sama
- 5 = ≥ 3 sumber yang benar-benar terpisah (dokumen resmi + media independen + pihak terdampak)

**2. Akses ke data pembanding**
- 1 = tidak ada data resmi yang mungkin diminta
- 3 = data ada tetapi tersebar/butuh permintaan lintas instansi
- 5 = data resmi terpublikasi atau wajib disediakan (laporan kinerja, anggaran, sistem)

**3. Ketepatan klaim**
- 1 = kabur ("banyak warga mengeluh")
- 3 = menyebut tempat/waktu tetapi angka belum jelas
- 5 = angka, tempat, waktu, dan pelaku spesifik

**4. Ketersediaan kriteria**
- 1 = tidak ada standar yang jelas
- 3 = ada peraturan umum, pasal/ukuran belum ditelusuri
- 5 = peraturan bernomor + pasal + ukuran + URL portal resmi terverifikasi

**5. Kemampuan diuji dalam waktu audit**
- 1 = butuh data rahasia/kewenangan di luar jangkauan
- 3 = dapat diuji dengan permintaan data dan sampel terbatas
- 5 = dapat diuji cepat dengan data yang tersedia

Tafsir: **≥ 3,5** prioritas tinggi; **2,5–3,4** kandidat; **< 2,5** pantau/gugur.
Gerbang: status `kandidat` wajib skor ≥ 2,5.

## Aturan penggabungan TAO (anti-tumpang-tindih)

Dua kandidat **digabung** bila memenuhi salah satu:
- entitas, lokasi, dan periode sama serta pertanyaannya menguji hal yang sama dari sudut berbeda;
- satu kandidat sepenuhnya merupakan sub-pertanyaan kandidat lain.

Bila digabung, tulis satu TAO dengan pertanyaan payung dan sebut sub-aspek di langkah kerja.
Bila berbeda jenis audit (mis. kepatuhan vs efektivitas) tetapi objek sama, boleh tetap
terpisah asalkan ruang lingkup masing-masing dinyatakan eksplisit dan tidak mengulang
langkah kerja yang sama.

## Prioritas: skor × materialitas

Skor keterverifikasi bukan satu-satunya penentu prioritas. Nilai juga **materialitas**
(nilai uang, jumlah penerima, luas wilayah, risiko keselamatan/hak warga):
- **Tinggi** = skor ≥ 3,5 **atau** (skor ≥ 3 dan materialitas tinggi)
- **Sedang** = skor 2,5–3,4 dan materialitas sedang/rendah
- **Pantau** = skor < 2,5

## Penanganan duplikasi dan sindikasi

- Hitung sumber **per organisasi penerbit**, bukan per artikel.
- Berita yang mengutip berita pertama bukan konfirmasi.
- Rilis pers bersama = satu sumber. Media sosial yang mengutip berita = penguat, bukan sumber baru.
- Crawler menandai duplikat (`duplicate_of`) berdasarkan kemiripan isi; periksa manual
  sebelum menyimpulkan independensi.

## Bias dan risiko

- **Bias platform** — media sosial bukan sampel penduduk; tulis "keluhan berulang di platform X".
- **Bias pemberitaan** — isu yang tidak diberitakan belum tentu tidak terjadi.
- **Kampanye terkoordinasi** — akun baru, teks identik, unggahan serentak = tanda peringatan.
- **Kesegaran** — periksa apakah isu sudah selesai/dikoreksi/dijawab.
- **Pemuatan kepentingan** — siapa diuntungkan bila isu menjadi TAO.
- **Data pribadi** — jangan menyalin identitas warga biasa.

## Daftar periksa sebelum mengangkat TAO

- [ ] ≥ 2 sumber independen atau temuan pengawasan resmi/pengakuan resmi.
- [ ] Klaim spesifik: apa, di mana, kapan, berapa.
- [ ] Kriteria bernomor atau ditandai belum terverifikasi.
- [ ] Ada jalur memperoleh data resmi.
- [ ] Bukan isu yang sudah selesai/dikoreksi.
- [ ] Sumber publik ditulis sebagai dugaan, bukan fakta.
- [ ] Tidak tumpang tindih dengan TAO lain (atau sudah digabung).
