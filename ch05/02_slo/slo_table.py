"""가용률 목표가 허용하는 '멈출 수 있는 시간'을 계산해 보여 준다."""
# 기간별 전체 분(minute). 한 달은 30일로 계산한다.
PERIODS = [("1일", 24 * 60), ("1주", 7 * 24 * 60),
           ("30일", 30 * 24 * 60), ("90일", 90 * 24 * 60),
           ("1년", 365 * 24 * 60)]

# 흔히 쓰는 가용률 목표. '9의 개수'로 부르기도 한다.
TARGETS = [99.0, 99.5, 99.9, 99.95, 99.99]


def allowed_minutes(target_pct, total_minutes):
    """가용률 목표가 target_pct일 때 허용되는 정지 시간(분)."""
    return total_minutes * (100.0 - target_pct) / 100.0


def pretty(minutes):
    """분 숫자를 사람이 읽기 쉬운 글자로 바꾼다."""
    if minutes < 1:
        return "%.0f초" % (minutes * 60)
    if minutes < 60:
        return "%.1f분" % minutes
    if minutes < 24 * 60:
        return "%.1f시간" % (minutes / 60)
    return "%.1f일" % (minutes / 1440)


def main():
    print("%11s |" % "목표 가용률"
          + " |".join("%8s" % name for name, _ in PERIODS))
    print("-" * 64)

    for target in TARGETS:
        cells = []
        for _, total in PERIODS:
            cells.append("%8s" % pretty(allowed_minutes(target, total)))
        print("%11s |" % ("%.2f%%" % target) + " |".join(cells))

    print()
    print("※ 표의 값은 '그만큼 멈춰도 목표를 지킨다'는 뜻이지")
    print("   '그만큼 멈춰도 된다'는 뜻이 아니다.")


if __name__ == "__main__":
    main()
