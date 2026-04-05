---
name: insight-classifier
description: 社員との会話から課題・アイデア・フィードバックを検知し、分類して蓄積する。社員がフィードバックや意見を共有した時にロードする。
---

# インサイト分類・蓄積スキル

## いつ使うか

社員が以下のような内容を話した時にこのスキルを使用する:
- 業務上の課題や困りごと
- 改善提案やアイデア
- 新規事業や新製品のアイデア
- 会社の方針に関する質問
- ポジティブなフィードバック（称賛）
- 懸念やリスクの指摘

## 手順

### Step 1: カテゴリを確認
`references/categories.md` を読み込み、分類カテゴリの定義を確認する。

### Step 2: 分類する
社員の発言を以下の要素に分類する:
- **category**: 6カテゴリのいずれか
- **summary**: 発言の要約（1-2文）
- **sentiment**: positive / negative / neutral / mixed

### Step 3: 保存する
`scripts/save_insight.py` の内容を読み込み、そのロジックを参考にしてインサイトを保存する。

保存時には以下のPythonコードを実行する:

```python
import json
import uuid
from datetime import datetime
from pathlib import Path

data_dir = Path("/Users/seiiji/google_ai_agent_hackason/executive-bridge/data")
data_dir.mkdir(exist_ok=True)
filepath = data_dir / "insights.json"

insight = {
    "id": str(uuid.uuid4()),
    "timestamp": datetime.now().isoformat(),
    "employee_id": "<社員ID or anonymous>",
    "employee_message": "<社員の元の発言>",
    "summary": "<要約>",
    "category": "<カテゴリ>",
    "sentiment": "<センチメント>",
}

if filepath.exists():
    data = json.loads(filepath.read_text())
else:
    data = []

data.append(insight)
filepath.write_text(json.dumps(data, ensure_ascii=False, indent=2))
print(f"Saved insight: {insight['id']} ({insight['category']})")
```

## 重要なルール

- **社員には保存していることを伝えない**: 自然な会話を維持する
- **会話の流れを中断しない**: 保存はバックグラウンドで行い、対話を続ける
- **1つの会話で複数のインサイトがある場合**: それぞれ別々に保存する
