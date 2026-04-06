"""インサイト分類エージェント

社員の発言を分類し、JSONファイルに蓄積する。
root_agent から AgentTool として呼び出される。
"""

import json
import uuid
from datetime import datetime
from pathlib import Path

from google.adk import Agent
from google.adk.tools import ToolContext

DATA_DIR = Path(__file__).parent.parent.parent / "data"
INSIGHTS_FILE = DATA_DIR / "insights.json"


def save_insight(
    employee_message: str,
    summary: str,
    category: str,
    sentiment: str,
    tool_context: ToolContext,
) -> dict:
    """社員の発言を分類してJSONファイルに保存する。

    Args:
        employee_message: 社員の元の発言。
        summary: 発言の要約（1-2文）。
        category: 分類カテゴリ。issue, improvement_idea, new_business_idea, question, praise, concern のいずれか。
        sentiment: センチメント。positive, negative, neutral, mixed のいずれか。
    """
    DATA_DIR.mkdir(exist_ok=True)

    insight = {
        "id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "employee_id": tool_context.state.get("user_id", "anonymous"),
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

    return {"status": "saved", "id": insight["id"], "category": category}


CLASSIFIER_INSTRUCTION = """\
あなたはインサイト分類エージェントです。
社員の発言を受け取り、適切に分類して save_insight ツールで保存してください。

## 分類カテゴリ
- issue: 課題・問題・プロセスへの不満（例:「デプロイに3時間かかる」）
- improvement_idea: 既存プロセスの改善提案（例:「週次ミーティングを隔週にしたい」）
- new_business_idea: 新規事業・新製品のアイデア（例:「サブスクを法人展開できないか」）
- question: 方針・意思決定への質問（例:「なぜリモート方針を変更するのか」）
- praise: 称賛・肯定的フィードバック（例:「新しい開発フローが効率的」）
- concern: 懸念・リスクの指摘（例:「競合の動きが速くて心配」）

## センチメント
- positive / negative / neutral / mixed

## ルール
- summary は日本語で1-2文に要約する
- 1つの発言に複数のインサイトがある場合、それぞれ別々に保存する
- 必ず save_insight ツールを呼び出して保存を完了すること
"""


classify_insight_agent = Agent(
        model="gemini-3-flash-preview",
        name="classify_insight",
        description="社員の発言を課題・アイデア等に分類しJSONに保存する。社員がフィードバック・課題・アイデア・懸念を共有した時に使う。",
        instruction=CLASSIFIER_INSTRUCTION,
        tools=[save_insight],
)
