"""Grafana 알림을 받아 처리하는 Webhook 수신 서버."""
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, Request

app = FastAPI(title="grafana-alert-hook")
LOG_PATH = Path("/data/alerts.log")
MARK = {"critical": "[긴급]", "warning": "[주의]", "info": "[참고]"}


def _line(alert: dict) -> str:
    """알림 하나를 한 줄 문자열로 만든다."""
    labels = alert.get("labels", {})
    notes = alert.get("annotations", {})
    mark = MARK.get(labels.get("severity", "info"), "[참고]")
    values = alert.get("values") or {}
    vt = ", ".join(f"{k}={v}" for k, v in values.items())
    return (f'{mark} [{alert.get("status", "?").upper()}] '
            f'{labels.get("alertname", "이름 없음")} | '
            f'서버={labels.get("instance", "-")} | '
            f'{notes.get("summary", "")} | 값({vt})')


@app.post("/alert")
async def receive_alert(request: Request):
    """Grafana 가 호출하는 주소."""
    body = await request.json()
    alerts = body.get("alerts", [])
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = []
    for alert in alerts:                 # 여러 개가 한꺼번에 온다
        text = _line(alert)
        print(f"{now}  {text}", flush=True)
        lines.append(f"{now}  {text}")
        if alert.get("labels", {}).get("severity") == "critical":
            print("   → 긴급: 당직자 호출 절차 시작", flush=True)

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return {"received": len(alerts)}
