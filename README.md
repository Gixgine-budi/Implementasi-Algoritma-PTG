# MA3051 Teori Graf - Tugas Kelompok

## Anggota

| Nama | NIM | Peran |
| ---  | --- | ----- |
| Muhammad Iqbal Raihan  | 135524011 | A2 |
|      |     |       |
|      |     |       |

## Status pengerjaan

| Bagian | Soal | Isi | PIC | Status |
| --- | --- | --- | --- | --- |
| A | 1 | Cek keterhubungan + cek pohon |  | Belum |
| A | 2 | Cek sirkuit Euler + Hierholzer | 13524011 | Kode ada di `src/A2.py`; laporan belum |
| B | 1 | Pewarnaan greedy + eksperimen urutan titik |  | Belum |
| B | 2 | Hitung muka graf bidang + verifikasi Formula Euler |  | Belum |
| A | - | Laporan PDF gabungan Soal 1 dan 2 |  | Belum |
| B | - | Laporan PDF gabungan Soal 1 dan 2 |  | Belum |

A2 sudah dikerjakan di sisi kode. Yang masih perlu untuk A2: rapikan keluaran, tulis algoritma Hierholzer di laporan, dan cantumkan sumber belajar.

## Pembagian tugas dari soal

Setiap algoritma memakai masukan **matriks ketetanggaan** graf `G`.

### Bagian A

**Soal 1**

1. Algoritma cek apakah `G` terhubung.
2. Algoritma cek apakah graf tak berarah adalah pohon: terhubung dan tepat `v - 1` sisi. Pakai algoritma poin 1.
3. Implementasi Python.

Keluaran yang diharapkan: terhubung / tidak terhubung, lalu pohon / bukan pohon.

**Soal 2**

1. Algoritma cek apakah graf memiliki sirkuit Euler dengan memeriksa apakah setiap titik berderajat genap.
2. Pelajari Algoritma Hierholzer. Sumber belajar wajib ditulis di laporan.
3. Gabungkan poin 1 dan 2: jika ada sirkuit Euler, keluarkan juga satu sirkuit Euler.
4. Implementasi Python.

File saat ini: `src/A2.py`.

### Bagian B

**Soal 1**

1. Algoritma greedy untuk pewarnaan titik sejati berdasarkan suatu urutan titik.
2. Implementasi Python.
3. Eksperimen dengan urutan berbeda, misalnya acak, derajat terbesar didahulukan, atau urutan lain. Tulis pengamatan: urutan mana yang lebih baik.

Masukan: matriks ketetanggaan dan urutan titik. Keluaran: pewarnaan titik sejati.

**Soal 2**

1. Algoritma hitung banyak muka pada graf bidang.
2. Pakai algoritma poin 1 untuk verifikasi Formula Euler.
3. Implementasi Python.

## Struktur repo yang disepakati

Supaya pengumpulan tinggal dikemas:

```text
src/
  A1.py
  A2.py
  B1.py
  B2.py
laporan/
  laporan_A.pdf
  laporan_B.pdf
README.md
```

Saat ini baru ada `src/A2.py`. File lain ditambahkan sesuai PIC masing-masing.

## Konvensi kode

- Bahasa: Python
- Dependensi yang sudah dipakai A2: `numpy`
- Matriks ketetanggaan: baris = titik asal, kolom = titik tujuan
- Indeks titik mulai dari `0`
- Graf tak berarah: matriks harus simetris
- Satu file `.py` per soal, sesuai aturan pengumpulan

Menjalankan A2:

```bash
python src/A2.py
```

Program meminta jenis graf, jumlah titik, lalu matriks ketetanggaan. Jika graf Eulerian, program juga mencetak satu sirkuit Euler.

## Isi laporan

Untuk setiap bagian A dan B, Soal 1 dan Soal 2 digabung dalam **satu PDF**.

Laporan minimal berisi:

- algoritma setiap soal
- referensi / sumber belajar
- hasil pengamatan

Catatan khusus:

- A2: sumber belajar Hierholzer wajib ada
- B1: hasil eksperimen urutan titik wajib ada

## Pengumpulan

Kumpulkan **dua** file zip, satu untuk A dan satu untuk B.

Setiap zip berisi tepat 3 file:

1. PDF laporan bagian itu
2. `.py` Soal 1
3. `.py` Soal 2

Nama file:

```text
PROYEK_A_NIM1_NIM2_NIM3.zip
PROYEK_B_NIM1_NIM2_NIM3.zip
```

`NIM1`, `NIM2`, `NIM3` adalah **3 digit terakhir** NIM anggota. Urutan mengikuti NIM, atau sesuai kesepakatan kelompok; yang penting 3 digit terakhirnya benar.

Unggah melalui Edunex memakai akun anggota dengan NIM terkecil.

## Checklist sebelum kumpul

- [ ] Semua PIC sudah isi nama dan NIM
- [ ] `A1.py`, `A2.py`, `B1.py`, `B2.py` jalan dengan masukan matriks ketetanggaan
- [ ] Laporan A dan B sudah berisi algoritma, referensi, dan pengamatan
- [ ] Sumber Hierholzer tercantum di laporan A
- [ ] Eksperimen urutan pewarnaan tercantum di laporan B
- [ ] Zip A dan zip B masing-masing berisi 3 file
- [ ] Nama zip memakai 3 digit terakhir NIM
- [ ] Diunggah sebelum 27 Desember 2026, 17.00 oleh anggota NIM terkecil
