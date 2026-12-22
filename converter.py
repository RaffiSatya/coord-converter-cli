"""
converter.py — Logika konversi koordinat: Lat/Lon (WGS84) <-> UTM, dan desimal -> DMS.

File ini sengaja TIDAK tahu apa-apa soal terminal/CLI. Semua fungsi menerima angka
dan mengembalikan angka/objek, sehingga gampang dites dan bisa dipakai ulang
(misalnya nanti di API FastAPI atau plugin QGIS).
"""

from pyproj import Transformer

WGS84_EPSG = 4326


class Coordinate:
    """Satu titik dalam derajat desimal (WGS84)."""

    def __init__(self, lat: float, lon: float) -> None:
        # __init__ dipanggil otomatis saat objek dibuat: Coordinate(-7.79, 110.36)
        if not -90 <= lat <= 90:
            raise ValueError(f"Latitude harus antara -90 dan 90, dapat {lat}")
        if not -180 <= lon <= 180:
            raise ValueError(f"Longitude harus antara -180 dan 180, dapat {lon}")
        self.lat = lat
        self.lon = lon

    def utm_zone(self) -> int:
        """Nomor zona UTM (1–60). Setiap zona lebarnya 6° bujur, mulai dari 180°W."""
        zone = int((self.lon + 180) // 6) + 1
        return min(zone, 60)  # lon = 180 tepat akan menghasilkan 61

    def is_south(self) -> bool:
        return self.lat < 0

    def to_utm(self) -> "UtmCoordinate":
        """Konversi ke UTM di zona tempat titik ini berada."""
        utm = UtmCoordinate(0, 0, self.utm_zone(), self.is_south())
        transformer = Transformer.from_crs(WGS84_EPSG, utm.epsg, always_xy=True)
        # always_xy=True → urutan input/output selalu (x, y) = (lon, lat) / (easting, northing)
        easting, northing = transformer.transform(self.lon, self.lat)
        utm.easting, utm.northing = easting, northing
        return utm

    def to_dms(self) -> tuple[str, str]:
        """Kembalikan (lat_dms, lon_dms), mis. ("7°46'58.40\" S", "110°22'01.50\" E")."""
        return decimal_to_dms(self.lat, is_lat=True), decimal_to_dms(self.lon, is_lat=False)

    def __repr__(self) -> str:
        # Dipakai saat objek di-print, supaya tampil informatif, bukan <Coordinate object at 0x...>
        return f"Coordinate(lat={self.lat}, lon={self.lon})"


class UtmCoordinate:
    """Satu titik dalam UTM (meter)."""

    def __init__(self, easting: float, northing: float, zone: int, south: bool) -> None:
        if not 1 <= zone <= 60:
            raise ValueError(f"Zona UTM harus antara 1 dan 60, dapat {zone}")
        self.easting = easting
        self.northing = northing
        self.zone = zone
        self.south = south

    @property
    def epsg(self) -> int:
        """Kode EPSG WGS84/UTM: 326xx untuk belahan utara, 327xx untuk selatan."""
        return (32700 if self.south else 32600) + self.zone

    @property
    def zone_label(self) -> str:
        """Mis. '49S' atau '48N'."""
        return f"{self.zone}{'S' if self.south else 'N'}"

    def to_latlon(self) -> Coordinate:
        transformer = Transformer.from_crs(self.epsg, WGS84_EPSG, always_xy=True)
        lon, lat = transformer.transform(self.easting, self.northing)
        return Coordinate(lat, lon)

    def __repr__(self) -> str:
        return (
            f"UtmCoordinate(easting={self.easting:.2f}, northing={self.northing:.2f}, "
            f"zone={self.zone_label})"
        )


def decimal_to_dms(value: float, is_lat: bool) -> str:
    """Ubah derajat desimal ke format DMS, mis. -7.5 (lat) -> "7°30'00.00\" S"."""
    if is_lat:
        direction = "N" if value >= 0 else "S"
    else:
        direction = "E" if value >= 0 else "W"

    # Bulatkan di level detik dulu, baru dipecah. Kalau tidak, 0.9999999° bisa
    # jadi 0°59'60.00" — detik 60 itu tidak valid.
    total_hundredths = round(abs(value) * 3600 * 100)
    degrees, rest = divmod(total_hundredths, 3600 * 100)
    minutes, hundredths = divmod(rest, 60 * 100)
    seconds = hundredths / 100

    return f"{degrees}°{minutes:02d}'{seconds:05.2f}\" {direction}"
