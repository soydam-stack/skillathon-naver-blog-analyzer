# 트러블슈팅 가이드

## 증상별 해결 방법

### FileNotFoundError: mock_blogs.json

**원인**: analyze.py와 같은 폴더에 mock_blogs.json이 없음

**해결**:
```bash
ls *.json        # 파일 존재 확인
pwd              # 현재 경로 확인
```
analyze.py와 같은 폴더에서 실행하고 있는지 확인한다.

---

### JSONDecodeError

**원인**: mock_blogs.json에 문법 오류 (쉼표 누락, 따옴표 오류 등)

**해결**:
```bash
python3 -c "import json; json.load(open('mock_blogs.json')); print('OK')"
```
오류 메시지의 라인 번호로 이동해서 수정한다.

---

### result.md에 일부 키워드 누락

**원인**: mock_blogs.json의 `keyword` 필드 오타 또는 blogs 배열이 비어있음

**해결**:
```bash
python3 -c "
import json
data = json.load(open('mock_blogs.json'))
for k in data['keywords']:
    print(k['keyword'], len(k['blogs']), 'blogs')
"
```
키워드명과 blogs 개수를 확인한다.

---

### 경쟁 강도가 모두 같은 등급

**원인**: 키워드가 1~2개뿐이라 33% 구간 계산이 의미 없음

**해결**: mock_blogs.json에 키워드를 3개 이상 추가한다.

---

### opportunity_report.csv가 열릴 때 한글이 깨짐

**원인**: 스프레드시트 앱이 UTF-8 인코딩을 잘못 감지함

**해결**: analyze.py는 `utf-8-sig`로 CSV를 저장한다. 그래도 깨지면 Google Sheets에서
파일을 가져오기 방식으로 열고 인코딩을 UTF-8로 선택한다.

---

### 트렌드가 데이터 없음으로 표시됨

**원인**: 해당 키워드에 `monthly_search_interest` 필드가 없음

**해결**:
```json
"monthly_search_interest": {
  "2025-01": 50,
  "2025-02": 58,
  "2025-03": 63
}
```
키워드 항목에 월별 관심도 mock 값을 추가한다.
