"""
Tugas PTG - Bagian A, Soal 1
Algoritma 1 : Memeriksa apakah graf terhubung (BFS pada matriks ketetanggaan)
Algoritma 2 : memeriksa apakah graf tak berarah adalah pohon
"""
from collections import deque
from itertools import combinations

def validasi_matriks(A):
    """Memastikan A adalah matriks ketetanggaan graf tak berarah."""
    n = len(A)
    if n == 0:
        raise ValueError("Matriks kosong: graf minimal memiliki 1 simpul.")
    if any(len(baris) != n for baris in A):
        raise ValueError("Matriks ketetanggaan harus persegi (n x n).")
    for i in range(n):
        for j in range(n):
            if int(A[i][j]) != A[i][j] or A[i][j] < 0:
                raise ValueError("Elemen matriks harus bilangan bulat >= 0.")
            if A[i][j] != A[j][i]:
                raise ValueError("Matriks harus simetris (graf tak berarah).")
    return n

def bfs(A, awal=0):
    """Mengembalikan daftar simpul yang terjangkau."""
    n = len(A)
    dikunjungi = [False] * n
    dikunjungi[awal] = True
    antrean = deque([awal])
    urutan = []

    while antrean:
        u = antrean.popleft()
        urutan.append(u)
        for v in range(n):
            if A[u][v] > 0 and not dikunjungi[v]:
                dikunjungi[v] = True
                antrean.append(v)
    return urutan

def graf_terhubung(A):
    """ALGORITMA 1: True jika graf terhubung."""
    n = validasi_matriks(A)
    return len(bfs(A)) == n

def jumlah_sisi(A):
    """Menghitung sisi dari segitiga atas matriks, termasuk diagonal (loop)."""
    n = len(A)
    return sum(A[i][j] for i in range(n) for j in range(i, n))

def graf_pohon(A):
    """ALGORITMA 2: True jika graf terhubung dan memiliki tepat v - 1 sisi."""
    if not graf_terhubung(A):          # memakai Algoritma 1
        return False
    return jumlah_sisi(A) == len(A) - 1

def periksa(nama, A):
    """Hasil pemeriksaan untuk satu graf."""
    terhubung = graf_terhubung(A)
    pohon = graf_pohon(A)
    print(f"{nama}")
    for baris in A:
        print("   ", " ".join(str(x) for x in baris))
    print(f"Jumlah simpul (v)        : {len(A)}")
    print(f"Jumlah sisi (e)          : {jumlah_sisi(A)}")
    print(f"Urutan BFS dari simpul 1 : {[u + 1 for u in bfs(A)]}")
    print("Hasil Algoritma 1        :",
          "G terhubung" if terhubung else "G tidak terhubung")
    print("Hasil Algoritma 2        :",
          "G pohon" if pohon else "G bukan pohon")
    print()

def buat_matriks(n, sisi):
    """Membuat matriks ketetanggaan dari daftar sisi (simpul mulai dari 1)."""
    A = [[0] * n for _ in range(n)]
    for u, v in sisi:
        A[u - 1][v - 1] += 1
        if u != v:
            A[v - 1][u - 1] += 1
    return A

# Data uji: (nama, jumlah simpul, daftar sisi)
DATA_UJI = [
    ("G1: pohon 5 simpul", 5, [(1, 2), (1, 3), (2, 4), (2, 5)]),
    ("G2: siklus C4", 4, [(1, 2), (2, 3), (3, 4), (4, 1)]),
    ("G3: segitiga + simpul terpencil", 4, [(1, 2), (2, 3), (3, 1)]),
    ("G4: hutan 2 komponen", 5, [(1, 2), (2, 3), (4, 5)]),
    ("G5: satu simpul", 1, []),
    ("G6: graf lengkap K4", 4,
     [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]),
    ("G7: graf bintang", 6, [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6)]),
    ("G8: lintasan dengan loop", 3, [(1, 2), (2, 3), (3, 3)]),
]

def uji_menyeluruh(maks=6):
    """Menguji SEMUA graf sederhana berlabel dengan 1 s.d. maks simpul."""
    print("Uji semua graf sederhana berlabel")
    print(f"{'v':>2} {'total graf':>11} {'terhubung':>10} {'pohon':>6}")
    for n in range(1, maks + 1):
        pasangan = list(combinations(range(1, n + 1), 2))
        total = terhubung = pohon = 0
        for k in range(len(pasangan) + 1):
            for sisi in combinations(pasangan, k):
                A = buat_matriks(n, sisi)
                total += 1
                terhubung += graf_terhubung(A)
                pohon += graf_pohon(A)
        print(f"{n:>2} {total:>11} {terhubung:>10} {pohon:>6}")

if __name__ == "__main__":
    for nama, n, sisi in DATA_UJI:
        periksa(nama, buat_matriks(n, sisi))

    uji_menyeluruh()

    # UJI GRAF SENDIRI: ubah matriks berikut
    MATRIKS_SAYA = [
        [0, 1, 1, 0],
        [1, 0, 0, 1],
        [1, 0, 0, 0],
        [0, 1, 0, 0],
    ]
    print()
    periksa("Graf masukan sendiri", MATRIKS_SAYA)
