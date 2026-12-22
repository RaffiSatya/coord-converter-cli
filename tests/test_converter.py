"""
Unit test untuk converter.py. Jalankan dengan: pytest
Setiap fungsi yang namanya diawali `test_` otomatis dijalankan oleh pytest.
"""

import pytest

from converter import Coordinate, UtmCoordinate, decimal_to_dms


# --- Zona UTM -----------------------------------------------------------------

def test_utm_zone_yogyakarta():
    tugu = Coordinate(-7.782889, 110.367083)
    assert tugu.utm_zone() == 49
    assert tugu.is_south() is True


@pytest.mark.parametrize(
    ("lon", "expected_zone"),
    [
        (-180, 1),
        (0, 31),
        (106.8, 48),   # Jakarta
        (119.4, 50),   # Makassar
        (180, 60),     # batas paling timur
    ],
)
def test_utm_zone_boundaries(lon, expected_zone):
    assert Coordinate(0, lon).utm_zone() == expected_zone


def test_utm_epsg_and_label():
    utm = UtmCoordinate(0, 0, zone=49, south=True)
    assert utm.epsg == 32749
    assert utm.zone_label == "49S"
    assert UtmCoordinate(0, 0, zone=48, south=False).epsg == 32648


# --- Konversi -----------------------------------------------------------------

def test_central_meridian_on_equator():
    # Di garis khatulistiwa tepat di meridian tengah zona 48 (105°E),
    # easting = 500.000 m (false easting) dan northing = 0.
    utm = Coordinate(0, 105).to_utm()
    assert utm.easting == pytest.approx(500_000, abs=0.01)
    assert utm.northing == pytest.approx(0, abs=0.01)


def test_southern_hemisphere_uses_false_northing():
    # Sedikit di selatan khatulistiwa → northing mendekati 10.000.000 m
    utm = Coordinate(-0.000001, 105).to_utm()
    assert utm.south is True
    assert utm.northing == pytest.approx(10_000_000, abs=1)


@pytest.mark.parametrize(
    ("lat", "lon"),
    [
        (-6.175392, 106.827153),   # Monas
        (-7.782889, 110.367083),   # Tugu Jogja
        (-0.305212, 100.369489),   # Jam Gadang
        (51.477928, -0.001545),    # Greenwich, belahan utara & barat
    ],
)
def test_round_trip(lat, lon):
    # LatLon → UTM → LatLon harus kembali ke titik awal
    back = Coordinate(lat, lon).to_utm().to_latlon()
    assert back.lat == pytest.approx(lat, abs=1e-7)
    assert back.lon == pytest.approx(lon, abs=1e-7)


# --- Validasi -----------------------------------------------------------------

@pytest.mark.parametrize(("lat", "lon"), [(91, 0), (-91, 0), (0, 181), (0, -181)])
def test_invalid_coordinate_raises(lat, lon):
    with pytest.raises(ValueError):
        Coordinate(lat, lon)


def test_invalid_zone_raises():
    with pytest.raises(ValueError):
        UtmCoordinate(500_000, 0, zone=61, south=False)


# --- DMS ----------------------------------------------------------------------

@pytest.mark.parametrize(
    ("value", "is_lat", "expected"),
    [
        (-7.5, True, "7°30'00.00\" S"),
        (110.25, False, "110°15'00.00\" E"),
        (0, True, "0°00'00.00\" N"),
        (-0.5, False, "0°30'00.00\" W"),
        (0.9999999, True, "1°00'00.00\" N"),   # pembulatan tidak boleh menghasilkan 60"
    ],
)
def test_decimal_to_dms(value, is_lat, expected):
    assert decimal_to_dms(value, is_lat) == expected
