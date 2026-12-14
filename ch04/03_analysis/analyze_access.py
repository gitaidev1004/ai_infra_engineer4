"""접근 로그를 읽어 상태 코드 분포와 느린 요청을 찾아낸다."""
import re
from collections import Counter, defaultdict
from pathlib import Path
LOG = Path("logs/access.log")

# 한 줄에서 필요한 조각만 꺼내는 정규식
PATTERN = re.compile(r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
                     r'"(?P<method>\S+) (?P<route>\S+) [^"]*" '
                     r'(?P<status>\d{3}) (?P<size>\d+) (?P<ms>\d+)$')
status_count = Counter()                 # 상태 코드별 건수
route_fail = Counter()                   # 경로별 실패 건수
by_second = defaultdict(Counter)         # 초 단위 상태 코드 분포
slow = []                                # 느린 요청 모음
for line in LOG.read_text(encoding="utf-8").splitlines():
    m = PATTERN.match(line)
    if not m:                            # 모양이 다른 줄은 건너뛴다
        continue
    g = m.groupdict()
    status, ms = int(g["status"]), int(g["ms"])
    sec = g["ts"].split(":", 1)[1][:8]    # 09:12:41 부분만 떼어 낸다
    status_count[status] += 1
    by_second[sec][status] += 1
    if status >= 500:
        route_fail[g["route"]] += 1
    if ms >= 3000:
        slow.append((sec, g["route"], ms))
total = sum(status_count.values())
print("총 요청 수 :", total)
print("\n[상태 코드 분포]")
for code, n in sorted(status_count.items()):
    print("  %3d  %4d건 (%5.1f%%) %s" % (code, n, n * 100 / total,
                                        "#" * int(n * 40 / total)))
print("\n[실패가 몰린 경로]")
for route, n in route_fail.most_common():
    print("  %-12s %d건" % (route, n))
print("\n[오류가 발생한 시각]")
for sec in sorted(s for s in by_second if by_second[s].get(500)):
    print("  %s  500=%d  200=%d" % (sec, by_second[sec][500], by_second[sec][200]))
print("\n[3초를 넘긴 요청 상위 5건]")
for sec, route, ms in sorted(slow, key=lambda x: -x[2])[:5]:
    print("  %s  %-10s %5dms" % (sec, route, ms))
