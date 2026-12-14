"""한 달 동안의 중단 기록으로 가용률(Availability)을 계산하는 프로그램."""
from datetime import datetime

# (장애 시작, 장애 끝, 사유) — 실제로는 장애 관리 대장에서 읽어 온다
OUTAGES = [
    ("2026-03-04 02:10:00", "2026-03-04 02:23:00", "추론 서버 OOM 재시작"),
    ("2026-03-11 14:02:00", "2026-03-11 14:09:30", "모델 교체 중 응답 지연"),
    ("2026-03-23 09:41:00", "2026-03-23 09:46:00", "네트워크 스위치 장애"),
]

FMT = "%Y-%m-%d %H:%M:%S"
TARGET = 99.9          # 목표 가용률(%)


def minutes_between(start: str, end: str) -> float:
    """두 시각 문자열 사이의 길이를 분 단위로 돌려준다."""
    s = datetime.strptime(start, FMT)
    e = datetime.strptime(end, FMT)
    return (e - s).total_seconds() / 60.0


def main() -> None:
    total_minutes = 31 * 24 * 60          # 3월은 31일
    down = 0.0

    print("장애 내역")
    print("-" * 52)
    for start, end, reason in OUTAGES:
        m = minutes_between(start, end)
        down += m
        print(f"{start[:16]}  {m:5.1f}분  {reason}")
    print("-" * 52)

    uptime = total_minutes - down
    availability = uptime / total_minutes * 100

    print(f"전체 시간   : {total_minutes:,.0f} 분")
    print(f"중단 시간   : {down:,.1f} 분")
    print(f"가용률      : {availability:.4f} %")

    budget = total_minutes * (100 - TARGET) / 100     # 오류 예산(분)
    print(f"목표 {TARGET}% 의 허용 중단 : {budget:.1f} 분")
    print(f"남은 오류 예산            : {budget - down:.1f} 분")
    print("판정 :", "목표 달성" if availability >= TARGET else "목표 미달")


if __name__ == "__main__":
    main()
