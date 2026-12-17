import sqlite3, os, csv

N_BARIS = 100
DIHAPUS = list(range(41, 61))   # 20 baris (id 41-60) yang akan dihapus

def penanda(i):
    return f"MARK_{i:04d}"

def bersihkan(nama):
    for akhiran in ["", "-wal", "-shm", "-journal"]:
        if os.path.exists(nama + akhiran):
            os.remove(nama + akhiran)

def pindai(path):
    # baca file sebagai byte mentah, hitung penanda baris terhapus yang masih ada
    if not os.path.exists(path):
        return set(), 0
    data = open(path, "rb").read()
    ketemu = {i for i in DIHAPUS if penanda(i).encode() in data}
    return ketemu, len(data)

def uji(kode, journal, secure, tahap):
    nama = f"uji_{kode}.db"
    bersihkan(nama)
    con = sqlite3.connect(nama)
    cur = con.cursor()
    cur.execute(f"PRAGMA journal_mode = {journal}")
    cur.execute(f"PRAGMA secure_delete = {secure}")
    if journal == "WAL":
        cur.execute("PRAGMA wal_autocheckpoint = 0")   # checkpoint hanya saat kita minta

    cur.execute("CREATE TABLE pesan (id INTEGER PRIMARY KEY, isi TEXT)")
    for i in range(1, N_BARIS + 1):
        cur.execute("INSERT INTO pesan (isi) VALUES (?)",
                    (f"{penanda(i)} pesan dummy nomor {i}",))
    con.commit()

    cur.execute(f"DELETE FROM pesan WHERE id BETWEEN {DIHAPUS[0]} AND {DIHAPUS[-1]}")
    con.commit()

    if tahap == "checkpoint":
        cur.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    elif tahap == "vacuum":
        cur.execute("VACUUM")

    sisa = cur.execute("SELECT COUNT(*) FROM pesan").fetchone()[0]
    # dipindai SEBELUM koneksi ditutup, karena menutup koneksi memicu checkpoint
    di_db, ukuran_db = pindai(nama)
    di_wal, ukuran_wal = pindai(nama + "-wal")
    con.close()

    gabungan = di_db | di_wal
    return {
        "kode": kode, "journal_mode": journal, "secure_delete": secure, "tahap": tahap,
        "baris_tersisa": sisa,
        "ketemu_di_db": len(di_db), "ketemu_di_wal": len(di_wal),
        "recovery_rate_%": round(100 * len(gabungan) / len(DIHAPUS), 1),
        "ukuran_db": ukuran_db, "ukuran_wal": ukuran_wal,
    }

KONFIGURASI = [
    ("A", "DELETE", "OFF", "-"),
    ("B", "DELETE", "ON",  "-"),
    ("C", "DELETE", "OFF", "vacuum"),
    ("D", "WAL",    "OFF", "sebelum_checkpoint"),
    ("E", "WAL",    "OFF", "checkpoint"),
    ("F", "WAL",    "ON",  "sebelum_checkpoint"),
    ("G", "WAL",    "ON",  "checkpoint"),
]

print("Versi SQLite:", sqlite3.sqlite_version)
hasil = [uji(*k) for k in KONFIGURASI]

for h in hasil:
    print(f"{h['kode']} | {h['journal_mode']:6} | secure={h['secure_delete']:3} | "
          f"{h['tahap']:18} | db={h['ketemu_di_db']:2}/20 | wal={h['ketemu_di_wal']:2}/20 | "
          f"recovery={h['recovery_rate_%']}%")

with open("hasil.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=hasil[0].keys())
    w.writeheader()
    w.writerows(hasil)
print("Hasil disimpan ke hasil.csv")