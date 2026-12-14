"""알림 전송 — 중요한 것은 '보내는 법'이 아니라 '보내지 않는 법'이다."""
import json, time
import urllib.error, urllib.request
from pathlib import Path

import health_check

HOOK_URL = "http://127.0.0.1:9009/hook"
STATE_FILE = Path(__file__).resolve().parent / "alert_state.json"
REPEAT_MIN = 30                      # 같은 알림은 30분 안에 다시 보내지 않는다

# 항목별 알림 등급과 보낼 채널
ROUTE = {
    "생존(/health)": ("S1", "oncall-urgent"),
    "지표(/metrics)": ("S2", "oncall-urgent"),
    "오류율": ("S2", "oncall-urgent"),
    "p95_latency_ms": ("S3", "ops-daily"),
    "gpu_util_pct": ("S3", "ops-daily"),
    "디스크 사용률": ("S3", "ops-daily"),
}

def load_state():
    """마지막으로 알림을 보낸 시각 기록을 읽는다."""
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}

def save_state(state):
    """기록을 파일에 저장한다."""
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                          encoding="utf-8")

def should_send(state, key):
    """너무 자주 보내는 것을 막는다(알림 억제, suppression)."""
    last = state.get(key)
    if last is None:
        return True
    return (time.time() - last) > REPEAT_MIN * 60

def post(payload):
    """웹훅 주소로 JSON을 보낸다. 표준 라이브러리만 쓴다."""
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        HOOK_URL, data=body, method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=3.0) as res:
            return res.status == 200
    except urllib.error.URLError as e:
        print("  [실패] 알림 전송 불가 — %s" % e.reason)
        return False

def main():
    rows = health_check.run_all()
    bad = [r for r in rows if not r["ok"]]
    state = load_state()

    print("[알림 판정] 점검 %d건 중 이상 %d건" % (len(rows), len(bad)))

    if not bad:
        print("  이상 없음 — 알림을 보내지 않는다")
        return

    sent = 0
    for r in bad:
        level, channel = ROUTE.get(r["name"], ("S4", "ops-daily"))
        if not should_send(state, r["name"]):
            print("  [억제] %s — %d분 안에 이미 보냈다" % (r["name"], REPEAT_MIN))
            continue

        payload = {
            "channel": channel,
            "title": "[%s] %s 이상" % (level, r["name"]),
            "lines": ["측정값 : %s" % r["value"],
                      "판정기준 : %s" % r["note"],
                      "시각 : %s" % time.strftime("%Y-%m-%d %H:%M:%S")],
        }
        if post(payload):
            state[r["name"]] = time.time()
            sent += 1
            print("  [전송] %s → %s (%s)" % (r["name"], channel, level))

    save_state(state)
    print("  전송 %d건, 억제 %d건" % (sent, len(bad) - sent))

if __name__ == "__main__":
    main()
