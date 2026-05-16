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
