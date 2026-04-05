"""週次レポート生成CLIスクリプト

ADK Runner を使って経営者AIにレポート生成を依頼する。
cron 等で定期実行可能。

使用方法:
    uv run python run_report.py
"""

import asyncio

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent


async def main():
    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name="executive-bridge",
        session_service=session_service,
    )
    session = await session_service.create_session(
        app_name="executive-bridge",
        user_id="executive",
    )

    message = types.Content(
        role="user",
        parts=[types.Part.from_text(text="直近7日間の社員インサイトをもとに、週次経営レポートを生成してください。")],
    )

    print("=" * 60)
    print("週次経営レポート生成中...")
    print("=" * 60)

    async for event in runner.run_async(
        user_id="executive",
        session_id=session.id,
        new_message=message,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "text") and part.text:
                    print(part.text)


if __name__ == "__main__":
    asyncio.run(main())
