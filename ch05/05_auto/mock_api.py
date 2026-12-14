"""실습용 가짜 AI 서비스 — /health 와 /metrics 두 주소만 응답한다."""
import json, random
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8008

class Handler(BaseHTTPRequestHandler):

    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok", "model": "loaded"})
        elif self.path == "/metrics":
            self._send(200, {
                "requests_total": random.randint(400_000, 450_000),
                "errors_total": random.randint(150, 260),
                "p95_latency_ms": round(random.uniform(380, 980), 1),
                "gpu_util_pct": round(random.uniform(45, 92), 1),
            })
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        pass                      # 점검 때마다 찍히는 줄을 끈다

if __name__ == "__main__":
    print("가짜 AI 서비스 시작 — http://127.0.0.1:%d/health" % PORT)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
