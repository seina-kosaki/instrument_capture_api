---
description: "pyproject.toml、YAML/JSON実行時設定、依存関係グループ、.env.exampleを変更するときに使用する。uv、秘密情報の保護、Pythonの起動設定を定める。"
applyTo: ["pyproject.toml", ".env.example", "configs/**/*.yaml", "configs/**/*.yml", "configs/**/*.json"]
---
# Pythonプロジェクトの設定

- 依存関係と環境の管理には `uv` を使い、用途に合った依存関係グループへ `uv add` でパッケージを追加します。
- 外部ライブラリは、可能な限り提供元を確認できる公開パッケージやホイールを使い、GitHubリポジトリをcloneせずに利用します。適切な配布物がない場合は、代替方法を示してユーザーに確認します。
- このPCのCUDA環境に必要な `pyproject.toml` の `[[tool.uv.index]]` と `[tool.uv.sources]` は変更・削除しません。PyTorchを追加するときも既存の指定を維持してから `uv sync` を実行します。
- Ruff、Mypy、pytestの開発依存関係と設定は `pyproject.toml` に集約します。別の `ruff.toml` や `mypy.toml` は作成せず、設定変更時も同ファイルを更新します。
- 開発依存関係は `dev` グループに追加します。新しい環境では `uv sync` で開発依存関係も含めて同期します。
- 新しい実行時設定は `configs/` 以下のYAMLに置き、各項目の用途をコメントで説明します。小規模な設定はまとめ、責務または変更頻度に応じて分割します。
- clone元のコードがJSON設定を使用している場合は既存JSONを維持できます。新しく追加する設定項目はYAMLに置き、既存JSONの項目へ無理に混在させません。
- 秘密値は `.env` に置き、秘密値を含む `.env` ファイルをGit管理対象から除外します。`.env.example` には変数名とプレースホルダーだけを記載します。
- アプリケーションの起動にCLI引数やサブコマンドを要求せず、設定はファイルから読み込みます。`argparse`、`click`、`typer` を追加せず、実行ごとのモードやログ名も要求しません。
- `src/main.py` または `backend/src/main.py` をPythonファイルとして直接実行できるエントリーポイントにし、VS Codeで対象ファイルを開いてF5実行・デバッグできるようにします。VS Codeではuv管理のプロジェクト環境をPythonインタープリターに選択します。プロジェクト固有の `launch.json` は原則作成しません。
