"""가용성을 '시간 기준'과 '요청 기준' 두 가지로 계산해 비교한다."""
PERIOD_MIN = 30 * 24 * 60            # 30일을 분으로

# 이번 달에 서비스가 멈춘 구간 (시작, 길이(분), 그 시간대의 분당 요청 수)
OUTAGES = [
    ("12-03 14:12", 29, 290),        # 한낮 — 요청이 많은 시간
    ("12-16 02:05", 33, 35),         # 새벽 — 요청이 적은 시간
    ("12-21 21:10", 62, 120),        # 저녁 — 보통
]

TOTAL_REQUESTS = 12_000_000          # 한 달 전체 요청 수


def time_based():
    """시간 기준 가용성 — 멈춘 분을 전체 분에서 뺀다."""
    down = sum(d for _, d, _ in OUTAGES)
    return (PERIOD_MIN - down) / PERIOD_MIN * 100, down


def request_based():
    """요청 기준 가용성 — 실패한 요청을 전체 요청에서 뺀다."""
    lost = sum(d * rpm for _, d, rpm in OUTAGES)
    return (TOTAL_REQUESTS - lost) / TOTAL_REQUESTS * 100, lost


def main():
    t_pct, down = time_based()
    r_pct, lost = request_based()

    print("기간 : 30일 (%s 분)" % format(PERIOD_MIN, ","))
    print("-" * 50)
    print("[시간 기준]")
    print("  정지 시간    : %d 분" % down)
    print("  가용성       : %.4f %%" % t_pct)
    print()
    print("[요청 기준]")
    print("  실패한 요청  : %s 건" % format(lost, ","))
    print("  가용성       : %.4f %%" % r_pct)
    print("-" * 50)

    for label, pct in (("시간 기준", t_pct), ("요청 기준", r_pct)):
        print("%s SLO 99.9%% → %s" % (label, "달성" if pct >= 99.9 else "미달"))

    print()
    print("[장애별 기여도]")
    print("구간             정지(분)  실패 요청   요청 기준 비중")
    for when, dur, rpm in OUTAGES:
        req = dur * rpm
        print("%-16s %6d %10s %12.3f %%"
              % (when, dur, format(req, ","), req / TOTAL_REQUESTS * 100))


if __name__ == "__main__":
    main()
