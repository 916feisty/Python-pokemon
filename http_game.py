import json
from http.server import BaseHTTPRequestHandler, HTTPServer


HOST = "127.0.0.1"
ARENA_PORT = 8000
RED_PORT = 8001
BLUE_PORT = 8002


class GameHandler(BaseHTTPRequestHandler):
    def reply(self, body, status=200, content_type="text/html; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def reply_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.reply(body, status, "application/json; charset=utf-8")

    def read_json(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1024:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError
            return data
        except (ValueError, UnicodeError) as error:
            raise ValueError("Ожидался JSON-объект размером до 1024 байт.") from error


def serve(port, handler, name):
    try:
        with HTTPServer((HOST, port), handler) as server:
            print(f"{name} — http://{HOST}:{port}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except OSError as error:
        raise SystemExit(f"Ошибка запуска на порту {port}: {error}") from error
