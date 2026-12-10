"""stock-win 실행 진입점.

지금은 기본 구성 단계라 시작 전 점검만 한다.
실행: cd backend && python main.py
"""

import sys

import config


def main() -> int:
    if config.load_dotenv is None:
        print("[안내] python-dotenv 미설치라 .env를 읽지 못합니다: pip install -r requirements.txt")
    try:
        result = config.check()
    except config.ConfigError as e:
        print(f"[시작 중단] {e}")
        return 1

    print("stock-win 시작 전 점검")
    print(f"- .env 파일: {'있음' if result['env_file'] else '없음'}")
    print("- 모드: 시작 전 확인 화면에서 [모의 / 실전] 선택 (D50)")
    if result["real_mode_available"]:
        print("  - [실전] 선택 가능")
    else:
        print(f"  - [실전] 선택 불가: {result['real_mode_reason']}")
    missing = result["missing_keys"]
    if missing:
        print(f"- 값이 비어 있는 키 {len(missing)}개: {', '.join(missing)}")
    else:
        print("- 모든 키 값 있음")
    print("기본 구성 확인 완료 (매매 기능은 아직 없음)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
