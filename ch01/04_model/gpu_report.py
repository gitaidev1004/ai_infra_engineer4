"""GPU 사용률과 GPU 메모리 기록을 읽어 상태를 판정하는 프로그램."""

# nvidia-smi 로 15초마다 받아 적은 값
# (시각, GPU 번호, 사용률 %, 사용 메모리 MB, 전체 메모리 MB)
SAMPLES = [
    ("09:00:00", 0, 94, 21504, 24576),
    ("09:00:15", 0, 97, 21504, 24576),
    ("09:00:30", 0, 12, 21504, 24576),
    ("09:00:45", 0,  3, 21504, 24576),
    ("09:01:00", 0, 88, 21504, 24576),
    ("09:00:00", 1,  0, 20480, 24576),
    ("09:00:15", 1,  0, 20480, 24576),
    ("09:00:30", 1,  2, 20480, 24576),
    ("09:00:45", 1,  0, 20480, 24576),
    ("09:01:00", 1,  1, 20480, 24576),
]

UTIL_IDLE = 20          # 이 값 밑이면 '놀고 있다'고 본다
MEM_WARN = 80           # 이 값 위면 메모리를 많이 쓰는 것으로 본다


def judge(util: float, mem_pct: float) -> str:
    """사용률과 메모리 점유율을 함께 보고 한 줄로 판정한다."""
    if mem_pct >= MEM_WARN and util >= UTIL_IDLE:
        return "정상 가동 (여유 없음)"
    if mem_pct >= MEM_WARN and util < UTIL_IDLE:
        return "메모리만 점유 — 낭비 의심"
    if mem_pct < MEM_WARN and util < UTIL_IDLE:
        return "유휴 — 서버 상태 점검 필요"
    return "정상 가동"


def main() -> None:
    gpus: dict[int, list[tuple[int, int, int]]] = {}
    for _, gid, util, used, total in SAMPLES:
        gpus.setdefault(gid, []).append((util, used, total))

    for gid in sorted(gpus):
        rows = gpus[gid]
        utils = [r[0] for r in rows]
        used, total = rows[-1][1], rows[-1][2]
        mem_pct = used / total * 100
        avg_util = sum(utils) / len(utils)

        print(f"[GPU {gid}]")
        print(f"  사용률 평균 : {avg_util:5.1f} %   "
              f"(최저 {min(utils)} % / 최고 {max(utils)} %)")
        print(f"  메모리      : {used:,} / {total:,} MB  ({mem_pct:.1f} %)")
        print(f"  판정        : {judge(avg_util, mem_pct)}")
        print()


if __name__ == "__main__":
    main()
