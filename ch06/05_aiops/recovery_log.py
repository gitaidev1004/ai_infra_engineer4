"""자동 복구 결과를 기록하고 하루치 보고서를 만드는 모듈."""
import csv
from datetime import datetime
from pathlib import Path
import pandas as pd

CSV_PATH = Path("events/recovery_log.csv")
HEADER = ["recorded_at", "event_id", "severity", "target", "kind",
          "attempts", "result", "duration_sec", "note"]
def record(event, attempts, result, duration, note=""):
    """복구 한 건의 결과를 CSV 한 줄로 남긴다."""
    CSV_PATH.parent.mkdir(exist_ok=True)
    is_new = not CSV_PATH.exists()
    row = {"recorded_at": datetime.now().isoformat(timespec="seconds"),
           "event_id": event["event_id"], "severity": event["severity"],
           "target": event["target"], "kind": event["kind"],
           "attempts": attempts, "result": result,
           "duration_sec": round(duration, 1), "note": note}
    with CSV_PATH.open("a", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=HEADER)
        if is_new:
            writer.writeheader()
        writer.writerow(row)
    return row
def daily_report(day=None):               # 하루치 기록을 읽어 요약 보고서 글자판을 만든다.
    day = day or datetime.now().strftime("%Y-%m-%d")
    df = pd.read_csv(CSV_PATH, parse_dates=["recorded_at"])
    ok = int((df["result"] == "recovered").sum())
    done = df.loc[df["result"] == "recovered", "duration_sec"]
    mttr = done.mean() if len(done) else 0.0  # 빈 자료 평균은 NaN
    lines = ["=" * 50, f" AIOps 자동 복구 일일 보고서  ({day})", "=" * 50,
             f" 복구 시도      : {len(df)}건",
             f" 복구 성공      : {ok}건 ({ok / len(df) * 100:.1f}%)",
             f" 평균 복구 시간 : {mttr:.1f}초", "-" * 50]
    for sev, cnt in df["severity"].value_counts().sort_index().items():
        good = int(((df["severity"] == sev)
                    & (df["result"] == "recovered")).sum())
        lines.append(f"   {sev} : 시도 {cnt}건 / 성공 {good}건")
    lines.append("=" * 50)
    return "\n".join(lines)
if __name__ == "__main__":
    samples = [ ({"event_id": "metric-20260401070000-cpu_high",
          "severity": "P2", "target": "ai-app-01",
          "kind": "cpu_high"}, 1, "recovered", 12.4, "작업자 재시작"),
        ({"event_id": "log-20260401132100-app_error",
          "severity": "P1", "target": "/api/predict",
          "kind": "app_error"}, 2, "recovered", 31.8, "DB 재연결"),
        ({"event_id": "metric-20260401193900-cpu_high",
          "severity": "P2", "target": "ai-app-01",
          "kind": "cpu_high"}, 2, "failed", 45.0, "담당자 인계"), ]
    for ev, att, res, dur, note in samples:
        print("기록 :", record(ev, att, res, dur, note)["event_id"])
    report = daily_report("2026-04-01")
    print("\n" + report)
    Path("events/daily_report.txt").write_text(report, encoding="utf-8")
