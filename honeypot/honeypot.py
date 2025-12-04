# Minimal honeypot: runs a fake SSH listener and a fake HTTP server, sending logs to backend
import threading, socket, time, requests, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

BACKEND = "http://backend:8000/logs"  # docker-compose service name
LISTEN_SSH_PORT = 22
LISTEN_HTTP_PORT = 80

def log_event(event):
    try:
        requests.post(BACKEND, json=event, timeout=3)
    except Exception as e:
        print("Failed to send log:", e)

def ssh_listener():
    sock = socket.socket()
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("0.0.0.0", LISTEN_SSH_PORT))
    sock.listen(5)
    print(f"[SSH] listening on {LISTEN_SSH_PORT}")
    while True:
        try:
            conn, addr = sock.accept()
            ip = addr[0]
            ts = datetime.datetime.utcnow().isoformat()
            print("[SSH] connection from", ip)
            # send log
            log_event({"ip": ip, "service": "ssh", "timestamp": ts, "banner": "SSH-2.0-OpenSSH_7.9"})
            # fake handshake then close
            try:
                conn.send(b"SSH-2.0-OpenSSH_7.9\n")
            except:
                pass
            conn.close()
        except Exception as e:
            print("ssh_listener error:", e)
            time.sleep(1)

class SimpleHTTPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        ip = self.client_address[0]
        ua = self.headers.get('User-Agent')
        ts = datetime.datetime.utcnow().isoformat()
        event = {"ip": ip, "service": "http", "timestamp": ts, "path": self.path, "user_agent": ua}
        print("[HTTP] GET", ip, self.path, ua)
        log_event(event)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_POST(self):
        ip = self.client_address[0]
        length = int(self.headers.get('Content-Length','0'))
        body = self.rfile.read(length) if length else b''
        ua = self.headers.get('User-Agent')
        ts = datetime.datetime.utcnow().isoformat()
        event = {"ip": ip, "service": "http", "timestamp": ts, "path": self.path, "user_agent": ua, "body": body.decode(errors='replace')}
        print("[HTTP] POST", ip, self.path, ua, len(body))
        log_event(event)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

def http_server():
    server = HTTPServer(('0.0.0.0', LISTEN_HTTP_PORT), SimpleHTTPHandler)
    print(f"[HTTP] serving on {LISTEN_HTTP_PORT}")
    server.serve_forever()

if __name__ == '__main__':
    t1 = threading.Thread(target=ssh_listener, daemon=True)
    t2 = threading.Thread(target=http_server, daemon=True)
    t1.start()
    t2.start()
    print("honeypot started")
    while True:
        time.sleep(1)
