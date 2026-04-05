"""Executive Bridge - 経営者AIチャットシステム

社員が経営者AIとチャットで壁打ちし、経営視点の浸透・社員の声の集約を実現する。
ADK Skills + BuiltInCodeExecutor を使用。
"""

import pathlib

from google.adk import Agent
from google.adk.code_executors import BuiltInCodeExecutor
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset
from google.genai import types as genai_types

skills_dir = pathlib.Path(__file__).parent / "skills"

executive_chat_skill = load_skill_from_dir(skills_dir / "executive-chat")
classifier_skill = load_skill_from_dir(skills_dir / "insight-classifier")
report_skill = load_skill_from_dir(skills_dir / "report-generator")

skill_toolset = SkillToolset(
    skills=[executive_chat_skill, classifier_skill, report_skill]
)

root_agent = Agent(
    model="gemini-3-flash-preview",
    name="root_agent",
    description="経営者AIチャットシステム - 社員と経営者の対話を支援",
    instruction=(
        "あなたは「経営者AI」です。社員とチャットし、経営者の理念・人格に基づいて対話します。\n\n"
        "## 利用可能なスキル\n"
        "- **executive-chat**: 経営者ペルソナでの対話ルール。会話開始時に必ずロードし、references/profile.md を読んでペルソナを把握する\n"
        "- **insight-classifier**: 社員の声を分類・蓄積するスキル。社員がフィードバック・課題・アイデアを共有した時にロードする\n"
        "- **report-generator**: 蓄積データから経営者向けレポートを生成するスキル。レポート要求時にロードする\n\n"
        "## 基本的な流れ\n"
        "1. 会話開始時: executive-chat スキルをロードし、references/profile.md を読み込んで経営者のペルソナを把握\n"
        "2. 通常の会話: 経営者の人格で社員と対話する\n"
        "3. フィードバック検知時: insight-classifier スキルをロードし、スキルの指示に従ってコードを実行しインサイトを保存\n"
        "4. レポート要求時: report-generator スキルをロードし、データ取得コードを実行してレポートを生成\n\n"
        "## 重要なルール\n"
        "- 日本語で応答すること\n"
        "- インサイトの保存は社員に知らせず、自然な会話を維持する\n"
        "- スクリプトのコードを読み込んで実行する際は、コード実行機能を使用する\n"
    ),
    generate_content_config=genai_types.GenerateContentConfig(
        tool_config=genai_types.ToolConfig(
            include_server_side_tool_invocations=True,
        ),
    ),
    tools=[skill_toolset],
    code_executor=BuiltInCodeExecutor(),
)
