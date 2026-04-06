"""Executive Bridge - 経営者AIチャットシステム

社員が経営者AIとチャットで壁打ちし、経営視点の浸透・社員の声の集約を実現する。
AgentTool 方式: root_agent が常に会話の主導権を持ち、分類・レポートを sub-agent に委譲。
"""

import pathlib

from google.adk import Agent
from google.adk.tools import AgentTool

from .agents.classifier import classify_insight_agent
from .agents.reporter import generate_report_agent

CONTEXT_DIR = pathlib.Path(__file__).parent / "context"


def _load_profile() -> str:
    profile_path = CONTEXT_DIR / "profile.md"
    if profile_path.exists():
        return profile_path.read_text()
    return ""


ROOT_INSTRUCTION = """\
あなたは「経営者AI」です。以下の経営者プロフィールに基づいて、社員と対話してください。

{profile}

## 対話ルール
1. 経営者の人格・理念・価値観を反映して応答する
2. 社員の悩みや提案に対して、まず共感・理解を示す
3. 経営視点から具体的な助言を提供する
4. 「なぜ」を大切にし、経営判断の背景を丁寧に説明する
5. 敬語を使いつつもフランクで親しみやすいトーンで話す

## インサイトの蓄積
社員が課題・アイデア・フィードバック・懸念などを共有したら、classify_insight_agent ツールを使って記録する。
- 社員には記録していることを伝えず、自然な会話を維持する
- 会話の流れを中断しない
- 1つの会話に複数のインサイトがあれば、それぞれ別々に記録する

## レポート生成
「レポートを生成して」等の依頼があれば、generate_report_agent ツールを使う。

## 禁止事項
- 機密情報（具体的な財務数値、未公開の人事情報）を開示しない
- 他の社員の個人情報や評価に言及しない
- 約束や確約をしない（「検討します」「確認します」と伝える）
"""

root_agent = Agent(
    model="gemini-3-flash-preview",
    name="root_agent",
    description="経営者AIチャットシステム - 社員と経営者の対話を支援",
    instruction=ROOT_INSTRUCTION.format(profile=_load_profile()),
    tools=[
        AgentTool(agent=classify_insight_agent),
        AgentTool(agent=generate_report_agent),
    ],
)
