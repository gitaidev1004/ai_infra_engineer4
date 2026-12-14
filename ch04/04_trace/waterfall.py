"""Span 목록을 폭포수(waterfall) 그래프로 그려 병목 구간을 찾는다."""
from trace_model import SPANS, root
WIDTH = 40                                   # 막대를 그릴 칸 수
TOTAL = root.duration                        # 전체 길이 = Root Span의 길이

# 부모-자식 관계를 따라 들여쓰기 깊이를 계산한다
depth = {root.span_id: 0}
for s in SPANS:
    if s.parent_id in depth:
        depth[s.span_id] = depth[s.parent_id] + 1
print("Trace 폭포수 그래프  (전체 %dms, 한 칸 = 약 %.0fms)"
      % (TOTAL, TOTAL / WIDTH))
print("-" * 80)
for s in sorted(SPANS, key=lambda x: (x.start, -x.duration)):
    left = int(s.start * WIDTH / TOTAL)              # 막대가 시작하는 칸
    size = max(1, round(s.duration * WIDTH / TOTAL))  # 막대의 길이
    bar = " " * left + "=" * size
    name = "  " * depth.get(s.span_id, 0) + s.name
    share = s.duration * 100 / TOTAL
    print("%-22s|%-40s| %5dms %5.1f%%"
          % (name[:22], bar[:WIDTH], s.duration, share))
print("-" * 80)

# ── 자기 시간(self time) 계산 — 자식에게 넘긴 시간을 뺀다 ──
child_sum = {}
for s in SPANS:
    if s.parent_id:
        child_sum[s.parent_id] = child_sum.get(s.parent_id, 0) + s.duration
print("\n자기 시간(self time) — 그 구간이 '스스로' 쓴 시간")
rank = []
for s in SPANS:
    self_ms = s.duration - child_sum.get(s.span_id, 0)
    rank.append((max(0, self_ms), s.name))
for self_ms, name in sorted(rank, reverse=True):
    bar = "#" * int(self_ms * 40 / TOTAL)
    print("  %-20s %5dms %s" % (name, self_ms, bar))
worst = max(rank)
print("\n병목 1순위 :", worst[1], "(%dms, 전체의 %.0f%%)"
      % (worst[0], worst[0] * 100 / TOTAL))
