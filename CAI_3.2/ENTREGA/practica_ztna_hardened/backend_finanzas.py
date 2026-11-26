from http.server import BaseHTTPRequestHandler, HTTPServer
import hmac
import json
import os
import sys

# [FIX-BE-1] El backend solo acepta peticiones que traigan el secreto que inyecta el gateway.
# Sin firewall, esto garantiza que saltarse el gateway (puerto 8002 directo) no sirve.
TOKEN = os.environ.get("GATEWAY_TOKEN", "")

class FinanzasHandler(BaseHTTPRequestHandler):
    server_version = "ztna-backend"   # [FIX-BE-3] sin version de Python/BaseHTTP en la cabecera
    sys_version = ""

    def _gateway_valido(self):
        recibido = self.headers.get("X-Gateway-Token", "")
        return bool(TOKEN) and hmac.compare_digest(recibido.encode(), TOKEN.encode())

    def do_GET(self):
        if not self._gateway_valido():
            # No se confia en X-Client-DN si la peticion no viene autenticada por el gateway
            self.send_response(403)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Acceso directo no permitido: use el gateway ZTNA"}).encode())
            return
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        data = {
            "servicio": "Estado Financiero (CONFIDENCIAL)",
            "datos": "Balance Q4: +4.2M EUR",
            "usuario_detectado_por_proxy": self.headers.get("X-Client-DN", "Ninguno")
        }
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def log_message(self, format, *args):
        # [FIX-BE-2] Log de auditoria (antes estaba anulado): origen, identidad, peticion y resultado
        sys.stdout.write("%s gateway_ok=%s dn=\"%s\" serial=%s %s\n" % (
            self.address_string(), self._gateway_valido(), self.headers.get("X-Client-DN", "-"),
            self.headers.get("X-Client-Serial", "-"), format % args))
        sys.stdout.flush()

if __name__ == '__main__':
    # [FIX-BE-1] Solo loopback: antes 0.0.0.0 (accesible desde cualquier interfaz)
    server = HTTPServer(('127.0.0.1', 8002), FinanzasHandler)
    print("\nMicroservicio Finanzas escuchando en 127.0.0.1:8002...", flush=True)
    server.serve_forever()
