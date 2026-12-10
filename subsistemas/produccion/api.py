"""Rutas y servicios HTTP del subsistema de producción."""

from dataclasses import asdict
from datetime import date, datetime, timezone
import json
from math import isfinite
from pathlib import Path
import sqlite3
import tomllib
from urllib.error import URLError
from urllib.parse import parse_qs, quote, urlencode
from urllib.request import Request, urlopen

from backend import aportes
from subsistemas.produccion import observaciones
from subsistemas.produccion.modelo_matematico_produccion import simular_logistico
from subsistemas.produccion.modelo import calcular

DIRECTORIO = Path(__file__).resolve().parent
FRONTEND = DIRECTORIO / "frontend"
DATOS = DIRECTORIO / "datos"
BASE_OBSERVACIONES = aportes.DIRECTORIO_PRIVADO / "observaciones.sqlite3"
CATALOGO = FRONTEND / "cultivos.json"
CULTIVOS = {cultivo["id"]: cultivo for cultivo in json.loads(CATALOGO.read_text(encoding="utf-8"))}
PAGINA = FRONTEND / "index.html"
ARCHIVOS = {
    "/observaciones.js": (FRONTEND / "observaciones.js", "text/javascript"),
    "/cosechas.js": (FRONTEND / "cosechas.js", "text/javascript"),
    "/cultivos.json": (CATALOGO, "application/json"),
    "/produccion.js": (FRONTEND / "produccion.js", "text/javascript"),
    "/produccion/estilos.css": (FRONTEND / "estilos.css", "text/css"),
}


def modelos(consulta=None):
    with (DIRECTORIO / "parametros.toml").open("rb") as archivo:
        parametros = tomllib.load(archivo)
    ejemplo = parametros["ejemplo"]
    entradas_logisticas = ejemplo.copy()
    del entradas_logisticas["rendimiento_t_ha"]
    consulta = consulta or {}
    area = float(consulta.get("area_cosechada_ha", [ejemplo["area_cosechada_ha"]])[0])
    if not isfinite(area) or area < 0:
        raise ValueError("El área cosechada debe ser finita y no negativa.")
    ejemplo["area_cosechada_ha"] = area
    entradas_logisticas["area_cosechada_ha"] = area
    cultivo = consulta.get("cultivo", ["frijol"])[0]
    if cultivo not in CULTIVOS:
        raise ValueError("Cultivo desconocido.")
    configuracion = (
        parametros["logistico"] if cultivo == "frijol"
        else parametros["logistico_cultivos"][cultivo]
    ).copy()
    entradas_logisticas["producto"] = configuracion.pop("producto", ejemplo["producto"])
    biomasa_modelada = configuracion.pop(
        "biomasa_modelada", "Biomasa aérea seca, incluido el grano"
    )
    biomasa_inicial = float(consulta.get(
        "biomasa_inicial_t_ha", [configuracion["biomasa_inicial_t_ha"]]
    )[0])
    dia_inicial = int(consulta.get("dia_inicial", [0])[0])
    dia_cosecha = int(consulta.get("dia_cosecha", [configuracion["dias"]])[0])
    if not 0 <= dia_inicial < dia_cosecha or dia_cosecha - dia_inicial > 3660:
        raise ValueError("La cosecha debe ser posterior a la primera medición, con un intervalo máximo de 3660 días.")
    if not 0 < biomasa_inicial <= configuracion["capacidad_t_ha"]:
        raise ValueError(f"La biomasa inicial debe ser mayor que cero y como máximo {configuracion['capacidad_t_ha']:g} t/ha.")
    opciones = configuracion | {
        "biomasa_inicial_t_ha": biomasa_inicial,
        "dias": dia_cosecha - dia_inicial,
    }
    biomasa, flujo = simular_logistico(**entradas_logisticas, **opciones)
    comparacion = {"referencia": asdict(calcular(**ejemplo))} if cultivo == "frijol" else {}
    return {
        **comparacion,
        "biomasa_modelada": biomasa_modelada,
        "area_cosechada_ha": entradas_logisticas["area_cosechada_ha"],
        "tasa_diaria": opciones["tasa_diaria"],
        "indice_cosecha": opciones["indice_cosecha"],
        "logistico": asdict(flujo),
        "biomasa": biomasa,
        "dia_inicial": dia_inicial,
        "dia_cosecha": dia_cosecha,
        "capacidad_t_ha": configuracion["capacidad_t_ha"],
    }


def buscar_referencias(cultivo="frijol"):
    consulta = urlencode({
        "query.bibliographic": f"{CULTIVOS[cultivo]['especie']} crop yield biomass growth model",
        "filter": f"from-pub-date:{date.today().year - 4}-01-01,type:journal-article",
        "rows": 8,
        "select": "DOI,title,published",
    })
    solicitud = Request(
        f"https://api.crossref.org/works?{consulta}",
        headers={"User-Agent": "SistemasDinamicos2026/1.0", "Accept": "application/json"},
    )
    with urlopen(solicitud, timeout=8) as respuesta:
        articulos = json.load(respuesta)["message"]["items"]
    resultados = []
    for articulo in articulos:
        titulos = articulo.get("title", [])
        fecha = articulo.get("published", {}).get("date-parts", [[]])[0]
        if titulos and "DOI" in articulo:
            resultados.append({
                "titulo": titulos[0],
                "anio": fecha[0] if fecha else None,
                "url": "https://doi.org/" + quote(articulo["DOI"], safe="/"),
            })
    return {"consultado": datetime.now(timezone.utc).isoformat(), "resultados": resultados}


def enviar_modelos(servidor, solicitud):
    try:
        datos = modelos(parse_qs(solicitud.query, keep_blank_values=True))
    except ValueError as error:
        servidor.enviar_json({"error": str(error)}, 400)
    else:
        servidor.enviar_json(datos)


def enviar_cosechas(servidor, _solicitud):
    archivo = DATOS / "eva_facatativa.json"
    servidor.enviar(archivo.read_bytes(), "application/json")


def enviar_observaciones(servidor, _solicitud):
    try:
        filas = aportes.consultar("produccion") + observaciones.consultar(BASE_OBSERVACIONES)
        filas.sort(key=lambda fila: fila["fecha"], reverse=True)
    except (OSError, sqlite3.Error):
        servidor.enviar_json({"error": "No se pudo consultar la base de observaciones."}, 503)
    else:
        servidor.enviar_json({"observaciones": filas})


def enviar_referencias(servidor, solicitud):
    cultivo = parse_qs(solicitud.query).get("cultivo", ["frijol"])[0]
    if cultivo not in CULTIVOS:
        servidor.enviar_json({"error": "Cultivo desconocido."}, 400)
        return
    try:
        datos = buscar_referencias(cultivo)
    except (URLError, OSError, ValueError, KeyError, IndexError):
        servidor.enviar_json({"error": "Crossref no está disponible en este momento."}, 502)
    else:
        servidor.enviar_json(datos)


def guardar_observaciones(servidor, solicitud):
    aportes.recibir(
        servidor, solicitud.path.endswith("/importar"), "produccion",
        observaciones.CAMPOS, lambda fila: observaciones.validar(fila, CULTIVOS),
    )


RUTAS_GET = {
    "/api/produccion": enviar_modelos,
    "/api/produccion/cosechas": enviar_cosechas,
    "/api/produccion/observaciones": enviar_observaciones,
    "/api/produccion/referencias": enviar_referencias,
}
RUTAS_POST = {
    "/api/produccion/observaciones": guardar_observaciones,
    "/api/produccion/observaciones/importar": guardar_observaciones,
}
