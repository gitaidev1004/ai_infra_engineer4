"""커널 로그에서 GPU 장애 신호(Xid·OOM·버스 이탈)만 골라 해설을 붙인다."""
import re
from pathlib import Path
LOG = Path("logs/kernel.log")

# Xid 번호별 뜻풀이 — 운영에서 자주 만나는 것만 추렸다
XID_MEANING = {
    13: "그래픽 엔진 예외 (잘못된 메모리 접근)",
    31: "GPU 메모리 페이지 오류 (주소 범위 벗어남)",
    43: "채널 중단 (실행 중이던 작업이 끊김)",
    48: "이중 비트 ECC 오류 (메모리 칩 손상)",
    63: "행 리매핑 실패 (불량 구역 대체 실패)",
    74: "NVLink 오류 (GPU 사이 연결 문제)",
    79: "GPU 버스 이탈 (전원·장착 문제)",
}
XID = re.compile(r"Xid \(PCI:(?P<bus>[0-9a-fA-F:.]+)\): (?P<num>\d+)")
found = []
for line in LOG.read_text(encoding="utf-8").splitlines():
    ts = line[:19]
    m = XID.search(line)
    if m:
        num = int(m["num"])
        found.append((ts, "Xid %d" % num, m["bus"],
                      XID_MEANING.get(num, "공식 문서에서 번호 확인 필요")))
    elif "Out of memory" in line:
        found.append((ts, "OOM Kill", "-", "메모리 부족으로 프로세스 강제 종료"))
    elif "fallen off the bus" in line:
        found.append((ts, "Bus Drop", "-", "GPU 무응답 (노드 즉시 격리)"))
print("검사한 줄 수 :", len(LOG.read_text(encoding="utf-8").splitlines()))
print("찾은 장애 신호 :", len(found), "건\n")
print("%-20s %-9s %-12s %s" % ("시각", "종류", "장치", "의미"))
print("-" * 80)
for ts, kind, bus, why in found:
    print("%-20s %-9s %-12s %s" % (ts, kind, bus, why))
grave = [f for f in found if f[1] in ("Xid 48", "Xid 63", "Bus Drop")]
print("\n판정 :", "하드웨어 교체 검토 대상" if grave else "소프트웨어 원인 가능성")
for ts, kind, _, _ in grave:
    print("   - %s %s" % (ts, kind))
