"""장애 알림을 웹훅으로 보내는 모듈 — 연습 모드를 갖춘다."""
import json
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

WEBHOOK_URL = "http://127.0.0.1:9000/alert"  # 알림 수신 주소
COOLDOWN = timedelta(minutes=10)             # 다시 보내지 않을 시간
SENT_FILE = Path("events/sent.json")
COLOR = {"P1": "danger", "P2": "warning", "P3": "good"}
def should_send(key, now=None):           # 같은 알림이 짧은 시간에 반복되면 보내지 않는다.
    now = now or datetime.now()
    sent = (json.loads(SENT_FILE.read_text(encoding="utf-8"))
            if SENT_FILE.exists() else {})
    last = sent.get(key)
    if last and now - datetime.fromisoformat(last) < COOLDOWN:
        return False
    sent[key] = now.isoformat(timespec="seconds")
    SENT_FILE.parent.mkdir(exist_ok=True)
    SENT_FILE.write_text(json.dumps(sent, ensure_ascii=False,
                                    indent=2), encoding="utf-8")
    return True
def build_message(ev):                    # 메신저가 읽을 수 있는 모양의 사전을 만든다.
    return {"text": f"[{ev['severity']}] {ev['target']} {ev['kind']}",
            "color": COLOR.get(ev["severity"], "good"),
            "fields": [{"시각": ev["occurred_at"]}, {"값": str(ev["value"])},
                       {"내용": ev["message"]}, {"조치": ev["action"]}]}
def send_webhook(ev, dry_run=True):
    """웹훅으로 알림을 보낸다. dry_run 이면 내용만 보여 준다."""
    body = json.dumps(build_message(ev), ensure_ascii=False).encode("utf-8")
    if dry_run:
        print("  [연습] 전송 안 함 →", body.decode("utf-8")[:56], "...")
        return "dry-run"
    req = urllib.request.Request( WEBHOOK_URL, data=body, method="POST",
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as res:
            return f"HTTP {res.status}"
    except (urllib.error.URLError, OSError) as exc:
        return f"실패: {exc}"
if __name__ == "__main__":
    import pandas as pd
    df = pd.read_csv("events/classified.csv")
    worst = df[df["severity"] == "P2"].iloc[0].to_dict()
    key = f"{worst['target']}:{worst['kind']}"
    print("대상 이벤트 :", worst["event_id"])
    print("보낼 차례인가 :", should_send(key))
    print("웹훅 결과 :", send_webhook(worst, dry_run=True))
    print("다시 보낼까 :", should_send(key), "(식은 시간 안)")
