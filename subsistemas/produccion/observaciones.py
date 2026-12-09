"""Registro persistente de mediciones de campo."""

import csv
from datetime import date
from io import StringIO
from math import isfinite
import sqlite3
from contextlib import closing

CAMPOS = (
    "cultivo", "fecha", "lote", "tipo", "dia_desde_siembra",
    "area_m2", "masa_seca_g", "fuente",
)
TIPOS = {"biomasa", "cosecha"}


def validar(fila, cultivos):
    if not isinstance(fila, dict) or set(fila) != set(CAMPOS):
        raise ValueError("La observación debe incluir todas las columnas de la plantilla.")
    datos = {campo: str(fila[campo]).strip() for campo in CAMPOS}
    if datos["cultivo"] not in cultivos:
        raise ValueError("El código del cultivo no está en el catálogo.")
    if datos["tipo"] not in TIPOS:
        raise ValueError("El tipo debe ser biomasa o cosecha.")
    if any(not 1 <= len(datos[campo]) <= 160 for campo in ("lote", "fuente")):
        raise ValueError("Indica el lote o muestra y la fuente (hasta 160 caracteres cada uno).")
    try:
        fecha = date.fromisoformat(datos["fecha"])
        if fecha.isoformat() != datos["fecha"]:
            raise ValueError
        dia = int(datos["dia_desde_siembra"])
        area = float(datos["area_m2"].replace(",", "."))
        masa = float(datos["masa_seca_g"].replace(",", "."))
    except ValueError as error:
        raise ValueError("Usa fecha AAAA-MM-DD, días enteros y valores numéricos para área y masa.") from error
    if not 0 <= dia <= 3660 or not isfinite(area) or area <= 0 or not isfinite(masa) or masa < 0:
        raise ValueError("Se requieren de 0 a 3660 días, área positiva y masa seca no negativa.")
    if not isfinite(masa / area):
        raise ValueError("La relación entre masa y área está fuera del rango numérico.")
    datos.update(dia_desde_siembra=dia, area_m2=area, masa_seca_g=masa)
    return datos


def leer_csv(texto, cultivos):
    primera_linea = texto.splitlines()[0] if texto else ""
    delimitador = ";" if ";" in primera_linea else ","
    lector = csv.DictReader(StringIO(texto, newline=""), delimiter=delimitador, strict=True)
    filas = []
    try:
        if lector.fieldnames is None or sorted(lector.fieldnames) != sorted(CAMPOS):
            raise ValueError("El CSV debe tener las columnas de la plantilla.")
        for fila in lector:
            if None in fila or None in fila.values():
                raise ValueError("Faltan o sobran valores en la fila.")
            filas.append(validar(fila, cultivos))
    except (ValueError, csv.Error) as error:
        raise ValueError(f"Línea {lector.line_num}: {error}") from error
    if not filas:
        raise ValueError("El archivo no contiene observaciones.")
    return filas


def conectar(ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(ruta)
    conexion.row_factory = sqlite3.Row
    try:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS observaciones (
                id INTEGER PRIMARY KEY,
                cultivo TEXT NOT NULL,
                fecha TEXT NOT NULL,
                lote TEXT NOT NULL,
                tipo TEXT NOT NULL,
                dia_desde_siembra INTEGER NOT NULL,
                area_m2 REAL NOT NULL,
                masa_seca_g REAL NOT NULL,
                fuente TEXT NOT NULL,
                UNIQUE (cultivo, fecha, lote, tipo, dia_desde_siembra, area_m2, masa_seca_g, fuente)
            )
        """)
    except sqlite3.Error:
        conexion.close()
        raise
    return conexion


def guardar(ruta, filas):
    with closing(conectar(ruta)) as conexion, conexion:
        conexion.executemany("""
            INSERT INTO observaciones
                (cultivo, fecha, lote, tipo, dia_desde_siembra, area_m2, masa_seca_g, fuente)
            VALUES
                (:cultivo, :fecha, :lote, :tipo, :dia_desde_siembra, :area_m2, :masa_seca_g, :fuente)
            ON CONFLICT DO NOTHING
        """, filas)
        return conexion.total_changes


def consultar(ruta):
    with closing(conectar(ruta)) as conexion:
        filas = conexion.execute("SELECT * FROM observaciones ORDER BY fecha DESC, id DESC")
        return [dict(fila) for fila in filas]
