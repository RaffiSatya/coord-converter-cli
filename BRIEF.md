# Project 03 — `coord-converter-cli`

**Durasi:** 2–3 hari · **Fase:** 0 (Fondasi Tools)

## 🎯 Tujuan
Setelah project ini kamu bisa:
1. Paham **OOP dasar**: class, object, `__init__`, `self`, method.
2. Paham kenapa ada `if __name__ == "__main__":`.
3. Membuat CLI dengan **Typer** (versi modern dari argparse).
4. Menulis dan menjalankan **unit test** dengan pytest.
5. Alur kerja tim: **branch → push → Pull Request → merge → pull**.

**Hasil akhir:** CLI konversi koordinat WGS84 ↔ UTM dengan 28 test yang lolos, ditambah satu fitur yang kamu tambahkan sendiri lewat Pull Request.

> Sebelum mulai, selesaikan dulu sisa Project 02: catatan jurnal `entries/2026-11-02-project-02.md` sudah aku tulis. Commit dan push dulu dari folder `02-git-journal`.

---

## 📚 Bagian 1 — Konsep

### 1.1 Kenapa kodenya dipisah jadi `converter.py` dan `cli.py`?
- `converter.py` = **logika**. Hanya berisi hitungan, tidak tahu apa-apa soal terminal.
- `cli.py` = **antarmuka**. Hanya membaca input dari terminal lalu memanggil `converter.py`.

Keuntungannya: nanti di Project 13 (FastAPI) atau Project 30 (plugin QGIS), `converter.py` bisa dipakai ulang **tanpa diubah sedikit pun**, karena yang diganti hanya antarmukanya. Prinsip ini disebut **separation of concerns**, dan akan muncul di semua project berikutnya.

### 1.2 OOP dasar: class dan object
Analogi GIS:
- **Class** = skema layer. Contohnya layer "Titik" punya atribut `lat` dan `lon`.
- **Object** = satu feature di layer itu. Contohnya titik Monas dengan lat -6.17 dan lon 106.83.

```python
class Coordinate:                          # 1. definisi class (cetakan)
    def __init__(self, lat, lon):          # 2. dijalankan otomatis saat object dibuat
        self.lat = lat                     # 3. simpan data di object
        self.lon = lon

    def is_south(self):                    # 4. method = fungsi milik object
        return self.lat < 0

monas = Coordinate(-6.17, 106.83)          # 5. membuat object → __init__ dipanggil
tugu  = Coordinate(-7.78, 110.36)          #    object lain, data sendiri
monas.is_south()                           # → True
```

**`__init__`** (dua garis bawah di depan dan belakang): fungsi khusus yang **dipanggil otomatis** saat kamu menulis `Coordinate(...)`. Tugasnya menyiapkan object: menyimpan data dan memvalidasi input. Di `converter.py`, `__init__` langsung menolak latitude 95 dengan `ValueError`, jadi object yang tidak valid tidak akan pernah ada.

**`self`** = "object ini sendiri". Saat kamu memanggil `monas.is_south()`, Python sebenarnya menjalankan `Coordinate.is_south(monas)`, jadi `self` berisi `monas`. Karena itu `self.lat` berarti "lat milik object ini".

Istilah lain yang muncul di kode:
| Istilah | Contoh di kode | Artinya |
|---|---|---|
| Atribut | `self.zone` | Data yang disimpan di object |
| Method | `to_utm()` | Fungsi milik object |
| `@property` | `utm.epsg` | Method yang dipanggil **tanpa kurung**, seperti atribut. Nilainya dihitung saat dibaca |
| `__repr__` | — | Menentukan tampilan object saat di-`print` |

Fungsi dengan nama `__xxx__` disebut **dunder method** (*double underscore*). Python memanggilnya otomatis pada momen tertentu: `__init__` saat object dibuat, `__repr__` saat object di-print.

### 1.3 `if __name__ == "__main__":`
Setiap file Python punya variabel bawaan `__name__`. Nilainya tergantung **cara file itu dipakai**:

| Cara pakai | Nilai `__name__` di dalam `cli.py` |
|---|---|
| `python cli.py ...` (dijalankan langsung) | `"__main__"` |
| `from cli import app` (di-import file lain, mis. test) | `"cli"` |

Jadi `if __name__ == "__main__": app()` artinya: **jalankan CLI hanya kalau file ini dijalankan langsung**. Saat `tests/test_cli.py` meng-import `cli.py`, CLI tidak ikut jalan. Test cukup mengambil `app`-nya lalu mengujinya sendiri.

### 1.4 argparse → Typer
Di Project 01 kita memakai `argparse`, modul bawaan Python. Typer adalah library yang menyederhanakannya: **parameter fungsi otomatis menjadi argumen CLI**, dan type hint (`lat: float`) otomatis dipakai untuk mengonversi dan memvalidasi input.

```python
# argparse (Project 01)                         # Typer (Project 03)
parser = argparse.ArgumentParser()              @app.command()
parser.add_argument("--lat", type=float)        def to_utm(lat: float = typer.Option(...)):
args = parser.parse_args()                          ...
to_utm(args.lat)
```

Dua jenis input di CLI:
- **Argument** (posisi): `convert-csv sample_points.csv hasil.csv`. Urutannya penting.
- **Option** (pakai nama): `--lat -7.78`. Urutannya bebas.

Kenapa `lat`/`lon` dibuat sebagai **option**, bukan argument? Coba tebak dulu sebelum membaca jawabannya: koordinat Indonesia bernilai **negatif**. `-7.78` diawali tanda `-`, sehingga terminal mengira itu nama option. Hasilnya error: `No such option: -7`. Kalau ditulis sebagai `--lat -7.78`, Typer tahu bahwa `-7.78` adalah nilai untuk `--lat`.

### 1.5 pyproj, EPSG, dan jebakan urutan sumbu
- **EPSG:4326** = WGS84 lat/lon. **EPSG:32749** = WGS84 / UTM zona 49S. Polanya: `326xx` untuk belahan utara, `327xx` untuk selatan.
- **Jebakan klasik:** definisi resmi EPSG:4326 memakai urutan **(lat, lon)**, sedangkan hampir semua software GIS dan GeoJSON memakai **(lon, lat)** alias (x, y). `always_xy=True` memaksa pyproj **selalu** memakai urutan (x, y). Bug karena urutan sumbu tertukar adalah bug geospasial paling umum di dunia nyata.

### 1.6 Unit test dengan pytest
Test = kode yang memeriksa kode lain secara otomatis. Kalau suatu hari kamu mengubah `converter.py`, cukup jalankan `pytest`. Dalam 1 detik kamu tahu apakah ada yang rusak.

| Alat | Contoh | Fungsi |
|---|---|---|
| `assert` | `assert tugu.utm_zone() == 49` | Gagal kalau kondisinya False |
| `pytest.approx` | `== pytest.approx(500_000, abs=0.01)` | Membandingkan float dengan toleransi. Float tidak pernah persis sama |
| `@pytest.mark.parametrize` | lihat `test_round_trip` | Satu test dijalankan berkali-kali dengan data berbeda |
| `pytest.raises` | `with pytest.raises(ValueError):` | Memastikan error **memang** muncul |
| `tmp_path` | lihat `test_convert_csv` | Folder sementara khusus test, otomatis dihapus |

Test yang bagus memakai **nilai yang kebenarannya diketahui**, bukan sekadar hasil kode itu sendiri. Contohnya `test_central_meridian_on_equator`: secara definisi UTM, titik di meridian tengah zona tepat di khatulistiwa **pasti** punya easting 500.000 m dan northing 0.

### 1.7 Pull Request (PR)
Di tim, tidak ada yang commit langsung ke `main`. Alurnya:
```
branch fitur → commit → push branch → buka PR di GitHub → review → merge di GitHub → git pull di laptop
```
PR = "permintaan untuk menggabungkan branch-ku ke main". Di halaman PR, orang lain bisa melihat perubahan baris per baris, memberi komentar, dan menyetujui. Nanti di Project 23, test akan dijalankan **otomatis** di setiap PR (CI).

---

## 🛠️ Bagian 2 — Praktik (kamu yang ketik)

### Langkah 1 — Setup & coba CLI
```powershell
cd "E:\03_Raffi's Project\03-coord-converter-cli"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python cli.py --help
python cli.py to-utm --help
python cli.py to-utm --lat -7.782889 --lon 110.367083
python cli.py to-latlon --easting 430215.28 --northing 9139651.78 --zone 49 --south
python cli.py convert-csv sample_points.csv hasil.csv
cat hasil.csv
```
Bandingkan hasil `to-utm` Tugu Jogja dengan QGIS atau aplikasi lain yang biasa kamu pakai. Harusnya sama sampai level sentimeter.

Coba juga input yang salah, dan perhatikan pesan errornya:
```powershell
python cli.py to-utm --lat 95 --lon 110
python cli.py to-latlon --easting 430215 --northing 9139651
python cli.py to-utm -7.78 110.36
```

### Langkah 2 — Git & push
```powershell
git init
git status                    # .venv, hasil.csv, .pytest_cache tidak muncul
git add .
git commit -m "Add WGS84-UTM coordinate converter CLI with tests"
```
Buat repo **kosong** `coord-converter-cli` di GitHub (Public, tanpa README), lalu:
```powershell
git remote add origin https://github.com/RaffiSatya/coord-converter-cli.git
git push -u origin main
```

### Langkah 3 — Jalankan & rusak test
```powershell
pytest
pytest -v                     # -v = verbose, tampilkan nama setiap test
```
Sekarang **sengaja rusak** kodenya. Di `converter.py`, ubah `return min(zone, 60)` menjadi `return zone`, simpan, lalu:
```powershell
pytest
```
Baca output-nya: test mana yang gagal, nilai apa yang diharapkan, dan nilai apa yang didapat. Kembalikan kodenya **dengan Git**, bukan dengan Ctrl+Z:
```powershell
git status                    # converter.py modified
git diff
git restore converter.py      # buang perubahan, kembali ke versi commit terakhir
pytest                        # lolos lagi
```

### Langkah 4 — Fitur baru lewat Pull Request (bagian kodemu)
```powershell
git switch -c feature/to-dms
```
Tambahkan command `to-dms` di `cli.py` (lihat Bagian 5), plus test-nya di `tests/test_cli.py`. Lalu:
```powershell
pytest
python cli.py to-dms --lat -7.782889 --lon 110.367083
git add .
git commit -m "Add to-dms command"
git push -u origin feature/to-dms
```
Di GitHub:
1. Buka repo → muncul banner kuning **"feature/to-dms had recent pushes"** → klik **Compare & pull request**.
2. Judul: `Add to-dms command`. Di deskripsi, tulis singkat apa yang ditambahkan dan cara mengetesnya.
3. **Create pull request** → buka tab **Files changed** dan lihat diff-nya.
4. Kirim link PR-nya ke aku di chat. **Jangan merge dulu**, aku review dulu seperti di tim beneran.
5. Setelah aku setujui: **Merge pull request** → **Delete branch**.

Di laptop:
```powershell
git switch main
git pull                      # ambil hasil merge dari GitHub
git log --oneline --graph
git branch -d feature/to-dms
```

---

## 🔍 Bagian 3 — Penjelasan Kode

### `converter.py`
| Bagian | Penjelasan |
|---|---|
| `Coordinate.__init__` | Validasi rentang lat (-90..90) dan lon (-180..180). Object yang tidak valid tidak pernah tercipta |
| `utm_zone()` | Zona = `(lon + 180) // 6 + 1`. Bumi dibagi 60 irisan masing-masing 6°, mulai dari 180°W. `//` = pembagian bulat ke bawah. `min(..., 60)` menangani kasus lon = 180 tepat |
| `to_utm()` | Membuat `Transformer` dari EPSG:4326 ke EPSG UTM zona yang sesuai, lalu `transform(lon, lat)` (x dulu, karena `always_xy=True`) |
| `UtmCoordinate.epsg` | `@property` → dipanggil `utm.epsg`, bukan `utm.epsg()`. Nilainya dihitung dari zone dan south |
| `decimal_to_dms()` | Diubah ke "seperseratus detik" (bilangan bulat) **dulu**, baru dipecah dengan `divmod`. Ini mencegah hasil aneh seperti `0°59'60.00"` |

`divmod(a, b)` mengembalikan `(a // b, a % b)` sekaligus. Contoh: `divmod(130, 60)` → `(2, 10)`, artinya 130 menit = 2 derajat 10 menit.

### `cli.py`
| Bagian | Penjelasan |
|---|---|
| `app = typer.Typer(...)` | Object aplikasi CLI. `no_args_is_help=True` → kalau dijalankan tanpa perintah, tampilkan help |
| `@app.command("to-utm")` | **Decorator**: mendaftarkan fungsi di bawahnya sebagai sub-perintah `to-utm` |
| `typer.Option(...)` | `...` (Ellipsis) = wajib diisi. `typer.Option(False, "--south")` = flag opsional |
| `try / except ValueError` | Menangkap error dari `Coordinate.__init__` dan menampilkan pesan yang ramah, bukan traceback panjang |
| `raise typer.Exit(code=1)` | Keluar dengan kode error 1 (konvensi: 0 = sukses, selain 0 = gagal) |
| `csv.DictReader` | Membaca CSV menjadi list of dict: `{"nama": "Monas", "lat": "-6.17", ...}`. Nilainya **string**, jadi perlu `float()` |

---

## ❓ Bagian 4 — Kuis

1. Apa beda **class** dan **object**? Di kode ini, `Coordinate` itu yang mana, dan `Coordinate(-6.17, 106.83)` itu yang mana?
2. Kapan `__init__` dijalankan? Kenapa validasi latitude ditaruh di sana, bukan di `to_utm()`?
3. Kalau `tests/test_cli.py` menjalankan `from cli import app`, apakah CLI ikut berjalan? Jelaskan dengan `__name__`.
4. **Tebak output:** `Coordinate(0, 0).utm_zone()` menghasilkan berapa? Hitung manual dengan rumus.
5. Kenapa `python cli.py to-utm -7.78 110.36` error, sedangkan `--lat -7.78 --lon 110.36` tidak?
6. Kenapa test memakai `pytest.approx(500_000, abs=0.01)`, bukan `== 500_000`?
7. Apa beda `git restore converter.py` dengan Ctrl+Z di VS Code? Kapan `git restore` berbahaya?
8. Kenapa di tim orang tidak commit langsung ke `main`, melainkan lewat Pull Request? Sebutkan 2 alasan.

### 🐛 Cari Bug
Seseorang mengubah `to_utm` menjadi:
```python
def to_utm(self):
    utm = UtmCoordinate(0, 0, self.utm_zone(), self.is_south())
    transformer = Transformer.from_crs(WGS84_EPSG, utm.epsg)
    easting, northing = transformer.transform(self.lon, self.lat)
    ...
```
Semua test round-trip **gagal**, dan easting/northing hasilnya aneh (atau `inf`). Apa yang salah? Ada 2 cara memperbaikinya, sebutkan keduanya.

---

## ✍️ Bagian 5 — Modifikasi (bagian kamu, di branch `feature/to-dms`)

Fungsi `decimal_to_dms` dan method `Coordinate.to_dms()` **sudah ada** di `converter.py`. Tugasmu hanya menghubungkannya ke CLI.

**1. Di `cli.py`**, tambahkan command baru. Contek pola `to_utm`. Kerangkanya:
```python
@app.command("to-dms")
def to_dms(
    lat: float = typer.Option(..., help="..."),
    lon: float = typer.Option(..., help="..."),
) -> None:
    """Konversi derajat desimal ke derajat-menit-detik."""
    # TODO 1: buat object Coordinate (jangan lupa try/except ValueError seperti to_utm)
    # TODO 2: panggil method to_dms() → hasilnya 2 string (lat_dms, lon_dms)
    # TODO 3: tampilkan dengan typer.echo
```
Output yang diharapkan:
```
Latitude  : 7°46'58.40" S
Longitude : 110°22'01.50" E
```

**2. Di `tests/test_cli.py`**, tambahkan test `test_to_dms_jogja`. Contek pola `test_to_utm_jogja`: pastikan `exit_code == 0` dan `"7°46'58.40\" S"` ada di `result.output`.

**3.** Update `README.md`: tambahkan contoh `to-dms` di bagian "Cara pakai".

## 🗣️ Bagian 6 — Explain-back
> "Apa yang terjadi dari saat aku mengetik `python cli.py to-utm --lat -7.78 --lon 110.36` sampai angka easting muncul? Sebutkan file, class, dan method yang dilewati."

## ✅ Kriteria Selesai
- [ ] Jurnal Project 02 sudah di-commit & push
- [ ] Repo `coord-converter-cli` online di GitHub
- [ ] `pytest` → semua lolos (28 + test buatanmu)
- [ ] PR `feature/to-dms` dibuat, di-review, lalu di-merge
- [ ] Kuis + Cari Bug dijawab
- [ ] Explain-back dikirim

Selanjutnya → **Project 04 `gpx-analyzer`**: OOP lebih dalam, struktur package (di sini kita bahas file `__init__.py`), type hints, dan linter `ruff`.
