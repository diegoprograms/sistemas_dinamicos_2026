"""Cargar una versión de GitHub conservando el directorio SQLite existente."""

import hashlib
from io import BytesIO
import os
from pathlib import Path, PurePosixPath
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


PRIVADOS = Path("subsistemas/produccion/datos/privados")


def activar(inicio):
    original = inicio / "facatativa"
    paquete = inicio / "facatativa-github.zip"
    if not paquete.is_file():
        return original
    datos = original / PRIVADOS
    for nombre in ("aportes.sqlite3", "observaciones.sqlite3"):
        if not (datos / nombre).is_file():
            raise RuntimeError(f"Falta la base existente: {nombre}")

    contenido = paquete.read_bytes()
    versiones = inicio / ".facatativa-versiones"
    versiones.mkdir(exist_ok=True)
    version = versiones / hashlib.sha256(contenido).hexdigest()
    if version.is_dir():
        return version

    with TemporaryDirectory(dir=versiones) as temporal, ZipFile(BytesIO(contenido)) as zip_app:
        for nombre in zip_app.namelist():
            ruta = PurePosixPath(nombre)
            if ruta.is_absolute() or ".." in ruta.parts or "privados" in ruta.parts:
                raise ValueError(f"Ruta excluida del despliegue: {nombre}")
        destino = Path(temporal) / "app"
        zip_app.extractall(destino)
        if not (destino / "backend/wsgi.py").is_file():
            raise ValueError("El paquete no contiene la entrada WSGI.")
        try:
            destino.rename(version)
        except OSError:
            if not version.is_dir():
                raise

    # Mantener la versión nueva y la anterior para acotar el uso de disco.
    anteriores = sorted(
        (ruta for ruta in versiones.iterdir() if ruta != version and len(ruta.name) == 64
         and ruta.is_dir() and not ruta.is_symlink()),
        key=lambda ruta: ruta.stat().st_mtime,
        reverse=True,
    )
    for ruta in anteriores[1:]:
        shutil.rmtree(ruta)
    return version


def cargar():
    inicio = Path.home()
    os.environ["APP_DATOS_PRIVADOS"] = str(inicio / "facatativa" / PRIVADOS)
    sys.path.insert(0, str(activar(inicio)))
    from backend.wsgi import application
    return application
