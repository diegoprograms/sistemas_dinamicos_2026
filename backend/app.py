"""Servidor local del sistema hídrico-alimentario."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import urlsplit

from subsistemas.consumo import api as consumo
from subsistemas.intercambio_perdidas import api as intercambio
from subsistemas.produccion import api as produccion

FRONTEND = Path(__file__).resolve().parents[1] / "frontend"
PAGINAS = {
    "/": produccion.PAGINA,
    "/produccion": produccion.PAGINA,
    "/produccion/": produccion.PAGINA,
    "/consumo": FRONTEND / "aportes.html",
    "/intercambio-perdidas": FRONTEND / "aportes.html",
}
ARCHIVOS = {
    "/aportes.js": (FRONTEND / "aportes.js", "text/javascript"),
    "/estilos.css": (FRONTEND / "estilos.css", "text/css"),
    **produccion.ARCHIVOS,
}
RUTAS_APORTES = {
    "/api/consumo/aportes": consumo.aportes,
    "/api/intercambio-perdidas/aportes": intercambio.aportes,
}
RUTAS_GET = {**produccion.RUTAS_GET, **RUTAS_APORTES}
RUTAS_POST = {
    **produccion.RUTAS_POST,
    **RUTAS_APORTES,
    **{ruta + "/importar": atender for ruta, atender in RUTAS_APORTES.items()},
}


class Rutas:
    def enviar_json(self, datos, estado=200):
        self.enviar(json.dumps(datos, ensure_ascii=False).encode(), "application/json", estado)

    def do_GET(self):
        solicitud = urlsplit(self.path)
        ruta = solicitud.path
        if ruta in PAGINAS:
            pagina = PAGINAS[ruta].read_text(encoding="utf-8")
            navegacion = (FRONTEND / "navegacion.html").read_text(encoding="utf-8")
            pagina = pagina.replace("<!-- navegacion-general -->", navegacion)
            self.enviar(pagina.encode("utf-8"), "text/html")
        elif ruta in ARCHIVOS:
            archivo, tipo = ARCHIVOS[ruta]
            self.enviar(archivo.read_bytes(), tipo)
        elif ruta in RUTAS_GET:
            RUTAS_GET[ruta](self, solicitud)
        else:
            self.send_error(404)

    def do_POST(self):
        solicitud = urlsplit(self.path)
        atender = RUTAS_POST.get(solicitud.path)
        if atender is None:
            self.send_error(404)
        else:
            atender(self, solicitud)


class Aplicacion(Rutas, BaseHTTPRequestHandler):
    def enviar(self, cuerpo, tipo, estado=200):
        self.send_response(estado)
        self.send_header("Content-Type", f"{tipo}; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(cuerpo)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--puerto", type=int, default=8000, help="Puerto del servidor local.")
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.puerto), Aplicacion) as servidor:
        print(f"App disponible en http://127.0.0.1:{servidor.server_port}/produccion", flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
