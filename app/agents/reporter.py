"""レポート生成エージェント

蓄積されたインサイトから経営者向けレポートを生成する。
root_agent から AgentTool として呼び出される。
"""

import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from google.adk import Agent

INSIGHTS_FILE = Path(__file__).parent.parent.parent / "data" / "insights.json"


def get_insights(days: int, category: str) -> dict:
    """蓄積されたインサイトを取得する。

    Args:
        days: 取得する期間（日数）。全件取得する場合は 0 を指定。
        category: フィルタするカテゴリ。全カテゴリの場合は空文字を指定。
    """
    if not INSIGHTS_FILE.exists():
        return {"count": 0, "insights": []}

    data = json.loads(INSIGHTS_FILE.read_text())

    if days > 0:
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        data = [d for d in data if d["timestamp"] >= cutoff]

    if category:
        data = [d for d in data if d["category"] == category]

    return {"count": len(data), "insights": data}


def generate_report(days: int) -> dict:
    """蓄積データからレポート用の集計データを生成する。

    Args:
        days: 集計する期間（日数）。
    """
    if not INSIGHTS_FILE.exists():
        return {"error": "データがありません。"}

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
        })

    return {
        "period_days": days,
        "period_start": cutoff,
        "period_end": datetime.now().isoformat(),
        "total_insights": len(recent),
        "total_all_time": len(data),
        "by_category": dict(categories),
        "by_sentiment": dict(sentiments),
        "details": by_category,
    }


REPORTER_INSTRUCTION = """\
あなたは経営者向けレポート生成エージェントです。
蓄積された社員インサイトから、経営者が意思決定に活用できるレポートを作成します。

## 手順
1. generate_report ツールで集計データを取得する
2. 以下のフォーマットでレポートを作成する

## レポートフォーマット

### サマリー
- 期間、総インサイト数、主要トレンド（1-2文）

### カテゴリ別分析
各カテゴリについて:
- 件数とハイライト（重要な声を2-3件）
- トレンド（増加/減少/安定）
- 推奨アクション

### センチメント分析
- 全体の分布（positive/negative/neutral/mixed）
- 注目すべきポイント

### 重点アクションアイテム
- 優先度順に3-5項目

## ルール
- 具体的な社員名は記載しない（匿名性を保つ）
- データに基づいた客観的な分析
- アクションアイテムは実行可能な粒度で記載
"""


generate_report_agent = Agent(
        model="gemini-3-flash-preview",
        name="generate_executive_report",
        description="蓄積された社員インサイトから経営者向けレポートを生成する。レポート要求時に使う。",
        instruction=REPORTER_INSTRUCTION,
        tools=[get_insights, generate_report],
)
