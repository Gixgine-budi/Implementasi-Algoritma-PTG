# MA3051 Teori Graf - Tugas Kelompok

## Webapp, requirements, and build

This repo includes a graph visualizer for the Bagian A algorithms in `src/A.py` and the Bagian B algorithms in `src/B.py`. Build a directed or undirected graph in the browser, inspect graph facts, then run Euler search, coloring, or face counting and watch the result animate.

Requirements:

- Python 3
- `numpy`
- `flask`
- A browser with WebGL
- Internet access on first load, because Three.js is loaded from a CDN

Install the Python packages:

```bash
pip install numpy flask
```

From the repo root, start the visualizer:

```bash
python src/visualizer/app.py
```

Then open [http://127.0.0.1:8765](http://127.0.0.1:8765).

The page can:

- switch between undirected and directed graphs
- add, remove, and move vertices
- add or remove edges by clicking two vertices or by dragging
- load presets such as C5, K4, House, Petersen, Utility, and Octahedral
- generate cycles, complete graphs, complete bipartite graphs, random k-regular graphs, and random graphs
- show graph facts: connected or not connected, tree or not a tree, planar or not planar, and the B2 face count for an undirected graph
- show weakly connected / strongly connected facts for a directed graph
- run A1 tree check
- run Euler circuit search from `src/A.py`, with the circuit drawn step by step
- run B1 Welsh-Powell, smallest-last, random order, DSATUR, and heap DSATUR, with vertices colored in order
- run B2 face counting and Euler formula verification
- open a 2D view for B2: if the graph has a crossing-free drawing, each face is filled and labeled; if not, the graph is still drawn in 2D and the B2 count is reported

Euler circuit mid-run on C8:

![Euler circuit mid-run on C8](docs/screenshots/euler-circuit.png)

DSATUR coloring mid-run on the Petersen graph:

![DSATUR coloring mid-run on the Petersen graph](docs/screenshots/vertex-coloring.png)

The command-line programs are still available:

```bash
python src/A.py
python src/A1.py
python src/A2.py
python src/B.py
python src/B1.py
python src/B2.py
```

`src/A.py` is the combined Bagian A program. It reports connectivity and tree facts, then Eulerian status and one Euler circuit when the graph is Eulerian.

`src/B.py` is the combined Bagian B program. It reports B1 colorings, then the B2 face count and Euler formula check.

## Anggota

| Nama                     | NIM      | Peran  |
| ------------------------ | -------- | ------ |
| Amanda Eka Putri         | 10123044 | A1     |
| Muhammad Amjad Firdaus   | 10324016 | B2     |
| Muhammad Iqbal Raihan    | 13524011 | A2, B1 |

## Status pengerjaan

| Bagian | Soal | Isi                                                | PIC      | Status                                 |
| ------ | ---- | -------------------------------------------------- | -------- | -------------------------------------- |
| A      | 1    | Cek keterhubungan + cek pohon                      | 10123044 | Kode ada di `src/A1.py` dan `src/A.py` |
| A      | 2    | Cek sirkuit Euler + Hierholzer                     | 13524011 | Kode ada di `src/A2.py` dan `src/A.py` |
| B      | 1    | Pewarnaan greedy + eksperimen urutan titik         | 13524011 | Kode ada di `src/B1.py` dan `src/B.py` |
| B      | 2    | Hitung muka graf bidang + verifikasi Formula Euler | 10324016 | Kode ada di `src/B2.py` dan `src/B.py` |
| A      | -    | Laporan PDF gabungan Soal 1 dan 2                  |          | Draf A1 ada di `blob/`; draf A2 ada di `laporan/` |
| B      | -    | Laporan PDF gabungan Soal 1 dan 2                  |          | Draf B2 ada di `blob/`; draf B1 ada di `laporan/` |
| -      | -    | Visualizer 3D/2D untuk Bagian A dan B              | 13524011 | Kode ada di `src/visualizer`           |

A1, A2, B1, dan B2 sudah dikerjakan di sisi kode. `src/A.py` menggabungkan A1 dan A2. `src/B.py` menggabungkan B1 dan B2. Visualizer memakai `src/A.py` dan `src/B.py`. Folder `laporan/` dan `blob/` tidak masuk git. Yang masih perlu: gabungkan laporan A dan B menjadi PDF pengumpulan, lalu kemas zip.

## Pembagian tugas dari soal

Setiap algoritma memakai masukan **matriks ketetanggaan** graf `G`.

### Bagian A

**Soal 1**

1. Algoritma cek apakah `G` terhubung.
2. Algoritma cek apakah graf tak berarah adalah pohon: terhubung dan tepat `v - 1` sisi. Pakai algoritma poin 1.
3. Implementasi Python.

Keluaran yang diharapkan: terhubung / tidak terhubung, lalu pohon / bukan pohon.

File saat ini: `src/A1.py`, digabung juga di `src/A.py`.

**Soal 2**

1. Algoritma cek apakah graf memiliki sirkuit Euler dengan memeriksa apakah setiap titik berderajat genap.
2. Pelajari Algoritma Hierholzer. Sumber belajar wajib ditulis di laporan.
3. Gabungkan poin 1 dan 2: jika ada sirkuit Euler, keluarkan juga satu sirkuit Euler.
4. Implementasi Python.

File saat ini: `src/A2.py`, digabung juga di `src/A.py`.

### Bagian B

**Soal 1**

1. Algoritma greedy untuk pewarnaan titik sejati berdasarkan suatu urutan titik.
2. Implementasi Python.
3. Eksperimen dengan urutan berbeda, misalnya acak, derajat terbesar didahulukan, atau urutan lain. Tulis pengamatan: urutan mana yang lebih baik.

Masukan: matriks ketetanggaan dan urutan titik. Keluaran: pewarnaan titik sejati.

File saat ini: `src/B1.py`, digabung juga di `src/B.py`.

**Soal 2**

1. Algoritma hitung banyak muka pada graf bidang.
2. Pakai algoritma poin 1 untuk verifikasi Formula Euler.
3. Implementasi Python.

File saat ini: `src/B2.py`, digabung juga di `src/B.py`.

## Struktur repo

```text
src/
  A.py
  A1.py
  A2.py
  B.py
  B1.py
  B2.py
  visualizer/
    app.py
    algorithms.py
    faces.py
    static/
      index.html
      app.js
      style.css
docs/
  screenshots/
README.md
```

Folder lokal yang tidak di-commit: `laporan/` dan `blob/`.

## Konvensi kode

- Bahasa: Python
- Dependensi: `numpy` untuk A, A2, B, dan B1, `flask` untuk visualizer
- Matriks ketetanggaan: baris = titik asal, kolom = titik tujuan
- Indeks titik mulai dari `0` pada A, A2, B, B1, dan visualizer
- Graf tak berarah: matriks harus simetris
- Visualizer memakai `src/A.py` untuk fakta graf, pohon, dan sirkuit Euler, serta `src/B.py` untuk pewarnaan dan muka graf bidang
- Gambar muka 2D memakai pelacak terpisah di `src/visualizer/faces.py`, tanpa mengubah `src/B2.py`

Menjalankan program gabungan Bagian A:

```bash
python src/A.py
```

Program meminta jenis graf, jumlah titik, lalu matriks ketetanggaan. Untuk graf tak berarah, program mencetak apakah graf terhubung dan apakah graf itu pohon. Untuk graf berarah, program mencetak keterhubungan lemah dan kuat. Setelah itu program mencetak apakah graf Eulerian, dan jika ya, satu sirkuit Euler.

Menjalankan A1:

```bash
python src/A1.py
```

Program menjalankan data uji bawaan, uji menyeluruh pada graf sederhana berlabel, lalu satu matriks contoh di dalam file.

Menjalankan A2:

```bash
python src/A2.py
```

Program meminta jenis graf, jumlah titik, lalu matriks ketetanggaan. Jika graf Eulerian, program juga mencetak satu sirkuit Euler.

Menjalankan B1:

```bash
python src/B1.py
```

Program meminta jumlah titik, matriks ketetanggaan, lalu jumlah percobaan urutan acak. Keluarannya memuat pewarnaan Welsh-Powell, smallest-last, DSATUR, dan hasil urutan acak.

Menjalankan B2:

```bash
python src/B2.py
```

Program meminta orde graf, lalu jumlah sisi antar setiap pasang titik. Keluarannya memuat banyaknya muka dan hasil verifikasi Formula Euler.

Menjalankan program gabungan Bagian B:

```bash
python src/B.py
```

Program meminta jumlah titik dan matriks ketetanggaan, lalu mencetak hasil pewarnaan B1 serta banyaknya muka dan verifikasi Formula Euler.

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

- [x] Semua PIC sudah isi nama dan NIM
- [x] `A1.py`, `A2.py`, `B1.py`, `B2.py` jalan dengan masukan matriks ketetanggaan
- [ ] Laporan A dan B sudah berisi algoritma, referensi, dan pengamatan
- [ ] Sumber Hierholzer tercantum di laporan A
- [ ] Eksperimen urutan pewarnaan tercantum di laporan B
- [ ] Zip A dan zip B masing-masing berisi 3 file
- [ ] Nama zip memakai 3 digit terakhir NIM
- [ ] Diunggah sebelum 27 Desember 2026, 17.00 oleh anggota NIM terkecil
