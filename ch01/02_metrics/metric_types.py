"""메트릭의 네 가지 종류를 파이썬으로 직접 흉내 내어 보는 프로그램."""
import random


class Counter:
    """한 방향으로만 늘어나는 계수기. 예) 누적 요청 수"""

    def __init__(self, name: str) -> None:
        self.name = name
        self.value = 0

    def inc(self, n: int = 1) -> None:
        if n < 0:
            raise ValueError("Counter는 줄어들 수 없습니다")
        self.value += n


class Gauge:
    """올라가고 내려가는 계측기. 예) 현재 메모리 사용량"""

    def __init__(self, name: str) -> None:
        self.name = name
        self.value = 0.0

    def set(self, v: float) -> None:
        self.value = v


class Histogram:
    """구간(bucket)별로 개수를 세는 분포표. 예) 응답시간 분포"""

    def __init__(self, name: str, buckets: list[float]) -> None:
        self.name = name
        self.buckets = sorted(buckets)
        self.counts = [0] * len(self.buckets)
        self.inf = 0            # 마지막 구간보다 큰 값
        self.total = 0.0
        self.n = 0

    def observe(self, v: float) -> None:
        self.total += v
        self.n += 1
        for i, edge in enumerate(self.buckets):
            if v <= edge:
                self.counts[i] += 1
                return
        self.inf += 1


def main() -> None:
    random.seed(7)

    requests = Counter("http_requests_total")
    memory = Gauge("process_memory_bytes")
    latency = Histogram("http_latency_seconds", [0.1, 0.25, 0.5, 1.0, 2.5])

    for _ in range(500):
        requests.inc()
        latency.observe(random.uniform(0.05, 1.8))
        memory.set(random.uniform(380, 520))

    print(f"[Counter]   {requests.name} = {requests.value}")
    print(f"[Gauge]     {memory.name} = {memory.value:.1f} MB")
    print(f"[Histogram] {latency.name}")
    for edge, cnt in zip(latency.buckets, latency.counts):
        bar = "#" * (cnt // 4)
        print(f"   <= {edge:4.2f}s : {cnt:4d}  {bar}")
    print(f"   >  2.50s : {latency.inf:4d}")
    print(f"   평균      : {latency.total / latency.n:.3f}s  (관측 {latency.n}건)")


if __name__ == "__main__":
    main()
