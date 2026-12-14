"""수집 주기와 보관 기간으로 필요한 저장 용량을 어림하는 프로그램."""

BYTES_PER_SAMPLE = 2.0          # 압축 후 한 점이 차지하는 대략적인 바이트 수

# (계층 이름, 수집 간격(초), 보관 일수)
TIERS = [
    ("원본(raw)", 15, 15),
    ("1차 축약", 300, 90),
    ("2차 축약", 3600, 395),
]


def samples_per_series(interval_sec: int, days: int) -> int:
    """시계열 하나가 그 기간 동안 쌓는 점의 개수."""
    return int(days * 24 * 3600 / interval_sec)


def human(num_bytes: float) -> str:
    """바이트 수를 사람이 읽기 좋은 단위로 바꾼다."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if num_bytes < 1024:
            return f"{num_bytes:,.1f} {unit}"
        num_bytes /= 1024
    return f"{num_bytes:,.1f} PB"


def main() -> None:
    series = 40_000          # 수집하는 시계열(메트릭 × 라벨 조합) 개수

    print(f"시계열 개수 : {series:,} 개")
    print(f"한 점의 크기 : {BYTES_PER_SAMPLE} 바이트 (압축 후 기준)")
    print("=" * 56)
    print(f"{'계층':<12}{'간격':>8}{'보관':>8}{'점 개수':>14}{'용량':>12}")
    print("-" * 56)

    grand = 0.0
    for name, interval, days in TIERS:
        n = samples_per_series(interval, days)
        size = n * series * BYTES_PER_SAMPLE
        grand += size
        print(f"{name:<12}{interval:>7}s{days:>7}일"
              f"{n * series:>14,}{human(size):>12}")

    print("-" * 56)
    print(f"{'합계':<12}{'':>8}{'':>8}{'':>14}{human(grand):>12}")
    print()
    print("여유분 30%를 더한 실제 준비 용량 :", human(grand * 1.3))


if __name__ == "__main__":
    main()
