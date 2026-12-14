"""Error Budget 계산기 — 예산을 얼마나 썼고 얼마나 남았는지 알려 준다."""
from datetime import date
# 이번 달 SLO 목표: 성공률 99.9%
SLO_TARGET = 99.9

# 날짜별 (전체 요청 수, 실패한 요청 수) 기록
DAILY = [
    ("12-01", 420_000, 180),
    ("12-02", 435_000, 210),
    ("12-03", 410_000, 1_950),   # 장애 발생일
    ("12-04", 428_000, 260),
    ("12-05", 441_000, 190),
    ("12-06", 305_000, 120),
    ("12-07", 298_000, 110),
]

# 한 달 전체 예상 요청 수 (30일 기준)
MONTH_REQUESTS = 12_000_000


def budget_total(target_pct, requests):
    """목표 성공률에서 허용되는 총 실패 건수."""
    return requests * (1.0 - target_pct / 100.0)


def summarize():
    """지금까지 쓴 예산과 남은 예산을 계산해 돌려준다."""
    total = sum(d[1] for d in DAILY)
    fail = sum(d[2] for d in DAILY)
    allowed = budget_total(SLO_TARGET, MONTH_REQUESTS)

    used_pct = fail / allowed * 100.0
    left = allowed - fail
    sli = (total - fail) / total * 100.0

    return {
        "요청": total, "실패": fail, "실측 SLI": sli,
        "총예산": allowed, "사용": fail, "사용률": used_pct, "잔여": left,
    }


def verdict(used_pct):
    """예산 사용률에 따라 운영 방침을 정한다."""
    if used_pct < 50:
        return "정상 — 새 기능 배포를 계속한다"
    if used_pct < 80:
        return "주의 — 위험한 변경은 미룬다"
    if used_pct < 100:
        return "경고 — 안정화 작업만 허용한다"
    return "소진 — 기능 배포를 멈추고 신뢰성에 집중한다"


def main():
    s = summarize()

    print("[Error Budget 현황]  기준일 %s" % date(2026, 12, 7))
    print("  SLO 목표 성공률 : %.3f %%" % SLO_TARGET)
    print("  한 달 예상 요청 : %12s 건" % format(MONTH_REQUESTS, ","))
    print("  허용 실패 건수  : %12s 건" % format(round(s["총예산"]), ","))
    print("-" * 46)
    print("  누적 요청       : %12s 건" % format(s["요청"], ","))
    print("  누적 실패       : %12s 건" % format(s["실패"], ","))
    print("  실측 SLI        : %12.4f %%" % s["실측 SLI"])
    print("-" * 46)
    print("  예산 사용률     : %12.1f %%" % s["사용률"])
    print("  남은 예산       : %12s 건" % format(round(s["잔여"]), ","))
    print("  판정            : %s" % verdict(s["사용률"]))
    print()

    print("날짜   |     요청 |  실패 | 일 성공률 | 예산 소비")
    print("-" * 52)
    allowed = budget_total(SLO_TARGET, MONTH_REQUESTS)
    for day, req, fail in DAILY:
        ok = (req - fail) / req * 100.0
        print("%-6s | %8s | %5s | %8.3f%% | %7.1f%%"
              % (day, format(req, ","), format(fail, ","),
                 ok, fail / allowed * 100.0))


if __name__ == "__main__":
    main()
