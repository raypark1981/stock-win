"""환경변수 로드와 시작 전 점검.

- 실제 값은 .env(git 제외)에만 둔다. 키 이름 기준은 .env.example.
- 키 값은 절대 출력하지 않는다. 비어 있는 키의 "이름"만 알린다.
- R8: D17(실전 전환 기준) 전에는 KIS_MODE=real 이면 시작 시 오류.
"""

import os
from pathlib import Path
from typing import Dict, List

try:
    from dotenv import load_dotenv
except ImportError:  # 패키지 설치 전에도 점검은 돌 수 있게
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parent  # backend/
ROOT_DIR = BASE_DIR.parent                    # 저장소 루트 (.env는 여기 하나만 둔다)
ENV_FILE = ROOT_DIR / ".env"
ENV_EXAMPLE_FILE = ROOT_DIR / ".env.example"

ALLOWED_KIS_MODES = ("paper", "real")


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


def kis_mode() -> str:
    mode = (os.getenv("KIS_MODE") or "").strip().lower()
    if mode not in ALLOWED_KIS_MODES:
        raise ConfigError(
            "KIS_MODE는 paper 또는 real 이어야 합니다 (.env 확인)."
        )
    if mode == "real":
        # R8: D17 확정 전에는 실전 주문 코드 차단. D17 이후 코드 수정으로만 해제.
        raise ConfigError(
            "KIS_MODE=real 은 아직 사용할 수 없습니다 "
            "(D17 실전 전환 기준 확정 전, R8). KIS_MODE=paper 로 실행하세요."
        )
    return mode


def check() -> Dict[str, object]:
    """시작 전 점검 결과. 값은 담지 않는다."""
    load_env()
    return {
        "env_file": ENV_FILE.exists(),
        "dotenv_installed": load_dotenv is not None,
        "kis_mode": kis_mode(),
        "missing_keys": missing_keys(),
    }
