"""Entrada WSGI para alojar la aplicación con acceso privado."""

import base64
from email.message import Message
from hmac import compare_digest
from http import HTTPStatus
import os
from urllib.parse import quote

from backend.app import Rutas


class Solicitud(Rutas):
    def __init__(self, environ, start_response):
        self.start_response = start_response
        self.command = environ["REQUEST_METHOD"]
        ruta = quote(environ["PATH_INFO"], encoding="latin-1")
        consulta = environ.get("QUERY_STRING", "")
        self.path = f"{ruta}?{consulta}" if consulta else ruta
        self.rfile = environ["wsgi.input"]
        self.headers = Message()
        for nombre in ("CONTENT_TYPE", "CONTENT_LENGTH", "HTTP_X_CODIGO_COMUNIDAD"):
            if environ.get(nombre):
                self.headers[nombre.removeprefix("HTTP_").replace("_", "-")] = environ[nombre]

    def enviar(self, cuerpo, tipo, estado=200, cabeceras=()):
        estado = HTTPStatus(estado)
        self.start_response(
            f"{estado.value} {estado.phrase}",
            [
                ("Content-Type", f"{tipo}; charset=utf-8"),
                ("Content-Length", str(len(cuerpo))),
                ("Cache-Control", "no-store"),
                *cabeceras,
            ],
        )
        self.cuerpo = cuerpo

    def send_error(self, estado):
        self.enviar_json({"error": HTTPStatus(estado).phrase}, estado)


def application(environ, start_response):
    solicitud = Solicitud(environ, start_response)
    usuario = os.environ.get("APP_USUARIO")
    clave = os.environ.get("APP_CLAVE")
    if not usuario or not clave:
        solicitud.send_error(503)
        return [solicitud.cuerpo]

    credencial = base64.b64encode(f"{usuario}:{clave}".encode("utf-8"))
    esquema, _, recibido = environ.get("HTTP_AUTHORIZATION", "").partition(" ")
    if esquema.lower() != "basic" or not compare_digest(recibido.encode("utf-8"), credencial):
        solicitud.enviar(
            b"Se requiere autenticacion.",
            "text/plain",
            401,
            [("WWW-Authenticate", 'Basic realm="Facatativa", charset="UTF-8"')],
        )
    elif solicitud.command == "GET":
        solicitud.do_GET()
    elif solicitud.command == "POST":
        solicitud.do_POST()
    else:
        solicitud.send_error(405)
    return [solicitud.cuerpo]
