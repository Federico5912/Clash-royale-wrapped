"""Servidor local para Clash Royale Wrapped.

Consulta la API de Clash Royale con el token de la variable de entorno CR_TOKEN
y devuelve el JSON a la página. El token no se guarda ni se muestra.

Solo acepta dos rutas:
  /v1/players/%23TAG
  /v1/players/%23TAG/battlelog
Además sirve index.html en http://127.0.0.1:8787/
"""
import os
import re
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PUERTO = int(os.environ.get("CR_PUERTO", "8787"))
APIS = ("https://api.clashroyale.com/v1", "https://proxy.royaleapi.dev/v1")
ORIGENES = {
    "https://federico5912.github.io",
    f"http://127.0.0.1:{PUERTO}",
    f"http://localhost:{PUERTO}",
}
HOSTS = {f"127.0.0.1:{PUERTO}", f"localhost:{PUERTO}"}
RUTA = re.compile(r"^/v1/players/%23([0289PYLQGRJCUV]{3,15})(/battlelog)?$")
INDEX = Path(__file__).with_name("index.html")
TOKEN = os.environ.get("CR_TOKEN", "").strip()


def consultar(ruta):
    """Prueba la API oficial; si responde 403 (IP no autorizada), prueba el proxy."""
    ultimo = (502, b'{"reason":"sinConexion"}')
    for base in APIS:
        pedido = urllib.request.Request(
            base + ruta,
            headers={"Authorization": "Bearer " + TOKEN, "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(pedido, timeout=15) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            ultimo = (e.code, e.read())
            if e.code != 403:
                return ultimo
        except (urllib.error.URLError, TimeoutError, OSError):
            continue
    return ultimo


class Manejador(BaseHTTPRequestHandler):
    server_version = "CRWrapped"
    sys_version = ""

    def _cors(self):
        origen = self.headers.get("Origin")
        if origen in ORIGENES:
            self.send_header("Access-Control-Allow-Origin", origen)
            self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Vary", "Origin")

    def _responder(self, codigo, cuerpo, tipo="application/json; charset=utf-8"):
        self.send_response(codigo)
        self._cors()
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _permitido(self):
        # Evita que otros sitios usen el servidor (incluido DNS rebinding).
        if self.headers.get("Host") not in HOSTS:
            return False
        origen = self.headers.get("Origin")
        return origen is None or origen in ORIGENES

    def do_OPTIONS(self):
        if not self._permitido():
            return self._responder(403, b'{"reason":"origenNoPermitido"}')
        self.send_response(204)
        self._cors()
        self.send_header("Access-Control-Allow-Methods", "GET")
        self.send_header("Access-Control-Max-Age", "600")
        self.end_headers()

    def do_GET(self):
        if not self._permitido():
            return self._responder(403, b'{"reason":"origenNoPermitido"}')
        ruta = self.path.split("?", 1)[0]
        if ruta in ("/", "/index.html") and INDEX.is_file():
            return self._responder(200, INDEX.read_bytes(), "text/html; charset=utf-8")
        if RUTA.match(ruta):
            codigo, cuerpo = consultar(ruta[len("/v1"):])
            return self._responder(codigo, cuerpo)
        self._responder(404, b'{"reason":"rutaNoValida"}')


def main():
    if not TOKEN:
        sys.exit("Falta la variable de entorno CR_TOKEN.")
    servidor = ThreadingHTTPServer(("127.0.0.1", PUERTO), Manejador)
    print(f"Servidor en http://127.0.0.1:{PUERTO}/  (Ctrl+C para cerrarlo)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
