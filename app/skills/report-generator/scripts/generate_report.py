#!/usr/bin/env python3
"""レポートデータ集約スクリプト

蓄積されたインサイトをカテゴリ別に集計し、レポート生成用のデータを出力する。

使用方法:
    python generate_report.py [--days N]
"""

import json
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

INSIGHTS_FILE = Path("/Users/seiiji/google_ai_agent_hackason/executive-bridge/data/insights.json")


def generate_report_data(days: int = 7) -> dict:
    if not INSIGHTS_FILE.exists():
        return {"error": "No insights data found."}

    data = json.loads(INSIGHTS_FILE.read_text())
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    recent = [d for d in data if d["timestamp"] >= cutoff]

    categories = Counter(d["category"] for d in recent)
    sentiments = Counter(d["sentiment"] for d in recent)

    by_category = {}
    for d in recent:
        by_category.setdefault(d["category"], []).append({
            "summary": d["summary"],
            "sentiment": d["sentiment"],
            "employee_message": d["employee_message"],
            "timestamp": d["timestamp"],
        })

    return {
        "period_days": days,
        "period_end": datetime.now().isoformat(),
        "period_start": (datetime.now() - timedelta(days=days)).isoformat(),
        "total_insights": len(recent),
        "total_all_time": len(data),
        "by_category": {k: {"count": v, "items": by_category.get(k, [])} for k, v in categories.items()},
        "sentiment_distribution": dict(sentiments),
    }


if __name__ == "__main__":
    days = 7
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--days" and i + 1 < len(args):
            days = int(args[i + 1])
            i += 2
        else:
            i += 1

    report = generate_report_data(days=days)
    print(json.dumps(report, ensure_ascii=False, indent=2))
