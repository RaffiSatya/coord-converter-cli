"""
Test untuk cli.py — menjalankan perintah CLI tanpa benar-benar membuka terminal.
"""

import csv

from typer.testing import CliRunner

from cli import app

runner = CliRunner()


def test_to_utm_jogja():
    result = runner.invoke(app, ["to-utm", "--lat", "-7.782889", "--lon", "110.367083"])
    assert result.exit_code == 0
    assert "49S" in result.output
    assert "EPSG:32749" in result.output


def test_to_dms_jogja():
    result = runner.invoke(app, ["to-dms", "--lat", "-7.782889", "--lon", "110.367083"])
    assert result.exit_code == 0
    assert "7°46'58.40\" S" in result.output


def test_to_dms_invalid_latitude():
    result = runner.invoke(app, ["to-dms", "--lat", "95", "--lon", "110"])
    assert result.exit_code == 1


def test_to_utm_invalid_latitude():
    result = runner.invoke(app, ["to-utm", "--lat", "95", "--lon", "110"])
    assert result.exit_code == 1


def test_to_latlon_requires_zone():
    result = runner.invoke(app, ["to-latlon", "--easting", "430000", "--northing", "9140000"])
    assert result.exit_code != 0  # --zone wajib diisi


def test_convert_csv(tmp_path):
    # tmp_path = folder sementara yang disediakan pytest, otomatis dihapus
    input_csv = tmp_path / "input.csv"
    input_csv.write_text("nama,lat,lon\nMonas,-6.175392,106.827153\n", encoding="utf-8")
    output_csv = tmp_path / "output.csv"

    result = runner.invoke(app, ["convert-csv", str(input_csv), str(output_csv)])

    assert result.exit_code == 0
    with output_csv.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows[0]["nama"] == "Monas"
    assert rows[0]["utm_zone"] == "48S"


def test_convert_csv_missing_column(tmp_path):
    input_csv = tmp_path / "input.csv"
    input_csv.write_text("nama,latitude,longitude\nMonas,-6.17,106.82\n", encoding="utf-8")
    result = runner.invoke(app, ["convert-csv", str(input_csv), str(tmp_path / "out.csv")])
    assert result.exit_code == 1
