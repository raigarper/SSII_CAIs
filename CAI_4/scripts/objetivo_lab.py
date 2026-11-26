"""Objetivo de laboratorio local para la demo de Nmap (solo escucha en 127.0.0.1).
Levanta servicios de prueba con banners reconocibles: FTP(2121), SSH-fake(2222), HTTP(8080)."""
import socketserver, threading, http.server, sys

class Ftp(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.sendall(b"220 ProFTPD 1.3.3c Server (lab ST-2)\r\n")
        try: self.request.recv(1024)
        except Exception: pass

class Ssh(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.sendall(b"SSH-2.0-OpenSSH_5.3 lab-ST2\r\n")
        try: self.request.recv(1024)
        except Exception: pass

class Http(http.server.SimpleHTTPRequestHandler):
    server_version = "Apache/2.2.8 (Lab)"
    def log_message(self, *a): pass

def serve(srv):
    threading.Thread(target=srv.serve_forever, daemon=True).start()

socketserver.TCPServer.allow_reuse_address = True
serve(socketserver.ThreadingTCPServer(("127.0.0.1", 2121), Ftp))
serve(socketserver.ThreadingTCPServer(("127.0.0.1", 2222), Ssh))
serve(http.server.ThreadingHTTPServer(("127.0.0.1", 8080), Http))
print("Objetivo listo: 2121/ftp 2222/ssh 8080/http. Ctrl+C para parar.", flush=True)
threading.Event().wait()
