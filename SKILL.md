---
name: naver-blog-keyword-analyzer
description: Analyze mock Naver blog data to score keyword opportunities using competition level, trend growth, and engagement rate. Outputs a markdown strategy report and CSV.
license: MIT
metadata:
  category: marketing
  locale: ko-KR
  phase: v1
---

# 네이버 블로그 키워드 경쟁 분석기

## What this skill does

`mock_blogs.json`의 키워드 데이터를 분석해 다음 5가지 지표를 계산하고
`result.md`(마크다운 전략 리포트)와 `opportunity_report.csv`를 생성한다.

| 지표 | 설명 |
|------|------|
| 경쟁 강도 | 평균 조회수 3분위 비교 → 🟢/🟡/🔴 |
| 트렌드 | 월별 검색 관심도 성장률 (%) |
| 참여율 | (좋아요 + 댓글) / 조회수 × 100 |
| 기회 점수 | 경쟁(40) + 수요(35) + 트렌드(25) 합산 |
| 콘텐츠 갭 | 경쟁사가 다루지 않은 포맷 유형 탐지 |

## When to use

- "이 키워드들 중 어디서 시작해야 해?"
- "경쟁이 덜한 키워드 찾아줘"
- "지금 트렌드 오르는 키워드가 뭐야?"
- 네이버 블로그 콘텐츠 캘린더 기획 전

## When not to use

- 실시간 네이버 검색량 필요 시 (mock data 전용)
- 키워드 50개 이상 분석 시 (`mock_blogs.json` 직접 확장 필요)
- 검색 광고 입찰가 추정에 사용 시 (이 스킬의 범위 밖)

## Prerequisites

- Python 3.8 이상
- 외부 패키지 없음 (표준 라이브러리만 사용)

## Required environment variables

없음 — 외부 API 미사용

## Inputs

| 파일 | 필수 필드 |
|------|-----------|
| `mock_blogs.json` | `keywords[].keyword`, `keywords[].blogs[]`, `keywords[].monthly_search_interest` |

### blogs[] 필수 필드

| 필드 | 타입 | 설명 |
|------|------|------|
| `title` | string | 블로그 제목 |
| `views` | integer | 조회수 |
| `likes` | integer | 좋아요 수 |
| `comments` | integer | 댓글 수 |
| `date` | string | 작성일 (YYYY-MM-DD) |
| `content_type` | string | 리스트형 / 후기형 / 정보형 |
| `tags` | string[] | 본문 태그 |

## Workflow

Run the workflow from the repository root so generated files land beside
`analyze.py`.

```
1. mock_blogs.json이 현재 폴더에 있는지 확인
   → 없으면: "mock_blogs.json 파일을 같은 폴더에 넣어주세요" 안내

2. python3 analyze.py 실행

3. result.md, opportunity_report.csv 생성 확인

4. 검증 명령 실행
```

```bash
python3 - << 'EOF'
content = open("result.md").read()
assert "📊 키워드 비교표" in content, "비교표 누락"
assert "기회 점수" in content, "기회 점수 누락"
assert "콘텐츠 갭" in content, "콘텐츠 갭 누락"
assert any(e in content for e in ["🟢", "🟡", "🔴"]), "경쟁 강도 표시 누락"
import os; assert os.path.exists("opportunity_report.csv"), "CSV 누락"
print("검증 통과 ✅")
EOF
```

## Done when

- `result.md` 생성됨
- `opportunity_report.csv` 생성됨
- `📊 키워드 비교표` 섹션 포함
- 기회 점수 시각화(ASCII 바) 포함
- 추천 키워드 Top 5 섹션 포함
- 검증 명령이 `검증 통과 ✅` 출력

## Failure modes

| 증상 | 원인 | 해결 |
|------|------|------|
| `FileNotFoundError: mock_blogs.json` | 파일 위치 오류 | analyze.py와 같은 폴더에 배치 |
| `JSONDecodeError` | JSON 문법 오류 | `python3 -c "import json; json.load(open('mock_blogs.json'))"` 로 검사 |
| `KeyError: 'views'` | blogs[] 필드 누락 | 위 Inputs 섹션의 필수 필드 확인 |
| 경쟁 강도 모두 동일 | 키워드 3개 미만 | keywords 배열에 3개 이상 추가 |
| CSV 한글 깨짐 | 인코딩 문제 | Excel에서 열 때 UTF-8-sig로 가져오기 |

## Guardrails

- mock_blogs.json에 실제 개인정보(이름, 연락처) 포함 금지
- 실제 블로그 URL을 mock data에 사용 금지 (mock001~mock999 형식 사용)
- API key, token, secret을 어떤 파일에도 저장 금지
- `git push` 전 `git diff`로 민감 데이터 포함 여부 반드시 확인

## Notes

- 경쟁 강도와 기회 점수는 **입력 키워드 간 상대 비교**. 절대 수치가 아님.
- 키워드를 추가할수록 분석 정확도 향상 (최소 5개 권장).
- 참여율이 높고 기회 점수가 낮은 키워드는 "독자 참여형 콘텐츠" 각도로 접근.
