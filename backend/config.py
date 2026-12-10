"""환경변수 로드와 시작 전 점검.

- 실제 값은 .env(git 제외)에만 둔다. 키 이름 기준은 .env.example.
- 키 값은 절대 출력하지 않는다. 비어 있는 키의 "이름"만 알린다.
- D50: 모드(모의/실전)는 .env가 아니라 시작 전 확인 화면에서 고른다. KIS_MODE는 쓰지 않는다
  (.env에 남아 있어도 무시).
- R8 ①: D17(실전 전환 기준) 전에는 실전 주문을 코드로 막는다 → REAL_TRADING_ENABLED = False.
"""

import os
from pathlib import Path
from typing import Dict, List, Tuple

try:
    from dotenv import load_dotenv
except ImportError:  # 패키지 설치 전에도 점검은 돌 수 있게
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parent  # backend/
ROOT_DIR = BASE_DIR.parent                    # 저장소 루트 (.env는 여기 하나만 둔다)
ENV_FILE = ROOT_DIR / ".env"
ENV_EXAMPLE_FILE = ROOT_DIR / ".env.example"

MODES = ("paper", "real")

# R8 ①: D17 확정 전에는 False로 고정. D17 이후 코드 수정으로만 True로 바꾼다.
REAL_TRADING_ENABLED = False

# D50: 실전을 고르려면 .env에 있어야 하는 키 (실전 계좌 변수는 D17 이후 추가, R23)
REAL_REQUIRED_KEYS = (
    "KIS_REAL_APP_KEY",
    "KIS_REAL_APP_SECRET",
    "KIS_REAL_ACCOUNT_NO",
    "KIS_REAL_ACCOUNT_PRODUCT_CODE",
)


class ConfigError(Exception):
    """시작을 막아야 하는 설정 오류."""


def load_env() -> None:
    """.env 파일을 환경변수로 읽는다 (이미 설정된 값은 덮어쓰지 않음)."""
    if load_dotenv is not None and ENV_FILE.exists():
        load_dotenv(ENV_FILE, override=False)


def expected_keys() -> List[str]:
    """.env.example에 적힌 키 이름 목록."""
    keys = []
    if not ENV_EXAMPLE_FILE.exists():
        return keys
    for line in ENV_EXAMPLE_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        keys.append(line.split("=", 1)[0].strip())
    return keys


def missing_keys() -> List[str]:
    """값이 비어 있는 키 이름 목록 (값은 보지 않고 비었는지만 확인)."""
    return [k for k in expected_keys() if not os.getenv(k)]


def real_mode_available() -> Tuple[bool, str]:
    """시작 전 확인 화면의 [실전] 버튼을 켤 수 있는지와, 못 켜면 그 이유 (D50).

    회색이 되는 경우: ① D17 전(코드 차단) ② .env에 실전 키·계좌가 없음.
    """
    if not REAL_TRADING_ENABLED:
        return False, "실전 전환 기준(D17)이 정해지기 전이라 실전은 고를 수 없습니다 (R8)."
    absent = [k for k in REAL_REQUIRED_KEYS if not os.getenv(k)]
    if absent:
        return False, f".env에 실전 키·계좌가 없습니다: {', '.join(absent)}"
    return True, ""


def select_mode(mode: str) -> str:
    """시작 전 확인 화면에서 고른 모드를 검사한다. 실전을 고를 수 없으면 오류."""
    mode = (mode or "").strip().lower()
    if mode not in MODES:
        raise ConfigError("모드는 paper(모의) 또는 real(실전)만 고를 수 있습니다.")
    if mode == "real":
        ok, reason = real_mode_available()
        if not ok:
            raise ConfigError(reason)
    return mode


def check() -> Dict[str, object]:
    """시작 전 점검 결과. 값은 담지 않는다."""
    load_env()
    real_ok, real_reason = real_mode_available()
    return {
        "env_file": ENV_FILE.exists(),
        "dotenv_installed": load_dotenv is not None,
        "real_mode_available": real_ok,
        "real_mode_reason": real_reason,
        "missing_keys": missing_keys(),
    }
