# stock-win

Claude API로 국내 주식 매매를 판단하고 한국투자증권 Open API로 주문하는 PC 프로그램. 사용자는 화면으로 지켜보고 필요할 때 개입한다.

- 백엔드: Python / 화면: Electron + React + TypeScript (아직 없음) / 저장소: SQLite
- 기획 문서: `docs/` (결정·확인 목록은 `docs/00_decisions_todo.md`)
- 구조: `docs/07_project_structure.md`

## 실행 (기본 구성 단계)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # 처음 한 번, 값은 직접 입력 (KIS_MODE=paper)
python main.py
pytest
```

지금은 시작 전 점검(.env 키 확인, KIS_MODE 확인)만 한다. 매매 기능은 아직 없다.
