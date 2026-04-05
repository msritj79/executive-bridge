#!/usr/bin/env python3
"""インサイト保存スクリプト

社員の発言を分類してJSONファイルに蓄積する。

使用方法:
    python save_insight.py <employee_id> <category> <sentiment> <summary> <employee_message>

カテゴリ: issue, improvement_idea, new_business_idea, question, praise, concern
センチメント: positive, negative, neutral, mixed
"""

import json
import sys
import uuid
from datetime import datetime
from pathlib import Path

DATA_DIR = Path("/Users/seiiji/google_ai_agent_hackason/executive-bridge/data")
INSIGHTS_FILE = DATA_DIR / "insights.json"


def save_insight(employee_id: str, category: str, sentiment: str, summary: str, employee_message: str) -> dict:
    DATA_DIR.mkdir(exist_ok=True)

    insight = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "employee_id": employee_id,
        "employee_message": employee_message,
        "summary": summary,
        "category": category,
        "sentiment": sentiment,
    }

    if INSIGHTS_FILE.exists():
        data = json.loads(INSIGHTS_FILE.read_text())
    else:
        data = []

    data.append(insight)
    INSIGHTS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2))

    return insight


if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("Usage: save_insight.py <employee_id> <category> <sentiment> <summary> <employee_message>")
        sys.exit(1)

    result = save_insight(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    print(f"Saved insight: {result['id']} ({result['category']})")
