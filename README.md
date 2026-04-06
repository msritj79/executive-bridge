# Executive Bridge

末端社員がいつでも経営者AIと対話できるチャットシステム。
経営視点の浸透、社員の声の集約、中間管理職の工数削減を実現します。

## 概要

| 機能 | 説明 |
|------|------|
| 経営者AIチャット | 経営者の理念・人格・経営方針をコンテキストに持つAIと壁打ち |
| インサイト自動分類・蓄積 | 社員との会話から課題・アイデア等を自動で分類しJSONに蓄積 |
| 経営者向けレポート生成 | 蓄積データをもとにカテゴリ別の週次レポートを生成 |

## アーキテクチャ

Google ADK の **AgentTool** パターンを採用。root_agent が常に会話の主導権を持ち、分類・レポート生成を sub-agent に委譲します。

```
社員 <--チャット--> root_agent (経営者AI)
                        |
                        |-- AgentTool: classify_insight
                        |   └── save_insight (FunctionTool)
                        |
                        |-- AgentTool: generate_executive_report
                            ├── get_insights (FunctionTool)
                            └── generate_report (FunctionTool)
```

**設計のポイント:**
- root_agent が常に会話を主導 → 社員から見て一貫した経営者の人格
- sub-agent はツールとして呼ばれるだけ → 会話体験を損なわない
- 各 sub-agent のツール数が1-2個 → ツール選択の確実性が高い
- データ操作は FunctionTool → 確定的に動作し、コンテキスト消費が少ない

## プロジェクト構成

```
executive-bridge/
├── app/
│   ├── __init__.py
│   ├── agent.py                # root_agent + AgentTool 定義
│   ├── agents/
│   │   ├── classifier.py      # 分類エージェント + save_insight
│   │   └── reporter.py        # レポートエージェント + get_insights, generate_report
│   ├── context/
│   │   └── profile.md         # 経営者の理念・方針・人格
│   └── .env                   # API キー設定
├── data/
│   └── insights.json          # 蓄積データ (自動生成)
├── run_report.py              # レポート生成 CLI
└── pyproject.toml
```

## セットアップ

### 前提条件

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) パッケージマネージャー
- Google API キー ([Google AI Studio](https://aistudio.google.com/apikey) で取得)

### インストール

```bash
git clone <repository-url>
cd executive-bridge
uv sync
```

### API キーの設定

`app/.env` に Google API キーを設定してください:

```env
GOOGLE_GENAI_USE_VERTEXAI=0
GOOGLE_API_KEY=<your-api-key>
```

## 使い方

### チャットUI (ADK Web)

```bash
uv run adk web app
```

ブラウザで http://127.0.0.1:8000 にアクセスし、`root_agent` を選択してチャットを開始します。

### CLI チャット

```bash
uv run adk run app
```

### レポート生成 CLI

```bash
uv run python run_report.py
```

蓄積されたインサイトをもとに週次経営レポートを標準出力に表示します。

## 分類カテゴリ

社員の発言は以下の6カテゴリに自動分類されます:

| カテゴリ | 説明 | 例 |
|---------|------|-----|
| `issue` | 課題・問題 | 「デプロイに3時間もかかる」 |
| `improvement_idea` | 改善提案 | 「週次ミーティングを隔週にしたい」 |
| `new_business_idea` | 新規事業アイデア | 「サブスクモデルを法人展開できないか」 |
| `question` | 方針への質問 | 「なぜリモート方針を変更するのか」 |
| `praise` | 称賛 | 「新しい開発フローが効率的」 |
| `concern` | 懸念 | 「競合の動きが速くて心配」 |

## カスタマイズ

### 経営者ペルソナの変更

`app/context/profile.md` を編集してください:

- 経営者の氏名・経歴
- 経営理念・ビジョン
- 価値観・行動指針
- コミュニケーションスタイル
- 会社の経営方針

### 分類カテゴリの変更

`app/agents/classifier.py` の `CLASSIFIER_INSTRUCTION` を編集してカテゴリの追加・変更が可能です。

### レポートフォーマットの変更

`app/agents/reporter.py` の `REPORTER_INSTRUCTION` を編集してレポート構成を変更できます。

## 技術スタック

- **[Google ADK](https://adk.dev/)** - Agent Development Kit
- **AgentTool** - sub-agent をツールとして呼び出すパターン
- **Gemini 3 Flash** - LLM モデル
- **[uv](https://docs.astral.sh/uv/)** - Python パッケージマネージャー
