"""장애 이력 관리 — 파이썬에 기본으로 들어 있는 sqlite3에 기록한다."""
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "incidents.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS incidents (
    id          TEXT PRIMARY KEY,   -- INC-2026-1203-01 형식
    severity    TEXT NOT NULL,      -- S1 ~ S4
    title       TEXT NOT NULL,
    detected_at TEXT NOT NULL,      -- 탐지 시각
    resolved_at TEXT,               -- 복구 시각 (진행 중이면 비어 있다)
    cause       TEXT,               -- 근본 원인
    action      TEXT,               -- 재발 방지 조치
    budget_used INTEGER DEFAULT 0   -- 이 장애가 태운 오류 예산(건)
);
"""

SAMPLE = [
    ("INC-2026-1203-01", "S1", "추론 API 전면 실패",
     "2026-12-03 14:12", "2026-12-03 14:41",
     "모델 적재 중 GPU 메모리 부족", "적재 전 여유 공간 검사 추가", 1950),
    ("INC-2026-1209-01", "S3", "p95 응답 시간 2초 초과",
     "2026-12-09 09:40", "2026-12-09 11:05",
     "배치 작업과 추론이 같은 노드에서 경쟁", "배치를 전용 노드로 분리", 180),
    ("INC-2026-1216-01", "S2", "로그 디스크 가득 차 기록 실패",
     "2026-12-16 02:05", "2026-12-16 02:38",
     "로그 회전 설정 누락", "logrotate 설정 추가, 경고선 75%", 620),
    ("INC-2026-1221-01", "S4", "지표 수집기 1시간 중단",
     "2026-12-21 21:10", "2026-12-21 22:12",
     "수집기 프로세스 메모리 누수", "주간 재시작 예약 등록", 0),
]

def connect():
    """데이터베이스에 연결하고 표가 없으면 만든다."""
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    return conn

def add(conn, row):
    """장애 한 건을 넣는다. 같은 번호가 있으면 덮어쓴다."""
    conn.execute("INSERT OR REPLACE INTO incidents VALUES (?,?,?,?,?,?,?,?)",
                 row)
    conn.commit()

def minutes_between(a, b):
    """두 시각 글자 사이의 분 차이를 구한다."""
    if not a or not b:
        return None
    fmt = "%Y-%m-%d %H:%M"
    return int((datetime.strptime(b, fmt) - datetime.strptime(a, fmt))
               .total_seconds() // 60)

def listing(conn):
    """이력을 심각도 순, 발생 순으로 뽑는다."""
    return conn.execute(
        "SELECT id, severity, title, detected_at, resolved_at, budget_used"
        "  FROM incidents ORDER BY severity, detected_at").fetchall()

def stats(conn):
    """등급별 건수와 평균 복구 시간(MTTR)을 계산한다."""
    out = {}
    for sev, det, res in conn.execute(
            "SELECT severity, detected_at, resolved_at FROM incidents"):
        box = out.setdefault(sev, {"건수": 0, "분합계": 0, "복구건수": 0})
        box["건수"] += 1
        m = minutes_between(det, res)
        if m is not None:
            box["분합계"] += m
            box["복구건수"] += 1
    for sev, box in out.items():
        box["MTTR"] = (box["분합계"] / box["복구건수"]
                       if box["복구건수"] else 0)
    return dict(sorted(out.items()))

def main():
    conn = connect()
    for row in SAMPLE:
        add(conn, row)

    print("[장애 이력]  모두 %d건" % len(listing(conn)))
    print("-" * 68)
    print("번호                등급  복구(분)  예산(건)  제목")
    for iid, sev, title, det, res, used in listing(conn):
        m = minutes_between(det, res)
        print("%-18s %-4s %7s %9s  %s"
              % (iid, sev, "진행중" if m is None else m, used, title))

    print()
    print("[등급별 통계]")
    print("등급  건수   평균 복구 시간(MTTR)")
    print("-" * 36)
    for sev, box in stats(conn).items():
        print("%-4s %4d건  %12.1f 분" % (sev, box["건수"], box["MTTR"]))

    total = sum(r[5] for r in listing(conn))
    print()
    print("이번 달 장애로 태운 오류 예산 : %s 건" % format(total, ","))
    conn.close()

if __name__ == "__main__":
    main()
