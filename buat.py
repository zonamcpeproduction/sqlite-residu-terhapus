import sqlite3, os

# hapus database lama kalau ada, supaya percobaan selalu mulai dari nol
for f in ["coba.db", "coba.db-wal", "coba.db-shm", "coba.db-journal"]:
    if os.path.exists(f):
        os.remove(f)

con = sqlite3.connect("coba.db")
cur = con.cursor()

print("Versi SQLite      :", sqlite3.sqlite_version)
print("journal_mode      :", cur.execute("PRAGMA journal_mode").fetchone()[0])
print("secure_delete     :", cur.execute("PRAGMA secure_delete").fetchone()[0])

cur.execute("CREATE TABLE pesan (id INTEGER PRIMARY KEY, isi TEXT)")
for i in range(1, 6):
    cur.execute("INSERT INTO pesan (isi) VALUES (?)", (f"RAHASIA_00{i}",))
con.commit()

cur.execute("DELETE FROM pesan WHERE isi = 'RAHASIA_003'")
con.commit()

print("Isi tabel sekarang:", cur.execute("SELECT isi FROM pesan").fetchall())
con.close()
print("Database coba.db selesai dibuat.")