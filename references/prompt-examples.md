# Codex 실행 프롬프트 예시

## 기본 실행

```
mock_blogs.json을 읽어서 키워드별 경쟁 강도를 분석하고
result.md와 opportunity_report.csv를 생성해줘. analyze.py를 실행하면 돼.
```

## 키워드 추가 후 재분석

```
mock_blogs.json에 "이태원 술집" 키워드와 블로그 5개를 추가하고
다시 analyze.py를 실행해서 result.md를 갱신해줘.
```

## 검증 포함 실행

```
analyze.py를 실행하고, 모든 키워드가 result.md에 포함됐는지,
경쟁 강도 표시, 기회 점수, 콘텐츠 실행 아이디어가 있는지 확인해줘.
SKILL.md의 검증 명령을 사용해.
```

## 결과 요약 요청

```
result.md를 읽고 "어떤 키워드가 가장 공략하기 쉽고 왜 그런지"
한 문단으로 요약해줘.
```

## CSV 리포트 활용

```
opportunity_report.csv를 읽고 기회 점수 상위 3개 키워드의
콘텐츠 제목 아이디어를 각각 3개씩 제안해줘.
```
