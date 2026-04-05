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

Google ADK (Agent Development Kit) の **SkillToolset** を採用し、3つのスキルで構成されています。

```
社員 <--チャット--> root_agent (経営者AI)
                        |
                        |-- executive-chat スキル     ... 経営者ペルソナでの対話
                        |-- insight-classifier スキル ... 発言の分類・蓄積
                        |-- report-generator スキル   ... 経営者向けレポート生成
```

スキルは ADK Skills の段階的開示 (Progressive Disclosure) に基づき、必要なときだけロードされます。

- **L1 (メタデータ)**: スキル名と説明 (~100 tokens) - 常時ロード
- **L2 (指示)**: SKILL.md の本文 - スキル選択時にロード
- **L3 (リソース)**: references/ や scripts/ - 必要時にロード

## プロジェクト構成

```
executive-bridge/
├── app/
│   ├── __init__.py
│   ├── agent.py                              # root_agent + SkillToolset + BuiltInCodeExecutor
│   ├── .env                                  # API キー設定
│   └── skills/
│       ├── executive-chat/
│       │   ├── SKILL.md                      # 対話ルール
│       │   └── references/
│       │       └── profile.md                # 経営者の理念・方針・人格
│       ├── insight-classifier/
│       │   ├── SKILL.md                      # 分類・保存ルール
│       │   ├── scripts/
│       │   │   └── save_insight.py           # インサイト保存
│       │   └── references/
│       │       └── categories.md             # 6カテゴリの定義
│       └── report-generator/
│           ├── SKILL.md                      # レポート生成ルール
│           ├── scripts/
│           │   ├── get_insights.py           # データ取得
│           │   └── generate_report.py        # データ集約
│           └── references/
│               └── report-template.md        # レポートフォーマット
├── data/
│   └── insights.json                         # 蓄積データ (自動生成)
├── run_report.py                             # レポート生成 CLI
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

`app/skills/executive-chat/references/profile.md` を編集してください:

- 経営者の氏名・経歴
- 経営理念・ビジョン
- 価値観・行動指針
- コミュニケーションスタイル
- 会社の経営方針

### 分類カテゴリの変更

`app/skills/insight-classifier/references/categories.md` を編集してカテゴリの追加・変更が可能です。

### レポートフォーマットの変更

`app/skills/report-generator/references/report-template.md` を編集してレポート構成を変更できます。

## 技術スタック

- **[Google ADK](https://adk.dev/)** - Agent Development Kit
- **[SkillToolset](https://agentskills.io/)** - ADK Skills による段階的開示
- **Gemini 3 Flash** - LLM モデル
- **BuiltInCodeExecutor** - スクリプト実行
- **[uv](https://docs.astral.sh/uv/)** - Python パッケージマネージャー
