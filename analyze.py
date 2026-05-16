import json
from collections import Counter
from datetime import datetime


def load_data(path="mock_blogs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def calc_competition(avg_views, all_avgs):
    sorted_avgs = sorted(all_avgs)
    n = len(sorted_avgs)
    low_threshold = sorted_avgs[n // 3]
    high_threshold = sorted_avgs[(2 * n) // 3]
    if avg_views >= high_threshold:
        return "🟢 낮음"
    elif avg_views >= low_threshold:
        return "🟡 보통"
    else:
        return "🔴 높음"


def top_tags(blogs, n=3):
    all_tags = [tag for blog in blogs for tag in blog["tags"]]
    return ", ".join(t for t, _ in Counter(all_tags).most_common(n))


def analyze(data):
    results = []
    for kw_data in data["keywords"]:
        blogs = kw_data["blogs"]
        views = [b["views"] for b in blogs]
        results.append({
            "keyword": kw_data["keyword"],
            "count": len(blogs),
            "avg_views": int(sum(views) / len(views)),
            "max_views": max(views),
            "top_tags": top_tags(blogs),
        })
    all_avgs = [r["avg_views"] for r in results]
    for r in results:
        r["competition"] = calc_competition(r["avg_views"], all_avgs)
    return results


def make_top5(results):
    def score(r):
        level = {"🟢 낮음": 3, "🟡 보통": 2, "🔴 높음": 1}[r["competition"]]
        return (level, r["avg_views"])

    ranked = sorted(results, key=score, reverse=True)
    lines = []
    reasons = {
        "🟢 낮음": "경쟁 낮고 조회수 안정적 — 신규 진입 적합",
        "🟡 보통": "중간 경쟁 — 차별화 콘텐츠로 진입 가능",
        "🔴 높음": "경쟁 치열 — 롱테일 키워드 조합 권장",
    }
    for i, r in enumerate(ranked[:5], 1):
        lines.append(f"{i}. **{r['keyword']}** — {reasons[r['competition']]} (평균 조회수 {r['avg_views']:,})")
    return "\n".join(lines)


def render_md(results, today):
    header = f"# 네이버 블로그 키워드 경쟁 분석 결과\n\n분석일: {today} | 키워드 수: {len(results)} | 키워드당 블로그: 5개\n\n---\n"
    table_header = "## 📊 키워드 비교표\n\n| 키워드 | 블로그 수 | 평균 조회수 | 최고 조회수 | 경쟁 강도 | 자주 쓰인 태그 |\n|--------|-----------|------------|------------|-----------|---------------|\n"
    rows = "".join(
        f"| {r['keyword']} | {r['count']} | {r['avg_views']:,} | {r['max_views']:,} | {r['competition']} | {r['top_tags']} |\n"
        for r in results
    )
    top5_section = f"\n## ⭐ 추천 키워드 Top 5\n\n{make_top5(results)}\n"
    footer = "\n---\n\n> ⚠️ 이 결과는 mock data 기반입니다. 실제 네이버 검색 데이터가 아닙니다.\n"
    return header + table_header + rows + top5_section + footer


def main():
    data = load_data()
    results = analyze(data)
    today = datetime.today().strftime("%Y-%m-%d")
    md = render_md(results, today)
    with open("result.md", "w", encoding="utf-8") as f:
        f.write(md)
    print("result.md 생성 완료")
    print(md)


if __name__ == "__main__":
    main()
