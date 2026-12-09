---
title: Virtual Environment
description: >
  Python 가상환경의 구조와 패키지 관리 도구 (uv, conda, mamba)
sitemap: false
---

Python으로 머신러닝과 계산화학 연구를 하다 보면 수많은 환경 관리 도구를 마주하게 된다. 이들은 비슷하지만 패키지 관리 방식과 바이너리의 범위가 서로 다르다. 이 때문에 같은 패키지를 반복적으로 설치하거나 버전이 관리가 안 되는 문제가 발생할 수 있다.

이 글에서 가상환경을 구성하면 생성되는 파일 및 폴더와 두 패키지 생태계(`uv` vs `conda/mamba`)의 구조적 차이, 그리고 화학·AI 연구에서 자주 쓰는 핵심 패키지(`RDKit`, `PySCF`, `pytorch-cuda`, `tblite`, `xtb`, `ORCA`)들의 설치와 관리에 대해 알아보자.

---

## 1. Python 가상환경

가상환경을 이해하려면 먼저 Python이 **실행될 때**와 **`import`할 때** 무슨 일을 하는지 알아야 한다.

### Python이 실행될 때

쉘 터미널에 `python script.py`를 입력하면 다음 순서로 진행된다.

1. `python` 실행 파일 찾기: 쉘은 `$PATH`에 등록된 디렉토리 중 처음 발견한 `python`을 실행한다. `source venv/bin/activate`로 가상환경을 활성화하면 `$PATH` 맨 앞에 `venv/bin` 경로가 추가되어 가상환경 폴더 안의 `python` 인터프리터 (심볼릭 링크)가 실행된다.
2. `sys.prefix` 정하기: `sys.prefix`는 외부 패키지 환경의 루트를 의미하고 `sys.base_prefix`는 인터프리터의 경로를 의미한다. 인터프리터는 자기가 실행된 경로의 같은 폴더나 한 단계 위 폴더에 `pyvenv.cfg` 파일이 있는지 확인하고, 있다면 그 폴더를 `sys.prefix`, 내부의 `home`에 적힌 인터프리터 경로를 `sys.base_prefix`로 지정한다. 따라서 `sys.prefix`와 `sys.base_prefix`가 동일하다면 가상환경이 아니며, 다르다면 가상환경으로 인식한다. 
3. `sys.path` 만들기: `sys.path`는 `import`를 만났을 때 모듈을 찾기 위한 폴더 경로 목록이다. 먼저 표준 라이브러리 경로를 `sys.base_prefix`에서 가져온다. 또한 인터프리터를 실행하면 `site` 모듈이 `sys.prefix` 아래의 `lib/pythonX.Y/site-packages`를 `sys.path` 끝에 추가한다.

### `import`할 때

`import rdkit`을 실행하면 Python은 다음 순서로 모듈을 찾는다.

1. 캐시 확인: 이미 불러온 모듈이 `sys.modules`에 있으면 그것을 그대로 쓴다.
2. `sys.path`를 앞에서부터 탐색: 일반적으로 다음 순서로 되어 있다.
   1. 실행한 스크립트가 있는 폴더 (`python -c`나 대화형 모드에서는 현재 디렉토리 `''`)
   2. 환경 변수 `PYTHONPATH`에 지정한 경로
   3. 표준 라이브러리 (`lib/python3.12`, `lib-dynload`)
   4. `site-packages`
3. 사용: 각 폴더에서 `rdkit/` 패키지 폴더(`__init__.py`), `rdkit.py` 파일, 또는 C/C++로 컴파일된 확장 모듈(`.so`)을 찾고, **가장 먼저 발견한 것**을 불러온다.

3번 때문에 작업 폴더에 `numpy.py`나 `rdkit.py`라는 이름으로 스크립트를 만들면, `site-packages`보다 스크립트 폴더가 먼저 탐색되므로 진짜 패키지 대신 내 파일이 import된다.

### `site-packages`: 외부 패키지가 설치되는 폴더

`site-packages`는 서드파티 패키지가 저장되는 폴더다. `site`는 "이 설치 장소(site)에만 해당한다"는 의미로, Python과 함께 배포되는 표준 라이브러리와 구분하여 각 설치 장소마다 따로 추가한 패키지를 의미한다. 이 폴더를 `sys.path`에 넣어주는 모듈의 이름도 같은 이유로 `site`다.

문제는 한 Python에 `site-packages`가 하나뿐일 때 생긴다.
- 프로젝트 A는 구버전 코드라 `numpy==1.26`이 필요하다.
- 프로젝트 B는 최신 패키지를 써서 `numpy==2.2`를 요구한다.

한 `site-packages`에는 이름이 같은 여러 버전의 패키지를 설치할 수 없으므로, **프로젝트마다 `site-packages`를 분리하는** 가상환경을 사용한다.

### `.venv`: 가상환경 폴더의 관례적 이름

가상환경의 구조는 Python 표준 `PEP 405`가 정해놨다. 핵심은 `pyvenv.cfg`이다.

```text
.venv/
├── pyvenv.cfg                 # 원본 Python 위치(home)와 설정이 적힌 텍스트 파일
├── bin/
│   ├── python                 # 원본 Python을 가리키는 심볼릭 링크
│   └── activate               # $PATH를 바꿔주는 쉘 스크립트
└── lib/
    └── python3.12/
        └── site-packages/     # 이 프로젝트 전용 패키지 폴더
```

가상환경은 Python 자체를 복사하지 않는다. `bin/python`은 원본 Python을 가리키는 링크이고, 표준 라이브러리도 원본(`sys.base_prefix`)의 것을 그대로 쓴다. **가상환경이 바꾸는 것은 `sys.prefix`, 그리고 그에 따라 바뀌는 `site-packages` 위치뿐이다.**

PEP 405는 폴더 구조만 정하고 **이름은 정하지 않는다**. `python -m venv myenv`처럼 아무 이름이나 쓸 수 있다. 다만 Python 공식 문서가 `.venv`를 흔한 위치로 소개하고, `uv`, VS Code 같은 도구가 프로젝트 폴더의 `.venv`를 자동으로 찾기 때문에 사실상 표준 이름이 되었다.

`source .venv/bin/activate`는 현재 쉘의 `$PATH` 맨 앞에 `.venv/bin`을 넣어서, `python`을 입력했을 때 `.venv/bin/python`이 먼저 실행되게 한다. 따라서 `.venv/bin/python script.py`처럼 경로를 직접 쓰거나 `uv run`을 쓰면 `activate`가 필요 없다.

### 예시: 세 가지 Python 환경 비교

같은 맥에서 Python 환경 세 개의 `sys.prefix`와 `sys.path`를 비교해 보자. (경로의 `~`는 홈 디렉토리)

#### ① macOS 기본 Python (`/usr/bin/python3`, 3.9.6)

Xcode Command Line Tools에 포함된 Python이다. `pyvenv.cfg`가 없으므로 `sys.prefix`와 `sys.base_prefix`가 같다.

```text
prefix       /Library/Developer/CommandLineTools/Library/Frameworks/Python3.framework/Versions/3.9
base_prefix  (위와 동일)

sys.path
  ''                                        # 현재 디렉토리
  .../Versions/3.9/lib/python39.zip         # 표준 라이브러리
  .../Versions/3.9/lib/python3.9
  .../Versions/3.9/lib/python3.9/lib-dynload
  ~/Library/Python/3.9/lib/python/site-packages    # 사용자 site-packages (pip install --user)
  .../Versions/3.9/lib/python3.9/site-packages     # 전역 site-packages
```

`site-packages`가 두 개다. `pip install --user`로 설치한 패키지는 홈 디렉토리 아래의 사용자 `site-packages`에, 그냥 설치한 패키지는 전역 `site-packages`에 들어간다. 어느 쪽이든 이 Python을 쓰는 모든 프로젝트가 같은 패키지를 공유한다.

#### ② `uv`로 만든 가상환경 (이 블로그의 `lab/.venv`, 3.12.16)

이 블로그의 실험 코드를 실행하는 환경이다. `pyvenv.cfg`에는 다음과 같이 적혀 있다.

```ini
home = ~/.local/share/uv/python/cpython-3.12-macos-aarch64-none/bin
implementation = CPython
uv = 0.13.13
version_info = 3.12
include-system-site-packages = false
prompt = dog-lab
```

`lab/.venv/bin/python`은 `uv`가 내려받은 Python(`~/.local/share/uv/python/...`)을 가리키는 심볼릭 링크다. 실행해 보면 다음과 같다.

```text
prefix       ~/Projects/Gunwook-Nam.github.io/lab/.venv
base_prefix  ~/.local/share/uv/python/cpython-3.12.16-macos-aarch64-none

sys.path
  ''
  ~/.local/share/uv/python/cpython-3.12.16-macos-aarch64-none/lib/python312.zip     # 표준 라이브러리는 원본에서
  ~/.local/share/uv/python/cpython-3.12.16-macos-aarch64-none/lib/python3.12
  ~/.local/share/uv/python/cpython-3.12-macos-aarch64-none/lib/python3.12/lib-dynload
  ~/Projects/Gunwook-Nam.github.io/lab/.venv/lib/python3.12/site-packages            # site-packages만 .venv 안에

import rdkit → lab/.venv/lib/python3.12/site-packages/rdkit/__init__.py
```

`sys.prefix`와 `sys.base_prefix`가 달라졌다. 표준 라이브러리는 원본 Python에서 가져오고, `site-packages`만 `.venv` 안의 것을 쓴다. `include-system-site-packages = false`이므로 ①에 있던 사용자 `site-packages`도 `sys.path`에서 빠진다.

#### ③ conda 환경 (예: `~/miniforge3/envs/chem`)

conda 환경은 PEP 405 가상환경이 아니다. `pyvenv.cfg`가 없고, Python 인터프리터 자체가 환경 안에 따로 설치된다. 따라서 `sys.prefix`와 `sys.base_prefix`가 둘 다 환경 폴더가 된다.

```text
prefix       ~/miniforge3/envs/chem
base_prefix  ~/miniforge3/envs/chem     # 원본이 따로 없음

~/miniforge3/envs/chem/
├── bin/python3.12                      # 링크가 아닌 실제 인터프리터
├── bin/xtb                             # Python이 아닌 실행 파일도 함께 설치됨
└── lib/
    ├── libgfortran.dylib, libopenblas.dylib ...   # C/Fortran 공유 라이브러리
    └── python3.12/site-packages/
```

①은 모든 프로젝트가 `site-packages`를 공유하고, ②는 `site-packages`만 프로젝트별로 분리하며, ③은 Python과 시스템 라이브러리까지 통째로 분리한다. 이 차이가 2장과 3장에서 다룰 `uv`와 `conda`/`mamba`의 차이로 이어진다.

| 환경 | `pyvenv.cfg` | `bin/python` | `sys.prefix` vs `sys.base_prefix` | 격리되는 범위 |
| :--- | :--- | :--- | :--- | :--- |
| ① macOS 기본 Python | 없음 | 실제 인터프리터 | 같음 | 없음 (모든 프로젝트가 공유) |
| ② `uv` 가상환경 | 있음 | 원본을 가리키는 링크 | 다름 | `site-packages` |
| ③ conda 환경 | 없음 | 실제 인터프리터 | 같음 (환경 폴더) | Python + 공유 라이브러리 + 실행 파일 |

---

## 2. Python Wheel 진영: `venv + pip`에서 `uv`로

### 전통적인 분업: `venv` + `pip`

오랫동안 Python 표준 생태계는 역할이 나뉜 여러 도구를 조합해 사용했다.

1. **`venv` (`python -m venv .venv`)**: 시스템에 이미 설치된 Python을 복제(링크)해 빈 `.venv` 폴더와 빈 `site-packages`를 만든다.
2. **`pip` (`pip install ...`)**: 공식 Python 패키지 저장소인 **PyPI(Python Package Index)**에서 패키지(미리 컴파일된 `.whl` Wheel 파일 또는 소스 `.tar.gz`)를 내려받아 `site-packages` 안에 풀어놓는다.

이 조합은 가볍고 표준적이라는 장점이 있지만 실전 연구 환경에서는 세 가지 병목이 있었다.
- **Python 자체를 설치하지 못한다**: 프로젝트마다 Python 3.10, 3.12가 각각 필요하면 `pyenv` 같은 별도 버전 관리 도구를 또 설치해야 한다.
- **느린 속도**: `pip` 자체가 Python으로 작성되어 있어 의존성이 복잡한 패키지를 계산(resolve)하고 내려받는 과정이 느리다.
- **불완전한 재현성**: `pip freeze > requirements.txt` 방식은 직접 설치한 패키지와 하위 의존성이 뒤섞이고, OS가 달라지면(예: 로컬 Mac ↔ 연구실 Linux 서버) 그대로 설치되지 않는 경우가 잦다.

### `uv`: Rust로 통합된 초고속 올인원 도구

**`uv`**는 코드 린터 `Ruff`를 만든 Astral 팀이 Rust 언어로 작성한 차세대 Python 패키지·프로젝트 매니저다. 기존에 흩어져 있던 도구들의 역할을 단일 실행 파일 하나로 통합했다.

- **`pyenv` 대체**: 시스템에 Python이 없어도 `Python 3.12` 같은 원하는 인터프리터 버전을 몇 초 만에 자동 다운로드한다.
- **`venv` + `pip` 대체**: 병렬 다운로드와 Rust 기반 의존성 해결기, 그리고 **전역 캐시 하드링크(macOS에서는 Copy-on-Write)**를 사용한다. 덕분에 여러 프로젝트의 `.venv`에 무거운 `torch`나 `rdkit`을 반복 설치해도 디스크 용량을 중복 차지하지 않고 수 초 내에 설치가 끝난다.
- **프로젝트 Lockfile 관리**: `pyproject.toml`(내가 직접 요구한 패키지 목록)과 `uv.lock`(하위 의존성의 정확한 버전과 해시 기록)을 자동으로 관리해 맥과 리눅스 서버 간 환경을 일치시킨다.


```bash
# Python 3.12 지정 초기화 및 패키지 추가 예시
uv init --python 3.12
uv add rdkit matplotlib

# activate 없이 가상환경 안에서 즉시 스크립트 실행
uv run python run.py
```

---

## 3. 언어 초월 바이너리 진영: `conda`와 `mamba`

`conda`와 `mamba`는 `uv`와 무엇이 다를까? 핵심 차이는 **다루는 대상이 Python에만 국한되는가, 아니면 C/C++/Fortran 시스템 라이브러리와 실행 프로그램까지 포함하는가**에 있다.

### `conda`: 미니 유닉스 파일시스템을 통째로 배포하는 패키지 매니저

초기 PyPI 생태계는 순수 Python 코드 배포에 초점이 맞춰져 있었다. 반면 과학 계산과 화학 시뮬레이션 코드는 대부분 C, C++, Modern Fortran으로 작성되며 `BLAS/LAPACK`, `OpenMP`, `FFTW`, `CUDA` 같은 저수준 공유 라이브러리(`.so`, `.dylib`)나 아예 Python이 아닌 독립 실행 파일에 의존한다.

`conda`는 이 문제를 해결하기 위해 **언어에 종속되지 않는(Language-agnostic) 바이너리 패키지 생태계**로 설계되었다. `.venv`가 오직 Python의 `site-packages`만 격리하는 가벼운 폴더였다면, `conda` 가상환경(`envs/myenv/`)은 다음과 같이 하나의 독립된 미니 유닉스 루트 디렉토리(`prefix`)처럼 구성된다.

```text
miniconda3/envs/chem/
├── bin/          # python뿐만 아니라 xtb, cmake, mpirun 등 독립 바이너리 실행 파일
├── lib/          # libgfortran.dylib, libopenblas.so 등 C/Fortran 공유 라이브러리 + python3.12/site-packages/
├── include/      # C/C++ 헤더 파일
└── share/        # 파라미터 데이터 및 설정 파일
```

즉 `conda`에서는 Python 인터프리터조차 수많은 바이너리 패키지 중 하나일 뿐이다.

### `mamba`: `conda-forge` 생태계를 위한 C++ 가속기

`conda`의 철학과 커뮤니티 저장소인 **`conda-forge`**의 방대한 과학 패키지 생태계는 강력했지만, 초기 `conda`는 수만 개의 바이너리 호환성 조건을 푸는 SAT solver가 Python으로 구현되어 환경 하나를 푸는 데 수 분~수십 분씩 멈추곤 했다.

**`mamba`**는 `conda` 및 `conda-forge` 패키지 저장소를 그대로 사용하면서, 의존성 탐색 엔진(`libsolv`)과 병렬 네트워크 다운로더를 C++로 재작성해 속도를 획기적으로 끌어올린 호환 클라이언트다. *(최근에는 같은 `conda-forge` 생태계 위에서 `uv`처럼 프로젝트 폴더 단위 환경과 `pixi.lock`을 지원하는 `pixi`도 등장했다.)*

| 구분 | `venv` + `pip` | `uv` | `conda` / `mamba` |
| :--- | :--- | :--- | :--- |
| **패키지 출처** | PyPI (`.whl`, sdist) | PyPI (`.whl`, sdist) | `conda-forge` 등 전용 채널 |
| **격리 범위** | Python `site-packages` | Python `site-packages` (표준 `.venv`) | Python + C/C++/Fortran 공유 라이브러리 + 단독 실행 파일 |
| **Python 버전 설치** | 불가 (시스템 Python 의존) | 자체 자동 설치 지원 | 패키지로 설치 지원 |
| **의존성 해결·설치 속도** | 느림 | **매우 빠름** (Rust + 글로벌 캐시) | `conda`: 느림 / `mamba`: 빠름 (C++) |
| **재현성 파일** | `requirements.txt` | `pyproject.toml` + `uv.lock` | `environment.yml` (또는 `conda-lock`) |

---

## 4. 계산화학·AI 핵심 패키지별 실전 선택 가이드

과거에는 "화학·과학 패키지는 무조건 `conda`/`mamba`로 깔아야 한다"는 것이 불문율이었다. 하지만 최근 PyPI의 바이너리 Wheel 규격(`manylinux`, `macosx_arm64`)이 성숙해지면서 많은 C/C++ 기반 화학·딥러닝 패키지가 내부에 공유 라이브러리를 자체 내장(vendoring)해 PyPI에 배포되기 시작했다.

따라서 이제는 **패키지의 바이너리 배포 형태**에 따라 도구를 명확히 구분해 쓰는 것이 가장 쾌적하다.

### 한눈에 보는 요약표

| 패키지 / 프로그램 | 성격 및 언어 구성 | 권장 설치 방식 | 핵심 이유 |
| :--- | :--- | :--- | :--- |
| **`RDKit`** | C++ 코어 + Python 바인딩 | **`uv`** (`uv add rdkit`) | 공식 PyPI Wheel이 C++ 라이브러리를 내장 배포함 (Linux, macOS Apple Silicon, Windows 모두 즉시 설치) |
| **`PySCF`** | C 적분·범함수 엔진 + Python | **`uv`** (`uv add pyscf`) | Linux(`x86_64`) 및 macOS(`x86_64`/`arm64`)용 프리컴파일 PyPI Wheel 완벽 지원 |
| **`PyTorch + CUDA`** | C++/CUDA 커널 + Python | **`uv`** (`pyproject.toml` 인덱스 지정) | PyPI Wheel 내부에 CUDA 런타임·cuDNN이 번들링됨 (서버에는 NVIDIA 드라이버만 있으면 작동) |
| **`tblite`** | Modern Fortran 코어 + Python CFFI | **`mamba`** (`conda-forge::tblite-python`) | OS/Python 버전별 PyPI Wheel 누락 시 로컬 Fortran/Meson 컴파일 실패 위험이 커서 `conda-forge`가 안전함 |
| **`xtb`** | 독립 실행형 Fortran CLI 프로그램 | **`mamba`** (`conda-forge::xtb`) | Python 패키지가 아닌 단독 실행 바이너리이므로 PyPI에 없음 (`conda-forge` 또는 공식 정적 바이너리 사용) |
| **`ORCA`** | 독점 라이선스 C++/MPI 실행 파일군 | **공식 포털 수동 설치 + `OpenMPI`** | 재배포 금지 라이선스라 PyPI·conda 모두 등록 불가. 직접 다운로드 후 정확한 버전의 `OpenMPI` 경로 연결 필수 |

---

### 패키지별 세부 주의사항

#### 1. `RDKit`과 화학정보학 스택 (`datamol`, `selfies`, `safe-mol`)
예전에는 Boost C++ 의존성 때문에 `conda` 없이는 설치가 불가능에 가까웠지만, 현재는 공식 `rdkit` PyPI 패키지가 필요한 네이티브 라이브러리를 모두 Wheel 안에 포함해 배포한다. 순수 화학정보학 및 분자 생성·표현자 실험은 무거운 `conda` 베이스 없이 `uv`만으로 10초 이내에 환경을 꾸리는 편이 가장 깔끔하다.

#### 2. `PySCF`
Hartree–Fock, DFT, TD-DFT 계산을 Python 스크립트 안에서 직접 수행할 수 있게 해주는 `PySCF`는 내부적으로 `libcint`, `libxc`, `xcfun` 같은 C 라이브러리를 사용하지만 Linux와 macOS(M 시리즈 포함) 모두 PyPI Wheel이 제공된다. `uv add pyscf` 한 줄이면 컴파일러 없이 바로 동작한다. *(단, Windows 네이티브는 공식 지원하지 않으므로 Windows 환경에서는 WSL2 Linux 내부에서 `uv`를 사용한다.)*

#### 3. `PyTorch + CUDA` (`pytorch-cuda`)
많은 연구자가 `conda install pytorch pytorch-cuda=12.4 -c pytorch -c nvidia` 명령에 익숙해 GPU 서버에서는 무조건 `conda`를 써야 한다고 오해하곤 한다. 하지만 핵심은 **"서버의 GPU 커널 드라이버"와 "CUDA 런타임 라이브러리"를 구분하는 것**이다.
- Linux 서버에 NVIDIA 드라이버(`nvidia-smi` 명령어가 정상 출력되는 상태)만 설치되어 있으면, 시스템에 CUDA Toolkit(`nvcc`)이 따로 깔려 있지 않아도 된다.
- PyPI로 배포되는 PyTorch GPU Wheel은 `nvidia-cuda-runtime-cu12`, `nvidia-cudnn-cu12`, `nvidia-nccl-cu12` 등의 공유 라이브러리를 Wheel 의존성으로 함께 내려받아 `.venv`의 `site-packages` 안에 자체 탑재한다.
- `uv`에서는 `pyproject.toml`에 PyTorch CUDA Wheel 인덱스를 지정해 맥(CPU/MPS)과 리눅스 서버(CUDA)를 하나의 프로젝트에서 동시에 지원할 수도 있다.

```toml
# pyproject.toml에서 Linux일 때만 CUDA 12.4 빌드를 받도록 분기하는 예시
[project]
name = "mol-ml"
version = "0.1.0"
requires-python = "==3.12.*"
dependencies = ["torch>=2.5"]

[tool.uv.sources]
torch = [
  { index = "pytorch-cu124", marker = "sys_platform == 'linux'" },
]

[[tool.uv.index]]
name = "pytorch-cu124"
url = "https://download.pytorch.org/whl/cu124"
explicit = true
```
*(예외적으로 커스텀 C++/CUDA 확장 커널을 로컬에서 직접 빌드해 컴파일러 `nvcc` 자체가 필요한 패키지를 설치할 때만 시스템 CUDA Toolkit을 쓰거나 `mamba`로 `cuda-toolkit`을 함께 구성하면 된다.)*

#### 4. `tblite` vs `xtb`
둘 다 Grimme 그룹의 GFN-xTB 방법을 다루지만 결합 방식이 다르다.
- **`tblite` (`tblite-python`)**: Python 프로세스 메모리 안에서 CFFI를 통해 직접 행렬과 에너지를 주고받는 인프로세스(in-process) 라이브러리다. Fortran 런타임(`libgfortran`)과 BLAS 링크가 같은 환경 안에 정합성 있게 맞물려야 하므로, 모든 플랫폼용 바이너리가 잘 관리되는 **`mamba install -c conda-forge tblite-python`**이 가장 속 편하다.
- **`xtb`**: Python 모듈이 아니라 터미널에서 `xtb coord.xyz --opt` 형태로 실행하는 **단독 CLI 바이너리**다. PyPI의 `xtb` 패키지는 오래전에 업데이트가 멈춘 레거시 바인딩이므로 주의해야 하며, 반드시 `mamba install -c conda-forge xtb`로 설치해야 한다.

#### 5. `ORCA`와 하이브리드 운용 팁 (`uv` + 외부 바이너리 결합)
`ORCA`는 상업·재배포가 제한된 학술 무료 라이선스 소프트웨어이므로 어떤 공개 패키지 매니저(`uv`, `pip`, `conda`, `mamba`)로도 설치할 수 없다.
1. 공식 ORCA 포털에서 계정을 등록하고 OS에 맞는 아카이브(`.tar.xz`)를 직접 내려받아 압축을 푼다.
2. 병렬 계산을 쓰려면 **해당 ORCA 릴리즈 노트가 명시한 정확한 버전의 `OpenMPI`**(예: ORCA 6.0 기준 OpenMPI 4.1.6)를 맞추고 `$PATH`와 `$LD_LIBRARY_PATH`에 등록해야 한다. 또한 MPI 병렬 실행 시에는 반드시 `orca`의 **절대 경로**(`/opt/orca/orca input.inp > input.out`)로 호출해야 내부 MPI 프로세스가 정상 구동된다.

`ORCA`나 단독 실행 파일인 `xtb`를 자동화 파이프라인에서 호출할 때는 굳이 Python 환경까지 무거운 `conda`에 묶어둘 필요가 없다.
- `ORCA`나 `xtb`(전역 `mamba` 툴 또는 정적 바이너리)는 시스템 `$PATH`에서 실행 가능한 외부 프로그램으로만 두면 된다.
- 정작 데이터를 가공하고 ML 모델을 돌리며 `subprocess`로 `xtb`/`orca`를 호출하는 **Python 연구 코드는 `uv`의 가벼운 `.venv`로 관리**하면, 빠른 패키지 관리와 외부 양자화학 계산을 충돌 없이 깔끔하게 분리할 수 있다.
