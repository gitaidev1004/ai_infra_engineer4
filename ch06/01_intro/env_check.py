"""AIOps 실습에 필요한 환경이 갖추어졌는지 점검하는 프로그램."""
import importlib
import platform
import sys
NEEDED = ["pandas", "numpy", "sklearn", "matplotlib"]
MIN_PY = (3, 13)

def check_python():                       # 파이썬 판번호가 3.13 이상인지 확인한다.
    ok = sys.version_info >= MIN_PY
    mark = "적합" if ok else "3.13 이상이 필요하다"
    print(f"파이썬 : {platform.python_version()}  ({mark})")
    return ok

def check_libraries():                    # 필요한 라이브러리를 하나씩 불러 보고 판번호를 찍는다.
    ok_all = True
    for name in NEEDED:
        try:
            mod = importlib.import_module(name)
            version = getattr(mod, "__version__", "?")
        except ImportError:        # 설치가 안 되어 있으면 여기로
            version, ok_all = None, False
        mark = "O" if version else "X"
        print(f"  [{mark}] {name:<12} {version or '-'}")
    return ok_all

if __name__ == "__main__":
    print("=" * 46)
    print(" AIOps 실습 환경 점검")
    print("=" * 46)
    print(f"운영체제 : {platform.system()} {platform.release()}")
    py_ok = check_python()
    print("필수 라이브러리 :")
    lib_ok = check_libraries()
    print("=" * 46)
    if py_ok and lib_ok:
        print("점검 결과 : 모두 준비되었다. 6.2절로 넘어가도 된다.")
        sys.exit(0)
    print("점검 결과 : 빠진 항목이 있다. pip install 로 설치한다.")
    sys.exit(1)
