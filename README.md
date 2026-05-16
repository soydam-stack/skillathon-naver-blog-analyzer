# 네이버 블로그 키워드 경쟁 분석기

마케터가 네이버 블로그 콘텐츠 전략을 세울 때, 어떤 키워드를 공략할지
빠르게 판단할 수 있도록 mock 블로그 데이터를 분석해 경쟁 강도와
추천 키워드를 출력하는 Codex Skill입니다.

## 문제 정의

키워드마다 상위 블로그의 조회수와 태그 패턴이 다릅니다.
경쟁이 낮고 조회수가 높은 키워드를 찾는 반복 작업을 자동화합니다.

**대상 사용자**: 광고/마케팅 담당자, 네이버 블로그 콘텐츠 운영자

## 실행 방법

Python 3.8 이상이 필요합니다. 외부 패키지 설치 불필요.

```bash
# 1. 저장소 클론
git clone <repo-url>
cd skillathon-naver-blog-analyzer

# 2. 분석 실행
python3 analyze.py

# 3. 결과 확인
cat result.md
```

## 결과물

`result.md`가 생성되며 두 섹션으로 구성됩니다:

1. **키워드 비교표** — 키워드별 블로그 수, 평균 조회수, 경쟁 강도, 주요 태그
2. **추천 키워드 Top 5** — 경쟁 낮고 조회수 높은 순으로 추천 이유와 함께 제시

## 검증 결과

```bash
python3 analyze.py
# → result.md 생성 완료

python3 - << 'EOF'
content = open("result.md").read()
assert "추천 키워드" in content
assert "🟢" in content or "🟡" in content or "🔴" in content
print("검증 통과 ✅")
EOF
# → 검증 통과 ✅
```

## 파일 구조

| 파일 | 역할 |
|------|------|
| `SKILL.md` | Codex 재실행 절차와 guardrails |
| `mock_blogs.json` | 샘플 입력 데이터 (3 키워드 × 5 블로그) |
| `analyze.py` | 분석 스크립트 |
| `result.md` | 예시 출력 결과물 |
| `references/` | 스키마, 프롬프트 예시, 트러블슈팅 |

## 한계

- 실제 네이버 검색 API를 사용하지 않습니다. mock data 기반입니다.
- 경쟁 강도는 입력 키워드들 사이의 상대 비교이며 절대 수치가 아닙니다.

## 다음 확장 아이디어

- 네이버 검색 API 연동으로 실데이터 반영
- k-skill `naver-blog-research`와 연계해 실시간 크롤링 추가
- 날짜별 키워드 트렌드 변화 추적
