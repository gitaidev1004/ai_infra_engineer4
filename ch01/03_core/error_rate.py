"""액세스 로그에서 HTTP 상태코드를 세어 오류율을 집계하는 프로그램."""
from collections import Counter

# 실제 운영에서는 Nginx 액세스 로그 파일을 한 줄씩 읽는다.
LOG_LINES = [
    '10.0.0.11 - POST /v1/chat 200 0.412',
    '10.0.0.12 - POST /v1/chat 200 0.388',
    '10.0.0.11 - POST /v1/chat 500 0.051',
    '10.0.0.15 - GET  /v1/health 200 0.002',
    '10.0.0.12 - POST /v1/chat 429 0.004',
    '10.0.0.18 - POST /v1/embed 200 0.121',
    '10.0.0.11 - POST /v1/chat 200 1.904',
    '10.0.0.13 - POST /v1/chat 503 0.009',
    '10.0.0.14 - GET  /v1/models 404 0.003',
    '10.0.0.12 - POST /v1/chat 200 0.455',
]


def parse(line: str) -> tuple[str, int, float]:
    """로그 한 줄에서 (경로, 상태코드, 처리시간)을 뽑아낸다."""
    parts = line.split()
    path = parts[3]
    status = int(parts[4])
    elapsed = float(parts[5])
    return path, status, elapsed


def main() -> None:
    by_status = Counter()
    by_path_err = Counter()
    by_path_all = Counter()

    for line in LOG_LINES:
        path, status, _ = parse(line)
        by_status[status] += 1
        by_path_all[path] += 1
        if status >= 500:                 # 서버 책임 오류만 센다
            by_path_err[path] += 1

    total = sum(by_status.values())
    server_err = sum(c for s, c in by_status.items() if s >= 500)
    client_err = sum(c for s, c in by_status.items() if 400 <= s < 500)

    print("상태코드별 건수")
    print("-" * 36)
    for status in sorted(by_status):
        print(f"  {status}  :  {by_status[status]:3d} 건")
    print("-" * 36)
    print(f"전체 요청      : {total} 건")
    print(f"5xx 오류율     : {server_err / total * 100:.1f} %  (서비스 책임)")
    print(f"4xx 비율       : {client_err / total * 100:.1f} %  (요청 쪽 문제)")
    print("-" * 36)
    print("경로별 5xx 오류율")
    for path in sorted(by_path_all):
        rate = by_path_err[path] / by_path_all[path] * 100
        print(f"  {path:<12} {rate:5.1f} %   "
              f"({by_path_all[path]}건 중 {by_path_err[path]}건)")


if __name__ == "__main__":
    main()
