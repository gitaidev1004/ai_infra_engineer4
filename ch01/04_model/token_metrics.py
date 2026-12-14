"""LLM 추론 기록에서 TTFT·TPOT·토큰 처리량(TPS)을 계산하는 프로그램."""

# 추론 서버가 요청마다 남긴 기록
# (요청 번호, 입력 토큰 수, 출력 토큰 수, 첫 토큰까지 걸린 초, 전체 걸린 초)
RECORDS = [
    (1, 312,  180, 0.21, 4.95),
    (2, 1540, 420, 0.86, 12.44),
    (3, 95,   60,  0.11, 1.72),
    (4, 640,  256, 0.38, 7.05),
    (5, 210,  512, 0.17, 13.40),
    (6, 3200, 128, 1.74, 5.46),
]


def main() -> None:
    print(f"{'요청':>4} {'입력':>6} {'출력':>6} {'TTFT':>7} "
          f"{'TPOT':>8} {'출력TPS':>9}")
    print("-" * 46)

    ttfts, tpots, out_tps = [], [], []
    total_in = total_out = total_time = 0

    for rid, n_in, n_out, ttft, total in RECORDS:
        decode_time = total - ttft                 # 출력 생성에 쓴 시간
        tpot = decode_time / n_out                 # 토큰 하나당 시간(초)
        tps = n_out / decode_time                  # 초당 출력 토큰 수

        ttfts.append(ttft)
        tpots.append(tpot)
        out_tps.append(tps)
        total_in += n_in
        total_out += n_out
        total_time += total

        print(f"{rid:>4} {n_in:>6} {n_out:>6} {ttft:>6.2f}s "
              f"{tpot * 1000:>6.1f}ms {tps:>8.1f}")

    print("-" * 46)
    n = len(RECORDS)
    print(f"평균 TTFT        : {sum(ttfts) / n:.2f} 초")
    print(f"평균 TPOT        : {sum(tpots) / n * 1000:.1f} ms/token")
    print(f"평균 출력 TPS    : {sum(out_tps) / n:.1f} token/s")
    print(f"총 처리 토큰     : 입력 {total_in:,} + 출력 {total_out:,} "
          f"= {total_in + total_out:,}")
    print(f"전체 토큰 처리량 : {(total_in + total_out) / total_time:.1f} token/s")

    worst = max(RECORDS, key=lambda r: r[3])
    print(f"TTFT가 가장 나쁜 요청 : {worst[0]}번 "
          f"(입력 {worst[1]:,} 토큰 → {worst[3]:.2f}초)")


if __name__ == "__main__":
    main()
