# 프로젝트 디렉토리 구조

> 기준: 노션 `stock-win` 페이지 및 [01_project_plan.md](01_project_plan.md) 결정 사항
> - 백엔드: Python (수집·지표 계산·Claude 판단·주문)
> - 화면: React + TypeScript, Electron 데스크톱 앱 (PC, 투명도 조절, 항상 위)
> - 증권사: 한국투자증권 Open API
> - Claude 자동매매는 MVP에 포함

## 현재 구조 (2026-12-01 기준)

```
stock-win/
├── docs/                          # 기획·설계 문서
│   ├── 00_decisions_todo.md       # 결정·확인 관리 목록
│   ├── 01_project_plan.md         # 전체 기획서
│   ├── 02_project_purpose.md      # 프로젝트 목적과 장기 방향 (2026-12-08 추가, D43)
│   ├── 02_mvp_requirements.md     # MVP 요구사항 상세 (미작성)
│   ├── 03_agent_design.md         # 에이전트 설계 (미작성)
│   ├── 04_schedule.md             # 개발 일정 (미작성)
│   ├── 05_google_sheets_schema.md # Google Sheets 컬럼 설계 (미작성)
│   ├── 06_prompt_design.md        # Claude 프롬프트 설계 (질문 4종, 입출력 형식)
│   ├── 07_project_structure.md    # 프로젝트 구조 (이 파일)
│   └── 08_screen_stock_detail.md  # 개별 종목 화면 구성안 (종목 탭 / 분리 창)
├── .env.example                   # 환경변수 예시 (내용 비어 있음)
├── CLAUDE.md                      # Claude Code 작업 지침
└── README.md                      # 프로젝트 소개
```

---

## 현재 구조 (2026-12-04 기본 구성, 브랜치 feature/project-setup)

> 화면(frontend)은 아직 만들지 않음. 모듈 파일은 기능을 만들 때 하나씩 추가한다.
> 2026-12-04 결정: Python 백엔드를 `backend/`로 분리, `frontend/`와 나란히 둔다. `.env`·`.env.example`은 루트에 하나만 둔다. ~~루트 = Python 백엔드, 그 안에 frontend/~~ → 2026-12-04 변경

```
stock-win/
├── backend/                       # Python 백엔드 (실행·테스트는 이 폴더에서)
│   ├── agents/ collectors/ broker/ trading/ backtest/ api/ core/ storage/   # 빈 패키지 (__init__.py만)
│   ├── prompts/ settings/ data/ ops/ logs/                                  # 빈 폴더 (.gitkeep)
│   ├── tests/
│   │   └── test_config.py         # 환경변수 점검·~~KIS_MODE 차단~~ → D50: D17 전 실전 주문 코드 차단(R8) 테스트
│   ├── main.py                    # 진입점 — 지금은 시작 전 점검만 (.env 키 이름 확인, ~~KIS_MODE 확인~~ → D50(2026-12-10): KIS_MODE 없음)
│   ├── config.py                  # 루트 .env 로드, 비어 있는 키 이름만 표시(값 출력 안 함), ~~KIS_MODE=real이면 시작 오류(R8, D17 전).~~ → 2026-12-10 결정(D50): KIS_MODE 없앰, D17 전 실전 주문 코드 차단(R8 ①)만 유지, `.env`에 실전 계좌·키 변수가 있는지 확인해 화면의 [실전] 버튼 활성 여부에 전달. 키 이름 기준은 `.env.example`이라 R23(2026-12-08) 이름 변경 뒤에는 `.env`의 `KIS_ACCOUNT_*`를 `KIS_PAPER_ACCOUNT_*`로 바꿔야 빈 키 경고가 사라짐. D63(2026-12-10): 설정 파일의 일일 Claude API 비용 한도·모델별 단가표 로드. R31(2026-12-10): 시작 전 점검에서 `trading_rules.yaml`의 % 설정이 비어 있거나 0이면 오류로 멈춤(0이 유효한 항목 제외 — 목록은 구현 시 TODO), 미정 항목은 글자값 확인(D29 "즉시 손절", D31 "미적용")
│   └── requirements.txt           # Python 패키지 목록 (버전은 설치 시 고정)
├── frontend/                      # 화면 (Electron + React + TypeScript) — 아직 비어 있음
├── docs/
├── .env / .env.example            # 루트에 하나만 (.env는 git 제외)
├── .gitignore / CLAUDE.md / README.md
```

- 아래 "목표 구조"의 Python 폴더·파일(agents/ ~ requirements.txt, settings/·data/·ops/·logs/·tests/ 포함)은 모두 `backend/` 아래로 읽는다
- 실행 방법: README.md 및 노션 "실행 방법" 페이지
- Python 버전: 3.12 (Homebrew, 2026-12-04 결정 — 가상환경 `backend/.venv`)

---

## 목표 구조 (MVP 완성 시)

```
stock-win/
├── docs/                          # 기획·설계 문서
│
├── agents/                        # 에이전트 모듈
│   ├── news_collector.py          # 에이전트 1: 경제 뉴스 수집 (07:00, 19:00)
│   ├── stock_analyzer.py          # 에이전트 2: 종목 분석
│   ├── notifier.py                # 에이전트 3: 알림 전송 + 원격 명령 수신 (텔레그램 봇: /status /pause /resume /stop)
│   └── trader.py                  # 에이전트 4: Claude 자동매매 (판단 → 주문)
│                                  #   D63(2026-12-10): Claude API 호출마다 토큰 사용량 × 단가로 비용 누적, 일일 한도 80%·100% 알림(호출은 계속). 비용 계산 위치(trader/공통 Claude 호출 모듈, 이름 TODO), 단가표·한도 금액은 settings/trading_rules.yaml(구현 TODO)
│
├── collectors/                    # 시장 데이터 수집
│   ├── market_flow.py             # 매수세·매도세 (체결강도, 호가잔량, 투자자별 순매수)
│   ├── market_volume.py           # 거래량·거래대금
│   ├── market_index.py            # 코스피·코스닥 지수, 환율
│   ├── us_market.py               # 전날 미국장 관련 종목 추이
│   ├── disclosure.py              # 공시 (DART Open API)
│   └── limit_status.py            # VI 발동·상하한가 현황
│
├── broker/                        # 증권사 연동 (한국투자증권)
│   ├── kis_auth.py                # 인증·토큰 발급 (실전 조회용 / 모의 주문용 토큰 분리 관리) — C4(2026-12-10): 토큰 발급 초당 1건·1분당 1회, 저장·재사용
│   ├── kis_quote.py               # 시세·호가 조회 (REST)
│   ├── kis_realtime.py            # 실시간 시세 수신 (웹소켓) — C4(2026-12-10): 계좌(앱키)당 1세션, 체결통보 포함 합산 41건(시세용 40건 ≈ 체결가+호가 20종목), 접속키 발급 초당 1건
│   ├── kis_order.py               # 매수·매도 주문 (~~KIS_MODE에 맞는~~ → D50: 시작 전 확인에서 고른 모드에 맞는 키·도메인만 사용, IOC 지정가/시장가 상황별 선택)
│   │                              #   D17 전에는 실전 주문 차단: 모의투자 주소로만 주문, ~~KIS_MODE=real이면 시작 시 오류~~ → D50: 화면 [실전] 버튼 회색 (R8)
│   │                              #   ~~(R26, 2026-12-10) 자동 매수 = 판단 시점 가격 × (1 + 상한%, 초기값 +1%) 호가 맞춤 지정가 IOC, 시장가 IOC 안 씀, 매도는 기존대로 즉시~~ → 2026-12-10 사용자 정정: 시장가 IOC
│   │                              #   (R26 최종) 자동 모드 매수 = 시장가 IOC(모의는 시장가 + N초 잔량 취소, C10), 반자동 매수·매도는 기존대로
│   │                              #   (R26 보완, 2026-12-10) 그룹별: 상한가 = 시장가 IOC / 대형주 = 지정가 IOC(판단가 + 2틱, 틱 수 설정값, 호가 단위 표 C26)
│   └── kis_account.py             # 잔고·보유 종목 조회
│                                  #   (R19 ②, 2026-12-08) REST 호출은 우선순위 큐(리미터)를 거친다: 매도 주문·취소 > 체결 확인 > 매수 > 잔고 대조 > 시세 재조회 > 기타 조회, 초당 1건 주문용 예약 — 모듈 위치·이름은 구현 시 정함 (TODO)
│                                  #   C4(2026-12-10 공식 공지): 계좌(앱키) 단위 실전 초당 18건(리미터 15건 유지)·모의 초당 1건, 동시 호출 100~150ms 간격, 통과 안 되면 즉시 재호출은 조회 API만(주문은 R13 재시도 금지), 모의 주문 예약 처리는 D66
│
├── trading/                       # 매매 규칙·안전장치
│   ├── indicators.py              # 지표 계산 (체결강도, 거래량 증가율 등)
│   ├── signals.py                 # 매수세·매도세 판단 (초기값: 120 / 80 / 2배 / 1.5배)
│   ├── risk_manager.py            # ~~하루 손실 5%, 2차 한도, 그룹별 처리~~ → 2026-12-10 정리(P6, D33·D34·D35 반영): 종목별 손실 한도(그 종목 예산 대비 1차 −5%·2차 −6%, D33) — 1차 도달 시 대형주는 그 종목 반자동 전환·상한가는 전량 매도 후 반자동(D34 보완), 2차는 전량 정리(R10·D42), 하루 수익 목표 +5% 도달 시 반자동(D34), 계좌 전체 −3%면 모든 자동 종목 반자동(R17 ③·R19 ①). 한도 도달로 매매를 멈추지 않고 승인 방식으로 계속
│   ├── order_guard.py             # 주문 전 검증 (목표 수익·손절, ~~최대 금액·비중~~ → 2026-12-10 정리(P6): 매수 금액 = min(그 종목 예산 잔여(D33), 누적 매수 상한 잔여(D6), 1회 주문 상한 = 그 종목 예산까지(D35), 실제 매수 가능 금액), 수량 = 매수 금액 ÷ 주문 가격(상한가 시장가 IOC는 판단가, D55))
│   └── trade_log.py               # Claude 거래 기록 (시점, 판단 이유, 결과)
│                                  #   R24(2026-12-08): 체결마다 모의 체결가 vs 그 순간 실제 시세·차이(원·%) 저장, 손익은 모의 체결가 기준
│                                  #   D46(2026-12-10): 모든 Claude API 판단 스냅샷(입력 JSON 원본 + 핵심 값 칸) 저장 — trade_log에 둘지 새 모듈로 뺄지·테이블 이름은 TODO, 판단 ID로 주문·체결·R24·R26·D47 기록 연결
│                                  #   D47(2026-12-10): 모든 추천의 결과(30분 뒤·당일 종가·그날 최고/최저 %, 30분은 설정값) — 분봉에서 계산, 판단 ID(D46)로 연결
│                                  #   D45(2026-12-10): 거래·일별 기록에 순손익·수수료·세금·미실현 손익(종가 기준) 칸, 단순 손익 칸 없음
│                                  #   D55(2026-12-10): 시장가 IOC 매수 예산 초과 금액 기록, 누적 매수 상한(D6)은 실제 체결 금액, 예약(R14)은 판단가×수량 → 체결 뒤 실제 금액
│                                  #   R26(2026-12-10): 체결마다 판단 당시 가격 vs 평균 체결가 슬리피지(원·%) 저장 (같은 자리)
│
├── backtest/                      # 거래 규칙 검증
│   └── runner.py                  # 과거 데이터로 규칙 시뮬레이션
│
├── api/                           # 화면 연동 API 서버 (FastAPI 등)
│   ├── server.py                  # REST API (종목 리스트·상세, 수동 매도 요청)
│   └── ws.py                      # 웹소켓 (호가·매수세·매도세 실시간 전달)
│
├── core/                          # 공통 핵심 로직
│   ├── ai_client.py               # Claude / OpenAI API 클라이언트
│   ├── sheets_client.py           # Google Sheets 연동
│   ├── scheduler.py               # 실행 스케줄러 (07:00, 19:00 수집 / 장중 루프)
│   │                              # ↓ 2026-12-10 정리(P3): 안전장치 모듈 — 파일 이름은 잠정(구현 시 확정)
│   ├── kill_switch.py             # (잠정) 전체 중지: 걸린 프로그램 주문 취소·그날 거래 멈춤·보유는 이월 (R21 후속, 2026-12-08), 화면 버튼·텔레그램 /stop(확인 코드) 공통 진입점 (01 §12 공통 안전장치)
│   ├── heartbeat.py               # (잠정) 하트비트·이상 감지: 주기적 정상 신호, 끊김·배터리 모드·네트워크 끊김 감지 시 알림 + 신규 매수 중단 (01 §12 공통 안전장치·이상 감지, 외부 감시 없음 R5). 화면 TitleBar 하트비트 표시와 연결
│   └── state_store.py             # (잠정) 당일 상태 저장·복구 진입점: 바뀔 때마다 즉시 저장, 재시작 시 실제 잔고 대조 후 복구 (R4). 실제 읽기/쓰기는 storage/repository.py — 하나로 합칠지는 구현 시 결정
│
├── prompts/                       # AI 프롬프트 관리
│   ├── news_summary.txt           # 뉴스 요약 프롬프트
│   ├── sector_inference.txt       # 업종 추론 프롬프트
│   ├── stock_extraction.txt       # 관련 종목 추출 프롬프트
│   ├── trade_decision.txt         # Claude 매수 판단 프롬프트
│   ├── sell_decision.txt          # Claude 매도 판단 프롬프트 (유지/30%/전량)
│   └── daily_review.txt           # 19:00 마감 복기 프롬프트
│
├── settings/                      # 거래 설정값 (코드와 분리)
│   ├── trading_rules.example.yaml # 설정 기본값 예시 (git 관리)
│   └── trading_rules.yaml         # 실제 설정값 (git 제외) — 수익·손실 범위(하루 수익 목표 D34 포함), 자금 배분(~~총액·그룹 비율~~ → 2026-12-04 종목별 예산 변경: 종목별 예산 기본값, D33), 주문, 시간, 종목 선정(관심·제외 목록), 신호, 장애 대응, 화면. 설정 화면에서 수정 (01 §5 설정 파일 관리)
│
├── storage/                       # 메인 저장소 (SQLite)
│   ├── db.py                      # SQLite 연결·테이블 생성
│   └── repository.py              # 상태·거래 기록·주문·시세 이력 읽기/쓰기
│                                  #   당일 상태(한도 래치·~~매수 횟수~~ → 누적 매수 금액·매수 횟수(D6)·종목별 예산·종목별 누적 매수·종목별 한도 래치(D33)·하루 수익 목표 도달 여부(D34)·예약·~~재매수 금지~~ → 손실 매도로 반자동 전환된 종목(R9)·종목별 상태·반자동·50% 이력·본전 상향·승인 대기·진행 중 주문)를 바뀔 때마다 즉시 저장, 재시작 시 복구 (R4, 2026-12-04 — 테이블 이름 미정)
│
├── data/                          # 정적·사전 데이터
│   ├── stock_win.db               # SQLite DB 파일 (gitignore)
│   ├── sector_stock_map.json      # 중점 테마 → 종목 매핑 (반도체·전자부품, IT 서비스, 방산·항공우주 — Claude Code 초안 → 사용자 검토)
│   ├── watchlist.json             # 관심 종목 목록
│   ├── us_kr_stock_map.json       # 미국 종목 ↔ 국내 연관 종목 매핑 (Claude Code 초안 → 사용자 검토)
│   └── (종목 마스터·투자 대상·상한가 이력·일봉은 stock_win.db에 저장 — D9)
│
├── frontend/                      # PC 데스크톱 앱 (Electron + React + TypeScript)
│   ├── electron/
│   │   └── main.ts                # 창 관리 (메인 창 + 종목별 분리 창, 창마다 투명도 setOpacity·항상 위 setAlwaysOnTop, 창 위치·크기 저장)
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx      # 대시보드 (고정 탭)
│   │   │   ├── StockList.tsx      # 종목 리스트 (고정 탭)
│   │   │   ├── TradeLog.tsx       # 거래 기록 (고정 탭)
│   │   │   ├── News.tsx           # 뉴스·공시 (고정 탭)
│   │   │   ├── Settings.tsx       # 설정 (고정 탭)
│   │   │   ├── StockDetail.tsx    # 종목 상세 (동적 종목 탭: 호가, 매수·매도세, 50% 매도→잔량매도 / 전액 매도, 종목별 상태 [자동/일시정지/자동매매 중지])
│   │   │   └── StockWindow.tsx    # 분리된 종목 창 (작은 타이틀 바 + StockDetail 재사용)
│   │   └── components/
│   │       ├── TitleBar.tsx       # 자동매매 상태 스위치(OFF/ON/일시정지/전체 중지), 모의/실전, 하트비트, 투명도, 항상 위
│   │       │                      #   (R21 후속, 2026-12-08) 전체 중지 = 그날 거래 멈춤(보유는 팔지 않음), 당일 [ON] 시 "오늘은 전체 중지됨, 내일 시작 전 확인부터" 안내
│   │       ├── TabBar.tsx         # 고정 탭 5개 + 종목 탭, 단축키 이동
│   │       ├── OpacitySlider.tsx  # 창 투명도 조절
│   │       ├── EmergencySellModal.tsx # 직접 매도 요청 비상 경고 (Figma 10)
│   │       ├── (이름 TODO) MoreMenu   # `⋯` 더보기 메뉴 공통 컴포넌트 (D51, 2026-12-08) — 화면 오른쪽 위·종목 줄·오른쪽 클릭에서 같은 메뉴, "오늘 N회" 표시·연속 클릭 대기
│   │       └── StartCheckModal.tsx # 자동매매 시작 전 확인 (자금 배분·거래 종목 승인·규칙)
│   └── package.json
│
├── ops/                           # 실행 환경 설정 (MacBook)
│   └── com.stockwin.backend.plist # launchd 등록 파일 (자동 시작·재시작)
│
├── logs/                          # 실행 로그 (gitignore)
│   └── .gitkeep
│
├── tests/                         # 테스트
│   ├── test_news_collector.py
│   ├── test_stock_analyzer.py
│   ├── test_notifier.py
│   ├── test_signals.py            # 매수세·매도세 판단
│   └── test_risk_manager.py       # 손실 한도·그룹별 처리 (→ 2026-12-10 P6: 종목별 한도·반자동 전환 D33·D34, 계좌 전체 R17 ③)
│
├── main.py                        # 전체 파이프라인 실행 진입점
├── config.py                      # 환경변수 로드 및 설정값
├── requirements.txt               # Python 패키지 목록
├── .env                           # 실제 환경변수 (gitignore)
├── .env.example                   # 환경변수 예시
├── .gitignore
├── CLAUDE.md
└── README.md
```

> 위 파일 구성은 초안이다. 실제 개발하며 나누거나 합칠 수 있다.

---

## 화면 디자인 (Figma)

- 파일: [stock-win (Figma)](https://www.figma.com/design/V6gZKIpY1dq5UBKePinHOZ/stock-win) — `stock-win 화면` 페이지
- 수준: 와이어프레임 (어두운 테마, 상승 빨강 / 하락 파랑, Noto Sans KR, 1280×800). 화면 속 수치·뉴스는 예시 데이터

| Figma 프레임 | 탭 | 대응 파일 |
|---|---|---|
| 00 페이지 목록 · 탭 구조 | - | 탭 목록, 단축키, 탭 동작 규칙 |
| 01 대시보드 | 고정 (Ctrl+1) | `pages/Dashboard.tsx` |
| 02 종목 리스트 | 고정 (Ctrl+2) | `pages/StockList.tsx` |
| 03 거래 기록 | 고정 (Ctrl+3) | `pages/TradeLog.tsx` — 2026-12-04 결정: 위쪽 [일별 현황] [거래 내역] 전환 버튼(기본 일별 현황). 일별 현황은 하루 한 줄(날짜·거래 건수·승률·실현 손익(원·%)·세금·수수료·Claude 호출 수·그날 모드·특이사항), 최근 30일·최신 위, 시작일~종료일 달력 검색, 날짜 클릭 시 그날 거래 내역으로 전환, 조회 기간 합계(총 손익·승률). 기존 기간 버튼·거래 내역 표는 [거래 내역] 쪽. 데이터는 SQLite 거래 기록 일 단위 집계 (01 §6 화면 요구사항). ~~🎨 화면 구성 필요 (F21)~~ → 2026-12-04 Figma 반영 (03 전환 버튼, 03-1 일별 현황) |
| 03-1 거래 기록 · 일별 현황 (F21·F26) | 03 안 [일별 현황] 전환 (기본 화면) | `pages/TradeLog.tsx` — 일별 현황 보기. 2026-12-04 추가. 2026-12-06: 미매도(보유 이월) 표시 — 장 마감까지 팔지 않은 보유를 종가 평가손익(손해)으로, 실현손익과 구분 표시 (~~🎨 화면 구성 필요 F23~~ → 2026-12-06 Figma 반영 완료). 2026-12-07 R30: 집계 범위는 프로그램이 매수한 거래 전부(수동 매도·자동매매 중지 뒤 MTS 매도·다음 날 매도 포함, 직접 보유분 제외), 거래마다 유형(자동 / 반자동 변환 / 반자동) 열과 유형 필터, 이월분은 판 날짜의 실현 손익(원래 매수가 기준) (~~🎨 화면 구성 필요 F26~~ → 2026-12-07 Figma 반영 완료). 2026-12-07 R30 ⑤: ~~미매도는 종가 평가손익(손해)으로 실현손익과 구분 표시~~ → 당일 손익(시작 평가액 → 끝 평가액, 평가 변동 포함)이 기본 열, 안 팔린 주식은 종가 평가로 포함하고 "미매도"로만 표시, 실현 손익은 참고 열. Google Sheets 일일 요약도 같은 기준 (~~🎨 F26~~ → 2026-12-07 Figma 반영 완료: 유형 필터, 당일 손익·실현 손익(참고) 열, 요약 카드 당일 손익 합계) |
| 04 뉴스·공시 | 고정 (Ctrl+4) | `pages/News.tsx` |
| 05 설정 | 고정 (Ctrl+5) | `pages/Settings.tsx` |
| 06 종목 상세 (종목 탭) | 동적 (종목별) | `pages/StockDetail.tsx` — 최신 구성안은 [08_screen_stock_detail.md](08_screen_stock_detail.md). 2026-12-04 Figma 3차: [손절] 버튼(F15), [반자동] 토글(F17), 가격 나이 "· 3초 전"(F18), 종목별 실시간 로그 카드(F19, Claude 판단 이력 대체), 거래 규칙 카드 D33·D34 기준 |
| 07 설정 · 자금 배분 | 설정 탭 하위 | `pages/Settings.tsx` (자금 배분 섹션) |
| 08 자동매매 시작 전 확인 | 팝업 | `components/StartCheckModal.tsx` |
| 08-2 예산 한도·계좌 손실 한도 (F28, R17) | 08·설정·헤더의 바뀐 부분만 (부분 프레임, 2026-12-07) | `components/StartCheckModal.tsx`(예산 경고·입력 불가·같은 테마 경고·합계 상한/예수금 초과 시 [승인] 비활성), 설정 자금 배분 입력칸 5개, 설정 변경 전후 비교 확인 창, 헤더·대시보드 계좌 손실 배지 (R17 ①②③) |
| 09 수동 매도 확인 창 | 팝업 | 수동 매도 확인 (50% 매도 / 잔량·전액 매도 안내) |
| 10 직접 매도 요청 (비상) | 팝업 | `components/EmergencySellModal.tsx` — 2026-12-07 D39 ②: 당일 정리 15:18 요청은 프로그램 미체결 매도 유지, 수량 구분 표시("프로그램 주문 15주 동시호가 대기 중 · 직접 팔 수량 0주")·[프로그램 주문 취소] 버튼 (~~🎨 화면 구성 필요 F27~~ → 2026-12-07 Figma 반영 (06-4(110:1021)·11-4(110:1119)·10-1(110:1161))) |
| 11 분리된 종목 창 (420×640) | 별도 창 | `pages/StockWindow.tsx` — 2026-12-04 Figma 3차: 가격 나이·[반자동] 토글, 접힌 종목별 실시간 로그(최근 3줄), 하단 [50% 매도] [전액 매도] [손절] |
| 12 종목 상태 변화 | 종목 탭 상태 변형 | `pages/StockDetail.tsx` 정보 바·확인 창·탭 상태 표시 |
| 13 설정 · 제외 종목 | 설정 탭 하위 | `pages/Settings.tsx` (제외 종목 섹션) |
| 14 설정 · 거래 규칙 | 설정 탭 하위 | `pages/Settings.tsx` (거래 규칙 섹션, 모드는 읽기 전용) |
| 15 자동매매 상태 흐름 | - | OFF → 시작 전 확인 → ON, 전체 일시정지·전체 중지 흐름 |
| 16 손절 확인 창 (F15) | 팝업 | [손절] 확인 창 — 손절 상황 일반 확인 창 / 손절 상황 아님 경고 창 (2026-12-04 추가, 09 옆) |

Figma 컴포넌트:

- `Tab`: 변형 kind=fixed/stock × state=default/active, 라벨 텍스트 속성 → `components/TabBar.tsx`
- `AppHeader`: 타이틀 바 + 탭 바, 모든 화면에서 공유 → `components/TitleBar.tsx`, `components/TabBar.tsx`
  - 타이틀 바에 자동매매 상태 스위치 [OFF / ON / 전체 일시정지] 반영 (2026-12-03)

탭 동작 규칙:

- 고정 탭 5개는 항상 왼쪽, 닫기 불가
- 종목을 열면 종목 탭이 오른쪽에 추가. 이미 열린 종목이면 그 탭으로 이동
- 종목 탭은 × 또는 Ctrl+W로 닫음. 폭을 넘으면 "+N 더보기"로 묶음
- 단축키: Ctrl+1~5 고정 탭, Ctrl+Tab / Ctrl+Shift+Tab 다음·이전 탭, Ctrl+W 종목 탭 닫기
- 종목 탭은 별도 창으로 분리 가능 (드래그 또는 우클릭 "새 창으로 분리"). 창마다 투명도·항상 위 따로, [합치기]로 복귀. 전체 중지 버튼은 메인 창에만, 단축키(예: Ctrl+Shift+X)는 모든 창에서 동작(전체 중지 후속, 2026-12-08: 확인 창 한 번) — Figma "11" 반영, 탭 우클릭 메뉴는 🎨 F5

---

## 주요 환경변수 (.env)

| 변수명 | 용도 |
|---|---|
| `ANTHROPIC_API_KEY` | Claude API 키 |
| `KIS_REAL_APP_KEY` | 한국투자증권 **실전** 앱키 — 시세 조회 전용 (주문 기능에서 사용 금지) |
| `KIS_REAL_APP_SECRET` | 한국투자증권 실전 앱시크릿 — 시세 조회 전용 |
| `KIS_PAPER_APP_KEY` | 한국투자증권 **모의투자** 앱키 — 모의 주문·잔고 |
| `KIS_PAPER_APP_SECRET` | 한국투자증권 모의투자 앱시크릿 |
| ~~`KIS_ACCOUNT_NO`~~ | ~~한국투자증권 계좌번호 앞 8자리 (CANO)~~ → 2026-12-08 결정(R23): 모의·실전 계좌 분리, 아래 `KIS_PAPER_ACCOUNT_NO`로 이름 변경 |
| ~~`KIS_ACCOUNT_PRODUCT_CODE`~~ | ~~한국투자증권 계좌상품코드 뒤 2자리 (ACNT_PRDT_CD)~~ → 2026-12-08 결정(R23): 아래 `KIS_PAPER_ACCOUNT_PRODUCT_CODE`로 이름 변경 |
| `KIS_PAPER_ACCOUNT_NO` | **모의투자** 계좌번호 앞 8자리 (CANO) — 화면 "계좌 \*\*-XX"의 XX는 이 값의 끝 2자리 (R23, 2026-12-08) |
| `KIS_PAPER_ACCOUNT_PRODUCT_CODE` | 모의투자 계좌상품코드 뒤 2자리 (ACNT_PRDT_CD) (R23) |
| `KIS_HTS_ID` | 한국투자증권 고객 ID (HTS ID). 실시간 체결통보, 관심종목·조건검색에 사용 |
| ~~`KIS_MODE`~~ | ~~`paper`(모의투자) / `real`(실전). 주문·잔고에 쓸 키와 도메인을 결정. 시세 조회는 항상 실전 키. **D17 전에는 `real`이어도 실전 주문을 내지 않고 시작 시 오류** (R8)~~ → 2026-12-10 결정(D50): **삭제**. 모드는 시작 전 확인 화면에서 [모의 / 실전] 선택. `.env`에 남아 있어도 무시 |
| `DART_API_KEY` | DART 공시 API 키 |
| `GOOGLE_SHEETS_ID` | 저장용 스프레드시트 ID |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | Google 서비스 계정 인증 파일 경로 |
| `TELEGRAM_BOT_TOKEN` | 텔레그램 봇 토큰 (알림 발송 + 원격 명령 수신) |
| `TELEGRAM_CHAT_ID` | 본인 채팅 ID (알림 수신처, 이 ID의 명령만 처리) |
| `NEWS_API_KEY` | 뉴스 수집 API 키 (선택) |

> 인증 항목 확인 완료 (C5): appkey·appsecret → 접근토큰, 계좌번호 8-2 분리.
>
> 키 구성 (결정): 실전 키는 **시세 조회 전용**, 주문·잔고는 ~~`KIS_MODE`에 따라~~ → D50: 화면에서 고른 모드에 따라 모의/실전 키 사용.
> - 실전 키를 쓰는 조회 모듈(`kis_quote.py`, `kis_realtime.py`)에는 주문 기능을 넣지 않는다
> - ~~`KIS_MODE=paper`인데~~ → D50: [모의]를 골랐는데 주문 모듈이 실전 도메인을 쓰려 하면 즉시 에러로 중단한다
> - 실전 키·토큰은 로그와 화면에 출력하지 않는다
> - 실전 키로 조회만 하는 것이 약관상 문제없는지는 C8로 확인 (2026-12-10 조사: 공식 자료로 금지·허용 모두 확인 불가, 약관 원문 열람 또는 KIS 문의 필요 — 🔍 유지)
>
> 실전 주문 안전장치 (R8, 2026-12-03 결정):
> - 지금 `KIS_REAL_*`는 **시세 조회 전용**으로만 쓴다. 실전 주문에는 쓰지 않는다
> - D17(실전 전환 기준) 전에는 주문 모듈(`kis_order.py`)이 **모의투자 주소로만 주문하도록 코드에 고정**한다. ~~`KIS_MODE=real`이어도 실전 주문은 나가지 않고 시작할 때 오류를 띄운다.~~ → D50: 화면 [실전] 버튼은 회색이고 코드로도 실전 주문을 내지 않는다. D17이 정해진 뒤 코드를 고쳐야 풀린다
> - **D17 이후 추가 예정**: 실전 주문용 키 변수~~, 실전 확인 문구 변수~~(→ D50: 확인 문구 변수 없음) (변수 이름은 TODO / 결정 필요). 지금 `.env.example`에는 추가하지 않는다
> - **계좌 변수 분리 (R23, 2026-12-08 결정)**: 모의 계좌는 `KIS_PAPER_ACCOUNT_NO`·`KIS_PAPER_ACCOUNT_PRODUCT_CODE`(기존 `KIS_ACCOUNT_*` 이름 변경). 실전 계좌 `KIS_REAL_ACCOUNT_NO`·`KIS_REAL_ACCOUNT_PRODUCT_CODE`는 D17 전에는 쓸 곳이 없고(실전 주문·잔고 코드 차단) R8 ④ "실전 주문용 변수는 D17 이후 추가" 원칙에 맞춰 **D17 이후 추가** (지금 `.env.example`에 넣지 않음)
> - 모드 선택 (R23): 시작 전 확인 화면에서 [모의 / 실전]을 고르고, 고른 모드의 계좌·키를 사용. ~~`KIS_MODE`와의 관계(대체·기본값·허용 상한 등)는 TODO / 결정 필요 (D50)~~ → 2026-12-10 결정(D50): `KIS_MODE` 없앰. [실전]은 D17 전이거나 `.env`에 실전 계좌·키가 없으면 회색, 고르면 빨간 확인 창, 거래 중 변경 불가
> - 한 계좌에 실전 앱키를 여러 개(시세용·주문용) 발급할 수 있는지는 C14로 확인 → 2026-12-10 부분 확인(C4 공지): 유량은 계좌(앱키) 단위이고, 공식 추가 유량 방법은 다른 계좌로 API 신청 → R8 키 분리(시세용·주문용)의 대안은 같은 명의 다른 계좌가 유력. 한 계좌 앱키 2개 가능 여부는 여전히 미확인(🔍 유지)

---

## 실행 흐름

```
main.py
  └─ scheduler.py
       │
       ├─ [07:00] 장 시작 전
       │    ├─ kis_account.py        → 잔고 확인·기록 (SQLite, 매수 가능 금액·직접 보유 종목 확인용)
       │    ├─ us_market.py          → 전날 미국장 추이
       │    ├─ news_collector.py     → 한국·미국 뉴스, 투자 대상 그룹 뉴스
       │    ├─ disclosure.py         → 공시
       │    ├─ stock_analyzer.py     → AI 분석 (ai_client.py + prompts/)
       │    ├─ sheets_client.py      → Google Sheets 일별 요약 (보기용)
       │    └─ notifier.py           → 장 시작 전 요약 알림
       │
       ├─ [장중] 실시간 루프
       │    ├─ kis_realtime.py       → 시세·호가·체결 수신
       │    ├─ indicators.py / signals.py → 매수세·매도세 판단
       │    ├─ trader.py             → 조건 충족 시에만 Claude API 호출 (매수·매도 판단)
       │    ├─ risk_manager.py / order_guard.py → 거래 규칙 검증
       │    ├─ kis_order.py          → 주문
       │    ├─ trade_log.py          → 거래·주문 기록 (SQLite)
       │    └─ api/ws.py             → 화면에 실시간 전달
       │
       ├─ [15:00~15:20] 당일 정리 (15:00 매수 중단 → 15:05 IOC 청산 → 15:15 시장가 → 15:18 직접 매도 요청)
       │    ├─ risk_manager.py       → 신규 매수 중단, 보유 종목 전량 매도 지시
       │    └─ kis_order.py          → 청산 주문, 미체결 확인
       │
       └─ [19:00] 장 마감 후
            ├─ news_collector.py     → 당일 마감 뉴스, 다음 날 준비
            ├─ sheets_client.py      → 일별 정리 (Google Sheets, 보기용)
            └─ notifier.py           → 마감 요약 알림

frontend (Electron) ⇄ api/server.py, api/ws.py
  → 화면을 꺼도 백엔드 자동매매는 계속 실행
```

---

## 개발 단계별 구조 변화

| 단계 | 추가되는 구조 |
|---|---|
| 1단계 (현재) | docs/, .env.example |
| MVP | agents/, collectors/, broker/, trading/, storage/ (SQLite), core/, prompts/, settings/, data/, main.py |
| 2단계 | frontend/ (Electron + React + TypeScript), api/ (FastAPI) |
| 3단계 | backtest/ 고도화, 자동매매 안전장치 강화 |

> 기존 계획에서 3단계였던 trading/(증권사 API 연동, 자동매매 로직)은 MVP로 이동했다.
> 기존 2단계의 db/는 MVP의 storage/(SQLite)로 대체했다. 서버 이전 시 PostgreSQL을 검토한다.
