# TOUCHLINE 26: 월드컵 감독의 선택

**한국어** | [English](README.en.md)

2026 월드컵 A조의 실제 여섯 경기를 감독의 시선으로 다시 판단하는 웹서비스입니다. 특정 시점에 교체 선수, 역할, 팀 지시를 고르면 선택의 장점과 위험을 보여 주고, 결정한 뒤 실제 감독의 선택과 비교합니다.

> 비공식 독립 프로젝트입니다. FIFA, 각국 축구협회, 구단, 선수와 관련이 없습니다. **전술 선택 적합도는 직접 만든 규칙으로 계산한 값이며 승률이나 선수 평점이 아닙니다.**

![전술 선택 화면](docs/submission-screenshots/06-tactics-before.png)

## 프로젝트 정보

| 항목 | 내용 |
|---|---|
| 형태 | 개인 프로젝트 |
| 계기 | [데이콘 월간 해커톤: 내가 축구 감독이라면](https://daker.ai/public/hackathons/world-cup-manager-tactics-web-challenge) (2026.07.06~08.18) |
| 범위 | 4개국(대한민국·체코·멕시코·남아프리카공화국), 6경기, 미션 13개, 선수 104명 |
| 기술 | Next.js 16, React 19, TypeScript, Tailwind CSS 4, dnd-kit, Vitest |
| AI 활용 | 코드·화면·문서 작성과 화면 점검에 Codex를 사용 |

## 사용 흐름

국가 선택 → 경기와 미션 확인 → 교체 선수·역할·팀 지시 선택 → 적합도와 위험 확인 → 결정 확정 → 실제 선택과 비교 → 국가별 리포트

클릭이 기본 조작이며, 끌어 놓기는 데스크톱용 실험 기능입니다.

## 구조

```mermaid
flowchart LR
    A[경기·명단 JSON] --> B[데이터 검증]
    B --> C[미션 시점까지의 정보만 전달]
    C --> D[전술 선택 화면]
    D --> E[규칙 기반 적합도 계산]
    E --> F[결정 확정]
    F --> G[결과 화면: 실제 선택과 비교]
    F --> H[국가별 리포트]
```

- **서버 데이터베이스와 외부 API 키가 없습니다.** 선택 내용은 사용자의 브라우저에만 저장됩니다.
- **미래 정보를 막습니다.** 전술 화면에는 미션 뒤의 사건, 최종 점수, 실제 감독의 선택을 전달하지 않으며 자동 검사로 확인합니다.

## 적합도 계산

역할과 팀 지시, 출전 시간으로 추정한 컨디션, 상대 전술과의 조합을 0~100으로 합치고 위험 규칙에 따라 점수를 뺍니다. 13개 미션에서 가능한 440,208개 조합의 분포를 미리 계산해, 내 선택이 어느 위치인지도 보여 줍니다.

규칙과 가중치는 직접 정한 값이며 실제 경기 결과로 검증하지 않았습니다.

## 데이터

- 명단, 교체, 득점, 카드는 FIFA 공개 자료에서 확인한 사실만 새 구조로 정리했습니다. 출처 주소와 확인 날짜는 [sourceRegistry.json](src/data/sources/sourceRegistry.json)에 있습니다.
- 원본 PDF, 기사 문장, 공식 로고, 선수 사진, 방송 화면은 포함하지 않습니다.
- 같은 기준으로 비교할 수 있고 재사용이 허용된 선수 성과 자료를 구하지 못했습니다. 그래서 **선수 능력치 104명분을 모두 비워 두었고** 점수 계산에도 쓰지 않습니다.

## 실행

Node.js 24와 npm 11이 필요합니다.

```bash
npm ci
npm run dev
```

브라우저에서 `http://localhost:3000`을 엽니다.

## 테스트

프로덕션 빌드를 로컬에서 실행한 뒤 Playwright의 Chromium·Firefox·WebKit 브라우저 엔진을 대상으로 데스크톱 및 좁은 화면에서 미션 선택, 교체 결정, 새로고침, 저장 기록 없는 결과 URL 복구, HTTP 404를 검사하도록 구성했습니다. Firefox의 좁은 화면은 모바일 에뮬레이션이 아닌 뷰포트 검사입니다. 실제 Chrome·Edge·Safari 앱, 모바일 기기 또는 외부 공개 배포 검증과 구분합니다. 결과는 GitHub Actions에서 확인합니다.

로컬에서 재현하려면 Python 3.12 환경에서 `python -m pip install playwright==1.62.0`, `python -m playwright install chromium firefox webkit`을 실행한 후 `npm run build`와 `npm run start -- --hostname 127.0.0.1`로 서버를 시작하고 다른 터미널에서 `python scripts/browser_smoke.py --browser chromium --browser firefox --browser webkit`를 실행합니다. 향후 공개 배포 주소가 확보되면 같은 명령에 `--base-url https://자신의-배포-주소`를 추가하여 외부에서 검사할 수 있습니다. 실제 주소를 확인하기 전에는 배포 완료로 기록하지 않습니다.


```bash
npm run lint
npm run test
npm run data:validate
npm run build
npm run data:future-leakage
```

GitHub Actions가 위 검사와 라이선스 목록, 점수 분포 검사를 실행합니다.

## 한계

- 적합도는 실제 승패나 전문가 평가와 비교해 검증하지 않았습니다.
- 컨디션은 출전 시간만으로 만든 추정값입니다.
- 키보드만 쓰는 조작, 끌어 놓기, 실제 Safari 앱 및 모바일 기기는 확인하지 못했습니다.
- 공개 배포 주소는 없습니다.

## 권리와 라이선스

이 저장소에는 오픈소스 라이선스가 없습니다. 코드를 재사용하려면 먼저 문의해 주세요. 외부 패키지와 자료의 권리는 각 권리자에게 있습니다. 자세한 내용은 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)와 [자산 기록](docs/ASSET_MANIFEST.md)에 있습니다.
