---
name: report-generator
description: 蓄積された社員インサイトから経営者向けの週次レポートを生成する。レポート要求時にロードする。
---

# レポート生成スキル

## いつ使うか

- 経営者から「レポートを見せて」「今週のまとめは？」と依頼された時
- 定期レポート生成が要求された時

## 手順

### Step 1: データ取得

以下のPythonコードを実行して、蓄積されたインサイトデータを取得する:

```python
import json
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter

filepath = Path("/Users/seiiji/google_ai_agent_hackason/executive-bridge/data/insights.json")

if not filepath.exists():
    print("No insights data found.")
else:
    data = json.loads(filepath.read_text())
    # 直近7日間のデータをフィルタ
    cutoff = (datetime.now() - timedelta(days=7)).isoformat()
    recent = [d for d in data if d["timestamp"] >= cutoff]

    print(f"Total insights: {len(data)}")
    print(f"Recent (7 days): {len(recent)}")
    print()

    # カテゴリ別集計
    categories = Counter(d["category"] for d in recent)
    print("By category:")
    for cat, count in categories.most_common():
        print(f"  {cat}: {count}")

    # センチメント集計
    sentiments = Counter(d["sentiment"] for d in recent)
    print(f"\nBy sentiment:")
    for sent, count in sentiments.most_common():
        print(f"  {sent}: {count}")

    # カテゴリ別の詳細
    print("\n--- Details by category ---")
    by_cat = {}
    for d in recent:
        by_cat.setdefault(d["category"], []).append(d)

    for cat, items in sorted(by_cat.items()):
        print(f"\n## {cat} ({len(items)}件)")
        for item in items:
            print(f"  - [{item['sentiment']}] {item['summary']}")
            print(f"    原文: {item['employee_message'][:100]}")
```

### Step 2: レポート作成

`references/report-template.md` を読み込み、そのフォーマットに従ってレポートを作成する。

### Step 3: レポート出力

取得したデータを元に、経営者が読みやすい日本語のレポートを生成する。
