# プロジェクト共通指示

- ユーザーが別の言語を指定しない限り、質問・説明・通知・作業結果の報告は日本語で行う。
- コード生成時のコメント、インラインコメント、Python docstring、設定ファイルの用途説明は日本語を標準とする。既存コードの記述言語やユーザーから明示された言語がある場合はそれを優先し、不要なコメントは追加しない。SQL構文、ライブラリAPI、データベース識別子、外部プロトコルで必要な英語文字列は契約上の仕様として残してよい。
- 合意済みの仕様に従い、要件が不明確な場合は実装前に確認する。
- 秘密値は `.env` で管理し、ソースコード・ログ・出力に含めない。Hookは補助手段であり、OS全体のアクセス制御ではない。
- 外部から見えるAPIまたはDB契約を変更する場合は、関連する `docs/contracts/` のMarkdownも同じ変更内で更新する。
- SQLスキーマを文書化する場合は `docs/database/data-dictionary.md` にテーブル単位で整理する。テーブルごとに `## テーブル名` の見出しを作り、その直下に「カラム、SQLite型、NULL可、既定値、制約、意味」のMarkdown表を1つだけ配置する。
- プロジェクト仕様の作成・変更では、実在する `docs/` 以下の関連MarkdownやREADMEなどの既存資料を確認し、必要な文書を判断する。特定の仕様書ファイル名を必須にせず、必要なMarkdown文書は要件合意後に適切な場所へ作成・更新する。既存文書の更新を優先し、内部ディレクトリの追加だけでは仕様書を増やさない。詳細は仕様確認・仕様書作成Agentの指示に従う。
- 仕様を作成する前に、実装・検証・受け入れ判定に必要な項目をすべてユーザー合意済みにする。合意を得られていない要件を推測したり、「未解決事項」として仕様書へ残したりしない。未解決項目がある場合は仕様書を確定せず、具体例または選択肢を示してユーザーに確認する。
- 実装Agentは、実装に必要な仕様と受け入れ条件が合意済みであることを確認してから実装する。仕様に未解決事項、曖昧な入出力、未確定のAPI/DB契約、未合意の設定値が残る場合は実装せず、仕様確認へ戻る。
- 仕様確認・仕様書作成・Python実装・フロントエンド・デバッグ・コード整備では、該当するAgentを使用する。Pythonの作業手順は適用対象のInstructionsに従い、必要な場合だけ関連Skillを使用する。工程の詳細は各Agent・Instructions・Skillに置き、ここへ重ねて記載しない。
- 変更は依頼範囲に絞り、今回の変更と無関係な既存の問題を修正しない。

## プロジェクト構成

- 言語: Python（`.python-version` と `pyproject.toml` の `requires-python` に従う）。
- Pythonのみのプロジェクトは `configs/` と `src/main.py` を基本構成とする。
- フロントエンドを含むプロジェクトは `frontend/src/`、`configs/`、`backend/src/main.py` を基本構成とする。フロントエンドが不要な場合は `frontend/` を作らない。
- Pythonコードはエントリーポイントから追いやすい責務単位に整理し、特定のパッケージ階層を一律に要求しない。
- パッケージとPython環境の管理には `uv` を使用する。依存追加は適用対象のPython設定指示に従う。

## セットアップと検証

```powershell
uv sync
uvx ruff check .
uvx mypy src
uv run pytest -q
```

フロントエンド併用時は `uvx mypy src` の代わりに `uvx mypy backend/src` を実行します。

`.github/instructions/` の対象別指示と `pyproject.toml` の設定に従う。検証が失敗した場合は今回の変更が原因かを切り分け、未解消の失敗を完了報告に明記する。

## 変更・PR

- 新しいロジックには対応するテストを追加する。
- Pythonの公開関数・クラスには有用な型注釈とGoogle style docstringを付ける。
- スキーマ変更がある場合はPR説明に明記する。公開APIを破壊的に変更する場合はその旨を明記する。
- PRタイトルは `<type>: <概要>` 形式とし、説明には変更内容・理由・実行した検証と結果を含める。

## 利用可能なプロジェクトSkills

- [`ai-development`](./skills/ai-development/SKILL.md): AI学習・評価・推論の設計や実装。
- [`external-contract-review`](./skills/external-contract-review/SKILL.md): 外部プロジェクト契約と `docs/contracts/` の照合。
- [`ui-design-interview`](./skills/ui-design-interview/SKILL.md): React / TypeScript UIの設計ヒアリング。
