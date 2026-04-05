#!/usr/bin/env python3
"""インサイト取得スクリプト

蓄積されたインサイトデータを取得・フィルタリングする。

使用方法:
    python get_insights.py [--days N] [--category CATEGORY]
"""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

INSIGHTS_FILE = Path("/Users/seiiji/google_ai_agent_hackason/executive-bridge/data/insights.json")


def get_insights(days: int = 7, category: str = "") -> list:
    if not INSIGHTS_FILE.exists():
        return []

    data = json.loads(INSIGHTS_FILE.read_text())
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    filtered = [d for d in data if d["timestamp"] >= cutoff]

    if category:
        filtered = [d for d in filtered if d["category"] == category]

    return filtered


if __name__ == "__main__":
    days = 7
    category = ""

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--days" and i + 1 < len(args):
            days = int(args[i + 1])
            i += 2
        elif args[i] == "--category" and i + 1 < len(args):
            category = args[i + 1]
            i += 2
        else:
            i += 1

    insights = get_insights(days=days, category=category)
    print(json.dumps(insights, ensure_ascii=False, indent=2))
