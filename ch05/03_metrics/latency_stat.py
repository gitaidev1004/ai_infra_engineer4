"""응답 시간 기록에서 평균과 백분위수를 계산해 비교하는 프로그램."""
import random

# 실제 측정값 대신 비슷한 모양의 값을 만들어 쓴다.
# AI 추론은 '대부분 빠르고 일부가 아주 느린' 모양이 나온다.
random.seed(42)


def make_samples(n=2000):
    """응답 시간(밀리초) 표본을 n개 만든다."""
    out = []
    for _ in range(n):
        if random.random() < 0.93:
            out.append(random.uniform(180, 520))      # 평범한 요청
        elif random.random() < 0.8:
            out.append(random.uniform(520, 1_500))    # 조금 느린 요청
        else:
            out.append(random.uniform(1_500, 9_000))  # 아주 느린 요청
    return out


def percentile(values, p):
    """정렬한 값에서 p번째 백분위수를 찾는다. p는 0~100."""
    s = sorted(values)
    if not s:
        return 0.0
    idx = (len(s) - 1) * p / 100.0
    low = int(idx)                       # 아래쪽 자리
    high = min(low + 1, len(s) - 1)      # 위쪽 자리
    frac = idx - low                     # 두 값 사이 비율
    return s[low] * (1 - frac) + s[high] * frac


def slo_ok(values, limit_ms, target_pct):
    """limit_ms 안에 끝난 요청 비율이 target_pct 이상인지 판정한다."""
    fast = sum(1 for v in values if v <= limit_ms)
    ratio = fast / len(values) * 100.0
    return ratio, ratio >= target_pct


def main():
    data = make_samples()

    print("표본 수 : %d 건" % len(data))
    print("-" * 40)
    print("평균      : %8.1f ms" % (sum(data) / len(data)))
    for p in (50, 90, 95, 99, 99.9):
        print("p%-7s : %8.1f ms" % (p, percentile(data, p)))
    print("최대      : %8.1f ms" % max(data))
    print("-" * 40)

    # 지연 SLO: 1초 안에 끝난 요청이 95% 이상이어야 한다
    ratio, ok = slo_ok(data, 1_000, 95.0)
    print("1초 이내 비율 : %.2f %%  (목표 95.00 %%)" % ratio)
    print("판정          : %s" % ("충족" if ok else "미달"))


if __name__ == "__main__":
    main()
