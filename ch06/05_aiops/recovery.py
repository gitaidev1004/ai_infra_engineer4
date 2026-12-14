"""서비스를 다시 띄우고 살아났는지 확인하는 자동 복구 모듈."""
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

MAX_TRY, WAIT_SEC = 2, 5    # 재시작 횟수, 재시작 뒤 기다릴 시간
SERVICES = {
    "ai-api": {"win": "AiOpsApi", "linux": "ai-ops-api", "port": 8000,
               "health": "http://127.0.0.1:8000/health"},
    "nginx": {"win": "nginx", "linux": "nginx", "port": 80, "health": None}, }
def restart_command(name):                # 운영체제에 맞는 재시작 명령을 만든다.
    s = SERVICES[name]
    if sys.platform.startswith("win"):
        return [["sc", "stop", s["win"]], ["sc", "start", s["win"]]]
    return [["systemctl", "restart", s["linux"]]]
def port_alive(port, host="127.0.0.1"):   # 포트에 연결을 시도해 열려 있는지 확인한다.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(1.5)
        return sock.connect_ex((host, port)) == 0
def health_ok(url):                       # 상태 점검 주소가 200 을 돌려주는지 확인한다.
    if not url:
        return None           # 점검 주소가 없으면 판단하지 않는다
    try:
        with urllib.request.urlopen(url, timeout=3) as res:
            return res.status == 200
    except (urllib.error.URLError, OSError):
        return False
def restart(name, dry_run=True):          # 서비스를 재시작한다. dry_run 이면 명령만 보여 준다.
    for cmd in restart_command(name):
        if dry_run:
            print("  [연습] 실행하지 않음 :", " ".join(cmd))
            continue
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if done.returncode != 0:
            return False, done.stderr.strip()[:80]
    return True, "dry-run" if dry_run else "ok"
def recover(name, dry_run=True):          # 확인 → 재시작 → 재확인을 정해진 횟수만큼 되풀이한다.
    spec = SERVICES[name]
    history = []
    for attempt in range(1, MAX_TRY + 1):
        alive = port_alive(spec["port"])
        health = health_ok(spec["health"])
        history.append({"attempt": attempt, "port": alive, "health": health})
        if alive and health is not False:
            return True, history     # 멀쩡하면 건드리지 않는다
        print(f"  {attempt}차 : 포트 {alive} / 점검 {health} → 재시작")
        ok, note = restart(name, dry_run=dry_run)
        history[-1]["restart"] = note
        if not ok or dry_run:
            break
        time.sleep(WAIT_SEC)
    return False, history
if __name__ == "__main__":
    for svc in SERVICES:
        print(f"[{svc}] 복구 절차 시작 (연습 모드)")
        ok, log = recover(svc, dry_run=True)
        print(f"  결과 : {'정상' if ok else '복구 실패'}  {log[-1]}")
