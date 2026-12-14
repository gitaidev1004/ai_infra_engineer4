"""실습용 가짜 알림 수신 서버 — 슬랙 대신 내 컴퓨터가 알림을 받는다."""
import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 9009

class Handler(BaseHTTPRequestHandler):

    def do_POST(self):
        size = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(size).decode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok":true}')

        print("=" * 52)
        print("[알림 도착] %s" % time.strftime("%H:%M:%S"))
        try:
            data = json.loads(raw)
            print("  채널 : %s" % data.get("channel", "-"))
            print("  제목 : %s" % data.get("title", "-"))
            for line in data.get("lines", []):
                print("       %s" % line)
        except json.JSONDecodeError:
            print("  (JSON 아님) %s" % raw[:200])

    def log_message(self, fmt, *args):
        pass

if __name__ == "__main__":
    print("가짜 알림 수신 서버 시작 — http://127.0.0.1:%d/hook" % PORT)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
