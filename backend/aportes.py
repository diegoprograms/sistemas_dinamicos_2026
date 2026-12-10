"""Recepción y almacenamiento de aportes comunitarios."""

import csv
from contextlib import closing
from datetime import date
from hmac import compare_digest
from io import StringIO
import json
from math import isfinite
import os
from pathlib import Path
import sqlite3

DIRECTORIO_PRIVADO = Path(os.environ.get(
    "APP_DATOS_PRIVADOS",
    Path(__file__).resolve().parents[1] / "subsistemas/produccion/datos/privados",
))
BASE = DIRECTORIO_PRIVADO / "aportes.sqlite3"


def comunidad(servidor):
    configuracion = os.environ.get("CODIGOS_COMUNIDADES")
    if configuracion is None:
        return "Registro local"
    codigos = json.loads(configuracion)
    if not isinstance(codigos, dict) or not codigos or any(
        not isinstance(codigo, str) or len(codigo) < 12 or not codigo.isascii() or not codigo.isalnum() for codigo in codigos.values()
    ) or len(set(codigos.values())) != len(codigos):
        raise ValueError("Configuración de comunidades inválida.")
    recibido = servidor.headers.get("X-Codigo-Comunidad", "").encode()
    return next((nombre for nombre, codigo in codigos.items()
                 if compare_digest(recibido, codigo.encode())), None)


def leer_solicitud(servidor, importar):
    esperado = "text/csv" if importar else "application/json"
    if servidor.headers.get_content_type() != esperado:
        raise ValueError("Formato de solicitud incorrecto.")
    longitud = int(servidor.headers.get("Content-Length", "0"))
    if not 0 < longitud <= 2_000_000:
        raise ValueError("Envía datos de hasta 2 MB.")
    return servidor.rfile.read(longitud).decode("utf-8-sig")


def leer_csv(texto, campos, validar):
    cabecera = texto.splitlines()[0] if texto else ""
    lector = csv.DictReader(StringIO(texto), delimiter=";" if ";" in cabecera else ",", strict=True)
    try:
        if sorted(lector.fieldnames or []) != sorted(campos):
            raise ValueError("Usa las columnas de la plantilla.")
        filas = []
        for fila in lector:
            if None in fila or None in fila.values():
                raise ValueError("Faltan o sobran valores en la fila.")
            filas.append(validar(fila))
    except (csv.Error, ValueError) as error:
        raise ValueError(f"Línea {lector.line_num}: {error}") from error
    if not filas:
        raise ValueError("El archivo no contiene registros.")
    return filas


def validar_movimiento(fila, campos, tipos):
    if not isinstance(fila, dict) or set(fila) != set(campos) or any(
        not isinstance(valor, (str, int, float)) for valor in fila.values()
    ):
        raise ValueError("Completa los campos de la plantilla.")
    datos = {clave: str(valor).strip() for clave, valor in fila.items()}
    for clave in datos.keys() - {"fecha", "cantidad_kg"}:
        if not 1 <= len(datos[clave]) <= 160:
            raise ValueError(f"Completa {clave} con un máximo de 160 caracteres.")
    try:
        fecha = date.fromisoformat(datos["fecha"])
        cantidad = float(datos["cantidad_kg"].replace(",", "."))
        if fecha.isoformat() != datos["fecha"] or not isfinite(cantidad) or cantidad < 0:
            raise ValueError
    except ValueError as error:
        raise ValueError("Usa fecha AAAA-MM-DD y una cantidad en kg no negativa.") from error
    if tipos and datos["tipo"] not in tipos:
        raise ValueError("Tipo de movimiento desconocido.")
    datos["cantidad_kg"] = cantidad
    return datos


def conectar():
    BASE.parent.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(BASE)
    try:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS aportes (
                id INTEGER PRIMARY KEY,
                subsistema TEXT NOT NULL,
                comunidad TEXT NOT NULL,
                datos TEXT NOT NULL,
                UNIQUE (subsistema, comunidad, datos)
            )
        """)
    except sqlite3.Error:
        conexion.close()
        raise
    return conexion


def guardar(subsistema, nombre, filas):
    with closing(conectar()) as conexion, conexion:
        conexion.executemany(
            "INSERT INTO aportes (subsistema, comunidad, datos) VALUES (?, ?, ?) ON CONFLICT DO NOTHING",
            ((subsistema, nombre, json.dumps(fila, sort_keys=True, ensure_ascii=False)) for fila in filas),
        )
        return conexion.total_changes


def consultar(subsistema):
    with closing(conectar()) as conexion:
        filas = conexion.execute(
            "SELECT comunidad, datos FROM aportes WHERE subsistema = ? ORDER BY id DESC",
            (subsistema,),
        )
        return [dict(json.loads(datos), comunidad=nombre) for nombre, datos in filas]


def recibir(servidor, importar, subsistema, campos, validar):
    try:
        nombre = comunidad(servidor)
    except ValueError:
        servidor.enviar_json({"error": "La configuración de comunidades no está disponible."}, 503)
        return
    if nombre is None:
        servidor.enviar_json({"error": "Ingresa un código de comunidad válido."}, 403)
        return
    try:
        texto = leer_solicitud(servidor, importar)
        filas = leer_csv(texto, campos, validar) if importar else [validar(json.loads(texto))]
        agregadas = guardar(subsistema, nombre, filas)
    except UnicodeDecodeError:
        servidor.enviar_json({"error": "El archivo debe estar codificado en UTF-8."}, 400)
    except ValueError as error:
        servidor.enviar_json({"error": str(error)}, 400)
    except (OSError, sqlite3.Error):
        servidor.enviar_json({"error": "No se pudieron guardar los aportes."}, 503)
    else:
        servidor.enviar_json({"agregadas": agregadas, "duplicadas": len(filas) - agregadas}, 201)


def atender(servidor, solicitud, subsistema, campos, tipos):
    ruta = f"/api/{subsistema}/aportes"
    if servidor.command == "GET":
        try:
            servidor.enviar_json({"observaciones": consultar(subsistema)})
        except (OSError, sqlite3.Error):
            servidor.enviar_json({"error": "No se pudieron consultar los aportes."}, 503)
    else:
        recibir(servidor, solicitud.path == ruta + "/importar", subsistema, campos,
                lambda fila: validar_movimiento(fila, campos, tipos))
