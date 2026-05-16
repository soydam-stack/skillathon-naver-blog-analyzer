---
name: naver-blog-keyword-analyzer
description: Analyze mock Naver blog data to find low-competition marketing keywords and output a ranked comparison table with Top 5 recommendations.
license: MIT
metadata:
  category: marketing
  locale: ko-KR
  phase: v1
---

# 네이버 블로그 키워드 경쟁 분석기

## What this skill does
키워드 목록을 입력받아 mock 블로그 데이터(mock_blogs.json)를 기반으로
키워드별 평균 조회수, 경쟁 강도, 월별 관심도 트렌드, 기회 점수를 계산한 뒤
마크다운 표, 추천 키워드 Top 5, 콘텐츠 실행 아이디어를 result.md로 출력한다.
스프레드시트 후속 분석을 위해 opportunity_report.csv도 함께 생성한다.

## When to use
- 네이버 블로그 콘텐츠 전략 수립 전 키워드 우선순위를 정할 때
- 광고 소재를 기획하기 전 어떤 키워드가 공략 가능한지 파악하고 싶을 때
- 예시: "강남 맛집, 홍대 카페, 성수 브런치 중 어느 키워드가 진입하기 쉬워?"

## When not to use
- 실시간 네이버 검색량 데이터가 필요할 때 (이 스킬은 mock data 전용)
- 50개 이상 키워드를 한 번에 분석할 때 (mock_blogs.json 직접 확장 필요)

## Prerequisites
- Python 3.8 이상

## Required environment variables
없음 (외부 API 미사용)

## Inputs

| 항목 | 형식 | 예시 |
|------|------|------|
| mock_blogs.json | JSON 파일 | 5개 키워드 × 5개 블로그, 월별 관심도 포함 |

mock_blogs.json 구조:
```json
{
  "keywords": [
    {
      "keyword": "키워드명",
      "monthly_search_interest": { "2025-01": 50, "2025-02": 60 },
      "blogs": [
        { "title": "...", "url": "...", "views": 1234, "date": "YYYY-MM-DD", "tags": ["태그1"] }
      ]
    }
  ]
}
```

## Workflow

1. mock_blogs.json이 현재 폴더에 있는지 확인한다.
2. `python3 analyze.py`를 실행한다.
3. 생성된 result.md와 opportunity_report.csv를 확인한다.
4. 아래 검증 명령을 실행한다.

```bash
python3 - << 'EOF'
content = open("result.md").read()
assert "추천 키워드" in content
assert "기회 점수" in content
assert "콘텐츠 실행 아이디어" in content
assert "🟢" in content or "🟡" in content or "🔴" in content
print("검증 통과 ✅")
EOF
```

## Done when
- result.md가 생성됨
- opportunity_report.csv가 생성됨
- 모든 입력 키워드가 비교표에 포함됨
- 추천 키워드 Top 5 섹션이 있음
- 콘텐츠 실행 아이디어 섹션이 있음
- 검증 명령이 `검증 통과 ✅` 출력

## Failure modes

| 상황 | 원인 | 해결 |
|------|------|------|
| `FileNotFoundError: mock_blogs.json` | 파일 없음 | 같은 폴더에 mock_blogs.json 배치 |
| `JSONDecodeError` | JSON 형식 오류 | `python3 -c "import json; json.load(open('mock_blogs.json'))"` 로 검사 |
| result.md에 키워드 누락 | mock_blogs.json의 keyword 값 오타 | mock_blogs.json에서 keyword 필드 확인 |

## Notes
- 이 스킬은 실제 네이버 API를 호출하지 않는다. 결과는 mock data 기반이다.
- 경쟁 강도는 입력된 키워드들 사이의 상대적 비교다. 절대 수치가 아니다.
- 기회 점수는 경쟁 강도, 평균 조회수, 월별 관심도 상승률을 조합한 휴리스틱이다.
- mock_blogs.json에 키워드를 추가하면 분석 대상도 늘어난다.
