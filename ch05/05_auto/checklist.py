"""정기 점검 자동화 — 항목을 목록으로 적어 두고 순서대로 실행한다."""
import json, platform, shutil, socket, sys, time
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent / "checks"

# (주기, 항목 이름, 실행할 함수 이름)
PLAN = [
    ("일간", "디스크 여유", "check_disk"),
    ("일간", "서비스 포트 열림", "check_port"),
    ("일간", "점검 로그 보관", "check_logdir"),
    ("주간", "파이썬 버전", "check_python"),
    ("월간", "호스트 정보 기록", "check_host"),
]

def check_disk():
    """디스크 사용률이 80% 미만인지 본다."""
    total, used, free = shutil.disk_usage("/")
    pct = used / total * 100
    return pct < 80, "사용률 %.1f %% (여유 %.1f GB)" % (pct, free / 1e9)

def check_port(host="127.0.0.1", port=8008):
    """서비스 포트에 접속이 되는지 본다."""
    s = socket.socket()
    s.settimeout(1.5)
    try:
        s.connect((host, port))
        return True, "%s:%d 접속 가능" % (host, port)
    except OSError as e:
        return False, "%s:%d 접속 실패 (%s)" % (host, port, e.strerror)
    finally:
        s.close()

def check_logdir():
    """점검 결과를 쌓을 폴더가 쓸 수 있는 상태인지 본다."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    files = list(LOG_DIR.glob("*.json"))
    return True, "폴더 준비됨, 기존 기록 %d건" % len(files)

def check_python():
    """파이썬이 3.13 이상인지 본다."""
    v = sys.version_info
    ok = (v.major, v.minor) >= (3, 13)
    return ok, "python %d.%d.%d" % (v.major, v.minor, v.micro)

def check_host():
    """서버 이름과 운영체제를 기록으로 남긴다."""
    return True, "%s / %s %s" % (socket.gethostname(),
                                 platform.system(), platform.release())

def run(cycle=None):
    """주기에 맞는 항목만 실행한다. cycle이 None이면 전부 실행한다."""
    here = globals()
    rows = []
    for plan_cycle, name, func in PLAN:
        if cycle and plan_cycle != cycle:
            continue
        start = time.perf_counter()
        try:
            ok, note = here[func]()
        except Exception as e:           # 점검 하나가 실패해도 계속 간다
            ok, note = False, "점검 오류 — %s" % e
        rows.append({"주기": plan_cycle, "항목": name, "정상": ok,
                     "내용": note,
                     "소요ms": round((time.perf_counter() - start) * 1000, 1)})
    return rows

def save(rows):
    """결과를 날짜별 JSON 파일로 남긴다."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    path = LOG_DIR / ("check_%s.json" % time.strftime("%Y%m%d"))
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    return path

def main():
    cycle = sys.argv[1] if len(sys.argv) > 1 else None
    rows = run(cycle)

    print("[정기 점검] %s  대상 %s" % (time.strftime("%Y-%m-%d %H:%M:%S"),
                                 cycle or "전체"))
    print("-" * 62)
    for r in rows:
        print("%-4s %-16s %-4s %6.1fms  %s"
              % (r["주기"], r["항목"], "정상" if r["정상"] else "이상",
                 r["소요ms"], r["내용"]))
    print("-" * 62)

    bad = sum(1 for r in rows if not r["정상"])
    print("점검 %d건 / 이상 %d건 → %s" % (len(rows), bad, save(rows).name))
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
