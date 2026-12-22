"""
cli.py — Antarmuka terminal untuk converter.py, dibuat dengan Typer.

Contoh:
    python cli.py to-utm --lat -7.7829 --lon 110.3671
    python cli.py to-latlon --easting 430215.28 --northing 9139651.78 --zone 49 --south
    python cli.py convert-csv sample_points.csv hasil.csv
"""

import csv
from pathlib import Path

import typer

from converter import Coordinate, UtmCoordinate

app = typer.Typer(help="Konversi koordinat WGS84 <-> UTM.", no_args_is_help=True)


@app.command("to-utm")
def to_utm(
    lat: float = typer.Option(..., help="Latitude desimal, mis. -7.7829"),
    lon: float = typer.Option(..., help="Longitude desimal, mis. 110.3671"),
) -> None:
    """Konversi Lat/Lon ke UTM (zona dipilih otomatis)."""
    try:
        utm = Coordinate(lat, lon).to_utm()
    except ValueError as error:
        typer.secho(f"Error: {error}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    typer.echo(f"Zona     : {utm.zone_label} (EPSG:{utm.epsg})")
    typer.echo(f"Easting  : {utm.easting:,.2f} m")
    typer.echo(f"Northing : {utm.northing:,.2f} m")


@app.command("to-dms")            
def to_dms(
    lat: float = typer.Option(..., help="Latitude desimal, mis. -7.7829"),
    lon: float = typer.Option(..., help="Longitude desimal, mis. 110.3671"),
) -> None:
    """Konversi derajat desimal ke derajat-menit-detik."""
    try:
        lat_dms, lon_dms = Coordinate(lat, lon).to_dms()      
    except ValueError as error:
        typer.secho(f"Error: {error}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    typer.echo(f"Latitude  : {lat_dms}")                     
    typer.echo(f"Longitude : {lon_dms}")                      


@app.command("to-latlon")                                    

@app.command("to-latlon")
def to_latlon(
    easting: float = typer.Option(..., help="Easting dalam meter"),
    northing: float = typer.Option(..., help="Northing dalam meter"),
    zone: int = typer.Option(..., min=1, max=60, help="Nomor zona UTM (1–60)"),
    south: bool = typer.Option(False, "--south", help="Pakai flag ini untuk belahan bumi selatan"),
) -> None:
    """Konversi UTM ke Lat/Lon."""
    coordinate = UtmCoordinate(easting, northing, zone, south).to_latlon()
    typer.echo(f"Latitude  : {coordinate.lat:.6f}")
    typer.echo(f"Longitude : {coordinate.lon:.6f}")


@app.command("convert-csv")
def convert_csv(
    input_path: Path = typer.Argument(..., exists=True, dir_okay=False, help="CSV input"),
    output_path: Path = typer.Argument(..., help="CSV output"),
    lat_col: str = typer.Option("lat", help="Nama kolom latitude"),
    lon_col: str = typer.Option("lon", help="Nama kolom longitude"),
) -> None:
    """Tambahkan kolom utm_zone, easting, northing ke setiap baris CSV."""
    with input_path.open(newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    missing = [col for col in (lat_col, lon_col) if col not in fieldnames]
    if missing:
        typer.secho(f"Error: kolom tidak ditemukan: {missing}. Ada: {fieldnames}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    for row in rows:
        utm = Coordinate(float(row[lat_col]), float(row[lon_col])).to_utm()
        row["utm_zone"] = utm.zone_label
        row["easting"] = f"{utm.easting:.2f}"
        row["northing"] = f"{utm.northing:.2f}"

    with output_path.open("w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames + ["utm_zone", "easting", "northing"])
        writer.writeheader()
        writer.writerows(rows)

    typer.secho(f"✓ {len(rows)} titik dikonversi → {output_path}", fg=typer.colors.GREEN)


if __name__ == "__main__":
    app()
