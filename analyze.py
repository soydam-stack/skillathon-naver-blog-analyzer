import json
import csv
from collections import Counter
from datetime import datetime

REPORT_FILES = ("result.md", "opportunity_report.csv")

# ── 데이터 로드 ──────────────────────────────────────────────────────────────

def load_data(path="mock_blogs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

# ── 핵심 지표 계산 ────────────────────────────────────────────────────────────

def calc_avg_views(blogs):
    return int(sum(b["views"] for b in blogs) / len(blogs))

def calc_engagement_rate(blogs):
    total_views = sum(b["views"] for b in blogs)
    total_engage = sum(b.get("likes", 0) + b.get("comments", 0) for b in blogs)
    return round(total_engage / total_views * 100, 2) if total_views else 0

def calc_competition(avg_views, all_avgs):
    sorted_avgs = sorted(all_avgs)
    n = len(sorted_avgs)
    low = sorted_avgs[n // 3]
    high = sorted_avgs[(2 * n) // 3]
    if avg_views >= high:
        return "🟢 낮음"
    elif avg_views >= low:
        return "🟡 보통"
    return "🔴 높음"

def calc_trend(monthly_interest):
    if len(monthly_interest) < 2:
        return "데이터 부족", 0
    growth = round((monthly_interest[-1] - monthly_interest[0]) / monthly_interest[0] * 100, 1)
    if growth >= 15:
        label = "📈 급성장"
    elif growth >= 5:
        label = "↗ 상승"
    elif growth >= -5:
        label = "→ 보합"
    else:
        label = "↘ 하락"
    return label, growth

def calc_opportunity_score(competition, avg_views, trend_growth, all_avgs):
    max_avg = max(all_avgs)
    comp_score = {"🟢 낮음": 40, "🟡 보통": 20, "🔴 높음": 5}[competition]
    demand_score = int(avg_views / max_avg * 35)
    trend_score = min(25, max(0, int(trend_growth / 2) + 12))
    return comp_score + demand_score + trend_score

# ── 롱테일 키워드 추천 ────────────────────────────────────────────────────────

def suggest_longtail(keyword, blogs, competition):
    all_tags = [tag for b in blogs for tag in b.get("tags", [])]
    keyword_parts = set(keyword.split())
    extra_tags = [t for t, _ in Counter(all_tags).most_common(10) if t not in keyword_parts][:5]

    longtails = []
    for tag in extra_tags[:3]:
        longtails.append(f"{keyword} {tag}")

    if competition == "🔴 높음":
        content_types = Counter(b.get("content_type", "") for b in blogs)
        rare_type = [t for t, _ in content_types.most_common()[::-1] if t]
        if rare_type:
            longtails.append(f"{keyword} {rare_type[0]}")

    return longtails[:4]

# ── 콘텐츠 갭 분석 ────────────────────────────────────────────────────────────

def find_content_gap(keyword, blogs):
    content_types = Counter(b.get("content_type", "") for b in blogs)
    all_types = {"리스트형", "후기형", "정보형"}
    covered = set(content_types.keys())
    missing = all_types - covered

    low_covered = [t for t, cnt in content_types.items() if cnt == 1]
    gaps = []

    if missing:
        for t in missing:
            gaps.append(f"'{t}' 포맷 — 경쟁 글 없음 (블루오션)")
    for t in low_covered:
        gaps.append(f"'{t}' 포맷 — 1개뿐 (진입 여지)")

    return gaps[:3] if gaps else ["주요 포맷 모두 커버됨 — 차별화 각도 필요"]

# ── 콘텐츠 각도 제안 ─────────────────────────────────────────────────────────

def suggest_angle(competition, trend_label, engagement_rate):
    if "급성장" in trend_label and competition == "🟢 낮음":
        return "지금 바로 선점 — 트렌드 초입, 경쟁자 적음"
    elif "급성장" in trend_label and competition == "🔴 높음":
        return "롱테일 + 니치 각도 — 대형 키워드는 피하고 세부 타겟 공략"
    elif "하락" in trend_label:
        return "시즌성 콘텐츠로 접근 — 검색량 회복 시점에 재발행"
    elif engagement_rate > 5:
        return "독자 참여 유도형 콘텐츠 — 댓글·공감 비율이 높은 주제"
    else:
        return "정보 밀도 높은 가이드형 — 롱폼 콘텐츠로 신뢰도 확보"

# ── 시각화 ────────────────────────────────────────────────────────────────────

def ascii_bar(value, max_value, width=20):
    filled = int(value / max_value * width) if max_value else 0
    return "█" * filled + "░" * (width - filled)

# ── 마크다운 렌더링 ──────────────────────────────────────────────────────────

def render_md(results, today, dataset_version):
    lines = []

    lines += [
        f"# 네이버 블로그 키워드 경쟁 분석 리포트",
        f"",
        f"분석일: {today} | 데이터셋: v{dataset_version} | 키워드 수: {len(results)} | 키워드당 블로그: 5개",
        f"",
        f"> 이 리포트는 **mock data** 기반입니다. 실제 네이버 검색 데이터가 아닙니다.",
        f"",
        f"---",
        f"",
    ]

    # 요약 카드
    best = max(results, key=lambda r: r["opportunity_score"])
    risky = min(results, key=lambda r: r["opportunity_score"])
    lines += [
        f"## 🗂 요약",
        f"",
        f"| | 키워드 | 기회 점수 |",
        f"|---|--------|-----------|",
        f"| 🥇 최우선 공략 | **{best['keyword']}** | {best['opportunity_score']}점 |",
        f"| ⚠️ 진입 주의 | {risky['keyword']} | {risky['opportunity_score']}점 |",
        f"",
        f"---",
        f"",
    ]

    # 비교표
    lines += [
        f"## 📊 키워드 비교표",
        f"",
        f"| 키워드 | 평균 조회수 | 참여율 | 경쟁 강도 | 트렌드 | 기회 점수 |",
        f"|--------|------------|--------|-----------|--------|-----------|",
    ]
    for r in results:
        lines.append(
            f"| {r['keyword']} | {r['avg_views']:,} | {r['engagement_rate']}% "
            f"| {r['competition']} | {r['trend_label']} ({r['trend_growth']:+.1f}%) | **{r['opportunity_score']}** |"
        )

    # 기회 점수 시각화
    max_score = max(r["opportunity_score"] for r in results)
    lines += [
        f"",
        f"### 기회 점수 시각화",
        f"",
        f"```",
    ]
    for r in results:
        bar = ascii_bar(r["opportunity_score"], max_score)
        lines.append(f"{r['keyword']:<12} {bar} {r['opportunity_score']}점")
    lines += [f"```", f""]

    lines += [f"---", f""]

    # 키워드별 상세
    lines += [f"## 🔍 키워드별 상세 분석", f""]
    for r in results:
        lines += [
            f"### {r['keyword']}",
            f"",
            f"**기회 점수 {r['opportunity_score']}점** | {r['competition']} | {r['trend_label']}",
            f"",
            f"**콘텐츠 각도**: {r['angle']}",
            f"",
            f"**추천 롱테일 키워드**",
        ]
        for lt in r["longtails"]:
            lines.append(f"- `{lt}`")

        lines += [f"", f"**콘텐츠 갭 (경쟁사가 안 다룬 소재)**"]
        for gap in r["gaps"]:
            lines.append(f"- {gap}")

        lines += [f""]

    lines += [f"---", f""]

    # 추천 키워드 Top 5
    ranked = sorted(results, key=lambda r: r["opportunity_score"], reverse=True)
    lines += [f"## ⭐ 추천 키워드 Top {min(5, len(ranked))}", f""]
    reasons = {
        "🟢 낮음": "경쟁 낮음 — 신규 진입 적합",
        "🟡 보통": "중간 경쟁 — 차별화로 진입 가능",
        "🔴 높음": "경쟁 치열 — 롱테일 조합 필수",
    }
    for i, r in enumerate(ranked[:5], 1):
        lines.append(
            f"{i}. **{r['keyword']}** (기회 점수 {r['opportunity_score']}점) — "
            f"{reasons[r['competition']]}, {r['trend_label']}"
        )

    lines += [f"", f"---", f""]

    # 전략 브리핑
    top3 = [r["keyword"] for r in ranked[:3]]
    lines += [
        f"## 📋 전략 브리핑",
        f"",
        f"1. **즉시 공략** — {top3[0]}: 기회 점수 1위, 롱테일 키워드로 첫 글 발행 권장",
        f"2. **2주 내 발행** — {top3[1] if len(top3) > 1 else '-'}: 트렌드 상승세, 정보형 포맷 선점",
        f"3. **월간 모니터링** — {top3[2] if len(top3) > 2 else '-'}: 경쟁 변동 추이 관찰 후 진입 결정",
        f"",
        f"> **다음 단계**: `mock_blogs.json`에 타겟 키워드를 추가하고 재분석을 실행하세요.",
        f"",
        f"---",
        f"",
        f"> ⚠️ 이 리포트는 mock data 기반입니다. 실제 네이버 블로그 통계가 아닙니다.",
    ]

    return "\n".join(lines)

# ── CSV 출력 ──────────────────────────────────────────────────────────────────

def write_csv(results, dataset_version, path="opportunity_report.csv"):
    fieldnames = [
        "데이터셋버전", "키워드", "평균조회수", "참여율(%)", "경쟁강도",
        "트렌드", "성장률(%)", "기회점수", "추천롱테일", "콘텐츠갭"
    ]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow({
                "데이터셋버전": dataset_version,
                "키워드": r["keyword"],
                "평균조회수": r["avg_views"],
                "참여율(%)": r["engagement_rate"],
                "경쟁강도": r["competition"],
                "트렌드": r["trend_label"],
                "성장률(%)": r["trend_growth"],
                "기회점수": r["opportunity_score"],
                "추천롱테일": " / ".join(r["longtails"]),
                "콘텐츠갭": " / ".join(r["gaps"]),
            })

# ── 메인 ─────────────────────────────────────────────────────────────────────

def main():
    data = load_data()
    dataset_version = data.get("dataset_version", "1.0")
    kw_data_list = data["keywords"]

    # 1차 패스: 집계 지표 계산
    temp = []
    for kd in kw_data_list:
        blogs = kd["blogs"]
        avg_views = calc_avg_views(blogs)
        trend_label, trend_growth = calc_trend(kd.get("monthly_search_interest", []))
        temp.append({
            "keyword": kd["keyword"],
            "blogs": blogs,
            "avg_views": avg_views,
            "engagement_rate": calc_engagement_rate(blogs),
            "trend_label": trend_label,
            "trend_growth": trend_growth,
            "monthly_search_interest": kd.get("monthly_search_interest", []),
        })

    all_avgs = [t["avg_views"] for t in temp]

    # 2차 패스: 상대 지표 계산
    results = []
    for t in temp:
        competition = calc_competition(t["avg_views"], all_avgs)
        opportunity_score = calc_opportunity_score(
            competition, t["avg_views"], t["trend_growth"], all_avgs
        )
        results.append({
            **t,
            "competition": competition,
            "opportunity_score": opportunity_score,
            "longtails": suggest_longtail(t["keyword"], t["blogs"], competition),
            "gaps": find_content_gap(t["keyword"], t["blogs"]),
            "angle": suggest_angle(competition, t["trend_label"], t["engagement_rate"]),
        })

    today = datetime.today().strftime("%Y-%m-%d")
    md = render_md(results, today, dataset_version)

    with open("result.md", "w", encoding="utf-8") as f:
        f.write(md)

    write_csv(results, dataset_version)

    print("✅ result.md 생성 완료")
    print("✅ opportunity_report.csv 생성 완료")
    print(f"\n키워드 {len(results)}개 분석 완료")
    for r in sorted(results, key=lambda x: x["opportunity_score"], reverse=True):
        print(f"  {r['keyword']:<14} 기회 점수: {r['opportunity_score']}점  {r['competition']}")


if __name__ == "__main__":
    main()
