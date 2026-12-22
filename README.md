# coord-converter-cli 🧭

CLI untuk konversi koordinat WGS84 (Lat/Lon) ↔ UTM, dengan zona UTM dipilih otomatis. Bisa juga mengonversi satu file CSV sekaligus.

## Instalasi

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Cara pakai

```powershell
python cli.py --help

# Lat/Lon → UTM
python cli.py to-utm --lat -7.782889 --lon 110.367083

# UTM → Lat/Lon
python cli.py to-latlon --easting 430215.28 --northing 9139651.78 --zone 49 --south

# Desimal → DMS
python cli.py to-dms --lat -7.782889 --lon 110.367083

# Satu file CSV (kolom default: lat, lon)
python cli.py convert-csv sample_points.csv hasil.csv
```

Contoh output `to-utm`:

```
Zona     : 49S (EPSG:32749)
Easting  : 430,215.28 m
Northing : 9,139,651.78 m
```

## Test

```powershell
pytest
```

## Struktur

| File | Isi |
|---|---|
| `converter.py` | Logika konversi (class `Coordinate`, `UtmCoordinate`, fungsi `decimal_to_dms`) |
| `cli.py` | Antarmuka terminal (Typer) |
| `tests/` | Unit test (pytest) |
| `sample_points.csv` | 8 landmark Indonesia untuk latihan |

## Keterbatasan
Pengecualian zona UTM di Norwegia dan Svalbard tidak ditangani.

---
Project 03 dari roadmap belajar saya.
