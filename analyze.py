import csv
import json
from collections import Counter
from datetime import datetime


COMPETITION_WEIGHT = {"🟢 낮음": 40, "🟡 보통": 25, "🔴 높음": 10}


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
    if avg_views >= low_threshold:
        return "🟡 보통"
    return "🔴 높음"


def top_tags(blogs, n=3):
    all_tags = [tag for blog in blogs for tag in blog["tags"]]
    return ", ".join(t for t, _ in Counter(all_tags).most_common(n))


def calc_trend(monthly_interest):
    if not monthly_interest:
        return 0, "데이터 없음"

    values = [monthly_interest[k] for k in sorted(monthly_interest)]
    if len(values) < 2 or values[0] == 0:
        return 0, "데이터 부족"

    growth = round(((values[-1] - values[0]) / values[0]) * 100, 1)
    if growth >= 20:
        label = "상승"
    elif growth <= -15:
        label = "하락"
    else:
        label = "보합"
    return growth, label


def suggest_angle(keyword, tags, trend_label, competition):
    primary_tag = tags.split(", ")[0] if tags else keyword
    if trend_label == "상승" and competition == "🟢 낮음":
        return f"{primary_tag} 중심의 최신 추천형 콘텐츠"
    if trend_label == "상승":
        return f"{keyword} + 가격/예약/후기 롱테일 조합"
    if competition == "🔴 높음":
        return f"{keyword} 세부 니즈형 롱테일 콘텐츠"
    return f"{keyword} 비교/정리형 evergreen 콘텐츠"


def normalize(value, max_value):
    if max_value <= 0:
        return 0
    return round((value / max_value) * 35)


def calc_opportunity_score(result, max_avg_views):
    competition_score = COMPETITION_WEIGHT[result["competition"]]
    demand_score = normalize(result["avg_views"], max_avg_views)
    trend_score = max(0, min(25, round((result["growth_rate"] + 20) / 4)))
    return min(100, competition_score + demand_score + trend_score)


def analyze(data):
    results = []
    for kw_data in data["keywords"]:
        blogs = kw_data["blogs"]
        views = [b["views"] for b in blogs]
        growth_rate, trend_label = calc_trend(kw_data.get("monthly_search_interest", {}))
        tags = top_tags(blogs)
        results.append({
            "keyword": kw_data["keyword"],
            "count": len(blogs),
            "avg_views": int(sum(views) / len(views)),
            "max_views": max(views),
            "top_tags": tags,
            "growth_rate": growth_rate,
            "trend_label": trend_label,
        })

    all_avgs = [r["avg_views"] for r in results]
    max_avg_views = max(all_avgs) if all_avgs else 0
    for r in results:
        r["competition"] = calc_competition(r["avg_views"], all_avgs)
        r["opportunity_score"] = calc_opportunity_score(r, max_avg_views)
        r["content_angle"] = suggest_angle(
            r["keyword"],
            r["top_tags"],
            r["trend_label"],
            r["competition"],
        )
    return results


def ranked_results(results):
    return sorted(
        results,
        key=lambda r: (r["opportunity_score"], r["growth_rate"], r["avg_views"]),
        reverse=True,
    )


def make_top5(results):
    reasons = {
        "🟢 낮음": "경쟁 낮고 조회수 안정적 — 신규 진입 적합",
        "🟡 보통": "중간 경쟁 — 차별화 콘텐츠로 진입 가능",
        "🔴 높음": "경쟁 치열 — 롱테일 키워드 조합 권장",
    }
    lines = []
    for i, r in enumerate(ranked_results(results)[:5], 1):
        lines.append(
            f"{i}. **{r['keyword']}** — 기회 점수 {r['opportunity_score']}/100, "
            f"{reasons[r['competition']]} (트렌드 {r['trend_label']} {r['growth_rate']:+.1f}%)"
        )
    return "\n".join(lines)


def make_action_plan(results):
    lines = []
    for r in ranked_results(results)[:3]:
        lines.append(f"- **{r['keyword']}**: {r['content_angle']}")
    return "\n".join(lines)


def render_md(results, today):
    header = (
        "# 네이버 블로그 키워드 경쟁 분석 결과\n\n"
        f"분석일: {today} | 키워드 수: {len(results)} | 키워드당 블로그: 5개\n\n---\n"
    )
    table_header = (
        "## 📊 키워드 비교표\n\n"
        "| 키워드 | 블로그 수 | 평균 조회수 | 최고 조회수 | 경쟁 강도 | 트렌드 | 기회 점수 | 자주 쓰인 태그 |\n"
        "|--------|-----------|------------|------------|-----------|--------|-----------|---------------|\n"
    )
    rows = "".join(
        f"| {r['keyword']} | {r['count']} | {r['avg_views']:,} | {r['max_views']:,} | "
        f"{r['competition']} | {r['trend_label']} {r['growth_rate']:+.1f}% | "
        f"{r['opportunity_score']}/100 | {r['top_tags']} |\n"
        for r in ranked_results(results)
    )
    top5_section = f"\n## ⭐ 추천 키워드 Top 5\n\n{make_top5(results)}\n"
    action_section = f"\n## 🧭 콘텐츠 실행 아이디어\n\n{make_action_plan(results)}\n"
    footer = (
        "\n---\n\n"
        "> ⚠️ 이 결과는 mock data 기반입니다. 실제 네이버 검색 데이터가 아닙니다.\n"
        "> opportunity_report.csv에도 같은 분석 결과가 저장됩니다.\n"
    )
    return header + table_header + rows + top5_section + action_section + footer


def write_csv(results, path="opportunity_report.csv"):
    fieldnames = [
        "keyword",
        "count",
        "avg_views",
        "max_views",
        "competition",
        "trend_label",
        "growth_rate",
        "opportunity_score",
        "top_tags",
        "content_angle",
    ]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in ranked_results(results):
            writer.writerow({k: row[k] for k in fieldnames})


def main():
    data = load_data()
    results = analyze(data)
    today = datetime.today().strftime("%Y-%m-%d")
    md = render_md(results, today)
    with open("result.md", "w", encoding="utf-8") as f:
        f.write(md)
    write_csv(results)
    print("result.md 생성 완료")
    print("opportunity_report.csv 생성 완료")
    print(md)


if __name__ == "__main__":
    main()
