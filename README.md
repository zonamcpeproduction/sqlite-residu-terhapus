# SQLite Deleted Record Residue

PoC Mini Riset FORESTY (Jalur L1, Digital Forensics).
Mengukur berapa banyak record terhapus yang masih tersisa di byte mentah file SQLite (`.db` dan `-wal`) pada 7 kombinasi konfigurasi.

## Konfigurasi yang diuji

| Kode | journal_mode | secure_delete | Tahap |
|---|---|---|---|
| A | DELETE | OFF | - |
| B | DELETE | ON | - |
| C | DELETE | OFF | VACUUM |
| D | WAL | OFF | sebelum checkpoint |
| E | WAL | OFF | checkpoint |
| F | WAL | ON | sebelum checkpoint |
| G | WAL | ON | checkpoint |

## Cara menjalankan

Butuh Python 3 (modul `sqlite3` sudah bawaan, tanpa instalasi tambahan).

    python eksperimen.py

Hasil tampil di terminal dan disimpan ke `hasil.csv`.

## Hasil (SQLite 3.53.4, Python 3.15.2, Windows 11)

| Kode | Di .db | Di -wal | Recovery rate |
|---|---|---|---|
| A | 20/20 | 0/20 | 100% |
| B | 0/20 | 0/20 | 0% |
| C | 0/20 | 0/20 | 0% |
| D | 0/20 | 20/20 | 100% |
| E | 20/20 | 0/20 | 100% |
| F | 0/20 | 20/20 | 100% |
| G | 0/20 | 0/20 | 0% |

Temuan utama: pada mode WAL, `secure_delete=ON` tidak menghapus frame lama di file `-wal` sebelum checkpoint (konfigurasi F).

## File

- `eksperimen.py`: eksperimen utama untuk 7 konfigurasi
- `buat.py`: uji manual awal (satu record dihapus, lalu dicek di byte mentah)
- `hasil.csv`: hasil eksperimen

## Catatan

- Seluruh data sintetis (`MARK_0001`-`MARK_0100`) dan diuji secara lokal tanpa jaringan.
- `wal_autocheckpoint=0` dipakai agar kondisi sebelum checkpoint bisa diamati.
- Hanya diuji pada satu versi SQLite dan dijalankan satu kali per konfigurasi.
