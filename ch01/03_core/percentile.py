"""응답시간 목록에서 평균과 백분위수(p50·p95·p99)를 구하는 프로그램."""
import random


def percentile(values: list[float], p: float) -> float:
    """정렬된 값 중 p 퍼센트 위치의 값을 돌려준다. p는 0~100."""
    if not values:
        raise ValueError("값이 하나도 없습니다")

    data = sorted(values)
    rank = (len(data) - 1) * (p / 100.0)      # 0부터 시작하는 위치
    low = int(rank)                            # 바로 아래 칸
    high = min(low + 1, len(data) - 1)         # 바로 위 칸
    weight = rank - low                        # 두 칸 사이의 비율

    return data[low] * (1 - weight) + data[high] * weight


def make_sample(n: int = 1000) -> list[float]:
    """실제 서비스와 비슷한 모양의 응답시간을 만들어 낸다(단위: 초)."""
    random.seed(42)                            # 매번 같은 결과가 나오게 고정
    out = []
    for _ in range(n):
        if random.random() < 0.97:
            out.append(random.uniform(0.08, 0.55))     # 평소 요청
        else:
            out.append(random.uniform(1.2, 6.0))       # 가끔 아주 느린 요청
    return out


def main() -> None:
    samples = make_sample()
    avg = sum(samples) / len(samples)

    print("표본 개수 :", len(samples), "건")
    print("-" * 34)
    print(f"평균      : {avg:6.3f} 초")
    for p in (50, 90, 95, 99, 99.9):
        print(f"p{p:<6}   : {percentile(samples, p):6.3f} 초")
    print("-" * 34)

    slow = [v for v in samples if v > 1.0]
    rate = len(slow) / len(samples) * 100
    print(f"1초를 넘긴 요청 : {len(slow)}건 ({rate:.1f}%)")
    print(f"가장 느린 요청  : {max(samples):.3f} 초")


if __name__ == "__main__":
    main()
