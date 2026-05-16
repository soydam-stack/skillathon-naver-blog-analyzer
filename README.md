# 네이버 블로그 키워드 경쟁 분석기

![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Mock Data](https://img.shields.io/badge/data-mock%20only-orange)

마케터가 네이버 블로그 콘텐츠 전략을 수립할 때, **어떤 키워드를 먼저 공략해야 하는지** 판단하기 어렵습니다. 이 Codex Skill은 mock 블로그 데이터를 분석하여 경쟁 강도·트렌드·참여율을 종합한 **기회 점수(Opportunity Score)** 를 산출하고, 콘텐츠 갭과 롱테일 키워드까지 추천합니다.

## Skillathon 제출 요약

이 저장소는 **네이버 블로그 키워드 전략 수립을 자동화하는 Codex Skill 제출물**입니다.
외부 API나 로그인 없이 실행되도록 mock data를 사용하지만, 실제 마케팅 실무 흐름에 맞춰
키워드 우선순위 선정 → 콘텐츠 갭 탐색 → 롱테일 키워드 추천 → 실행 리포트 생성까지 한 번에 처리합니다.

| 항목 | 내용 |
|------|------|
| Skill 이름 | `naver-blog-keyword-analyzer` |
| 입력 | `mock_blogs.json` |
| 실행 | `python3 analyze.py` |
| 출력 | `result.md`, `opportunity_report.csv` |
| 핵심 가치 | 블로그 키워드의 진입 우선순위를 점수화하고 바로 실행 가능한 콘텐츠 방향을 제안 |

## 핵심 기능

- **Opportunity Score**: 경쟁 강도, 평균 조회수, 트렌드 성장률을 조합해 100점 만점으로 우선순위 산출
- **Content Gap Analysis**: 리뷰형, 추천형, 비교형, 가이드형 등 콘텐츠 포맷별 빈틈 탐지
- **Longtail Recommendation**: 태그 빈도를 기반으로 세부 키워드 조합 추천
- **Engagement Signal**: 좋아요와 댓글을 반영해 단순 조회수보다 실질 반응을 함께 확인
- **Dual Output**: 사람이 읽기 좋은 `result.md`와 스프레드시트용 `opportunity_report.csv`를 동시에 생성

## 문제 정의

| 문제 | 해결 |
|------|------|
| 키워드마다 경쟁 강도가 달라 진입 우선순위 판단이 어렵다 | 경쟁 강도 3단계 자동 분류 (🟢/🟡/🔴) |
| 트렌드 상승 중인 키워드를 놓치기 쉽다 | 월별 검색 관심도 기반 성장률 계산 |
| 대형 키워드는 막혀도 롱테일 기회가 있다 | 태그 빈도 분석으로 롱테일 키워드 자동 추천 |
| 경쟁사가 안 다룬 콘텐츠 각도를 찾기 힘들다 | 콘텐츠 갭 분석 (포맷 유형별 공백 탐지) |

**대상 사용자**: 네이버 블로그 콘텐츠 마케터, 자영업자, 퍼포먼스 마케터

## 아키텍처

```
mock_blogs.json
      │
      ▼
  analyze.py
  ├── calc_competition()      경쟁 강도 (평균 조회수 3분위 비교)
  ├── calc_trend()            트렌드 (월별 검색 관심도 성장률)
  ├── calc_engagement_rate()  참여율 (좋아요+댓글 / 조회수)
  ├── calc_opportunity_score() 기회 점수 (경쟁40 + 수요35 + 트렌드25)
  ├── suggest_longtail()      롱테일 키워드 추천 (태그 빈도 분석)
  ├── find_content_gap()      콘텐츠 갭 (포맷 유형 공백 탐지)
  └── suggest_angle()         콘텐츠 각도 제안
      │
      ├── result.md           마크다운 전략 리포트
      └── opportunity_report.csv  스프레드시트용 CSV
```

## 실행 방법

Python 3.8 이상, 외부 패키지 설치 없음.

```bash
git clone https://github.com/soydam-stack/skillathon-naver-blog-analyzer
cd skillathon-naver-blog-analyzer
python3 analyze.py
```

## 출력 예시

```
✅ result.md 생성 완료
✅ opportunity_report.csv 생성 완료

키워드 5개 분석 완료
  강남 맛집       기회 점수: 98점  🟢 낮음
  홍대 카페       기회 점수: 88점  🟢 낮음
  잠실 전시회     기회 점수: 63점  🟡 보통
  성수 브런치     기회 점수: 60점  🟡 보통
  망원 소품샵     기회 점수: 34점  🔴 높음
```

`result.md` 내용:

```markdown
## 📊 키워드 비교표
| 키워드 | 평균 조회수 | 참여율 | 경쟁 강도 | 트렌드 | 기회 점수 |
| 강남 맛집 | 2,150 | 8.2% | 🟢 낮음 | ↗ 상승 | 98 |
...

## 기회 점수 시각화
강남 맛집    ████████████████████ 98점
홍대 카페    ██████████████████░░ 88점
...
```

## 검증 결과

```bash
python3 - << 'EOF'
content = open("result.md").read()
assert "📊 키워드 비교표" in content
assert "기회 점수" in content
assert "롱테일" in content or "longtail" in content.lower()
assert "콘텐츠 갭" in content
assert "🟢" in content or "🟡" in content or "🔴" in content
print("검증 통과 ✅")
EOF
```

## 파일 구조

```
skillathon-naver-blog-analyzer/
├── AGENTS.md                  Codex 에이전트 실행 규칙
├── SKILL.md                   반복 실행 절차 및 guardrails
├── mock_blogs.json            샘플 입력 (5 키워드 × 5 블로그)
├── analyze.py                 분석 스크립트 (의존성 없음)
├── result.md                  예시 출력 — 마크다운 전략 리포트
├── opportunity_report.csv     예시 출력 — 스프레드시트용 CSV
└── references/
    ├── data-schema.md         mock_blogs.json 필드 명세
    ├── prompt-examples.md     Codex 실행 프롬프트 예시
    └── troubleshooting.md     오류별 해결 가이드
```

## 기회 점수 산출 기준

| 구성 요소 | 배점 | 기준 |
|-----------|------|------|
| 경쟁 강도 | 최대 40점 | 🟢 낮음 40 / 🟡 보통 20 / 🔴 높음 5 |
| 수요도 | 최대 35점 | 평균 조회수 / 전체 최고 조회수 × 35 |
| 트렌드 | 최대 25점 | 월별 성장률 비례 (최대 25점) |

## 한계

- 실제 네이버 검색 API 미사용 — mock data 전용
- 경쟁 강도는 입력 키워드 간 상대 비교 (절대 수치 아님)
- 조회수·좋아요는 가상 수치

## 다음 확장 아이디어

- 네이버 검색 API 연동으로 실데이터 반영
- 키워드 트렌드 히스토리 추적 (날짜별 점수 변화)
- `k-skill naver-blog-research`와 파이프라인 연결
