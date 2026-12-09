# セッションメタデータ SQLite データ辞書

## 目的・対象

本APIが作成・利用するセッション単位の `metadata.sqlite3` の現行スキーマと、合意済みのセッションカメラ記録追加仕様を明文化する。追加仕様は実装前である。外部連携SQL、器具マスタ、旧DB移行SQLは対象外。SQL文をAPIレスポンスとして出力する機能を定めるものではない。

- AI開発: いいえ。フロントエンド変更: Yes（既存のReact / TypeScript）。バックエンド/API: Yes（既存のPython / FastAPI）。
- 入力: セッション、宣言、撮影画像、タグなどの既存API処理で得られるデータ。出力: セッションごとのSQLiteファイル。画像ファイル自体はDB外に保存する。
- 保存先の設定とバンドル構成は [README](../../README.md#保存データ)、画像削除時の扱いは[撮影履歴・タグ付け操作・画像削除仕様](../capture-history-tagging-deletion-spec.md#削除対象の保存データ)を参照。
- セッションカメラ記録の動作は[セッションのカメラ情報記録仕様](../camera-session-recording-spec.md)を参照。

各表の「既定値なし」はDDLに `DEFAULT` の指定がないことを示す。「NULL可」はSQLiteのDDL上の可否であり、通常のrowidテーブルにおける明示的な `NOT NULL` のない `TEXT PRIMARY KEY` はNULLを許す。`INTEGER` の真偽値はアプリケーションで0/1として保存するが、DDLに値域制約はない。

## sessions
| カラム | SQLite型 | NULL可 | 既定値 | 制約 | 意味 |
|---|---|---|---|---|---|
| session_id | TEXT | 可 | なし | PRIMARY KEY | セッションID |
| started_at | TEXT | 不可 | なし | NOT NULL | 開始日時 |
| closed_at | TEXT | 可 | なし | なし | 終了日時 |
| operator | TEXT | 可 | なし | なし | 撮影者 |
| location | TEXT | 可 | なし | なし | 撮影場所 |
| lighting | TEXT | 可 | なし | なし | 照明 |
| camera_model | TEXT | 可 | なし | なし | カメラ型番 |
| camera_device_json | TEXT | 可 | なし | なし | 設定ファイルから取得した使用カメラ設定のJSON文字列。新規セッションでは `cameras` をルートキーとし、使用カメラの項目だけを保存する。既存セッションではNULL |
| camera_mount_type | TEXT | 可 | なし | なし | カメラ設置タイプ。新規セッションでは `fixed` または `robot_hand_mounted`。既存セッションではNULL |
| notes | TEXT | 可 | なし | なし | 備考 |

## declarations
| カラム | SQLite型 | NULL可 | 既定値 | 制約 | 意味 |
|---|---|---|---|---|---|
| declaration_id | TEXT | 可 | なし | PRIMARY KEY | 宣言ID |
| session_id | TEXT | 不可 | なし | NOT NULL | 所属セッションID |
| items_json | TEXT | 不可 | なし | NOT NULL | 撮影候補の器具IDと名称の配列を表すJSON |
| created_at | TEXT | 不可 | なし | NOT NULL | 宣言作成日時 |
| confirmed | INTEGER | 不可 | 0 | NOT NULL | 配置確認済みかどうか |
| confirmed_at | TEXT | 可 | なし | なし | 配置確認日時 |
| arrangement_no | INTEGER | 不可 | 1 | NOT NULL | 配置番号 |
| copied_from | TEXT | 可 | なし | なし | コピー元の宣言ID |

## images
| カラム | SQLite型 | NULL可 | 既定値 | 制約 | 意味 |
|---|---|---|---|---|---|
| image_id | TEXT | 可 | なし | PRIMARY KEY | 画像ID |
| declaration_id | TEXT | 不可 | なし | NOT NULL | 所属宣言ID |
| session_id | TEXT | 不可 | なし | NOT NULL | 所属セッションID |
| arrangement_no | INTEGER | 不可 | なし | NOT NULL | 撮影時の配置番号 |
| path | TEXT | 不可 | なし | NOT NULL | RGB画像のデータルートからの相対パス |
| depth_path | TEXT | 可 | なし | なし | 深度画像のデータルートからの相対パス |
| sha256 | TEXT | 可 | なし | なし | RGB画像のSHA-256 |
| width | INTEGER | 可 | なし | なし | RGB画像の幅 |
| height | INTEGER | 可 | なし | なし | RGB画像の高さ |
| content_type | TEXT | 可 | なし | なし | RGB画像のメディアタイプ |
| captured_at | TEXT | 不可 | なし | NOT NULL | 撮影日時 |
| meta_json | TEXT | 可 | なし | なし | スキーマバージョンを含む撮影メタデータのJSON |
| tag_status | TEXT | 不可 | 'untagged' | NOT NULL | タグ付け状態 |
| tag_revision | INTEGER | 不可 | 0 | NOT NULL | タグのリビジョン |
| tagged_at | TEXT | 可 | なし | なし | タグ付け日時 |
| tagged_by | TEXT | 可 | なし | なし | タグ付け担当者 |
| camera_name | TEXT | 不可 | 'unknown' | NOT NULL | カメラ名 |
| camera_status | TEXT | 不可 | 'unknown' | NOT NULL | カメラ状態 |
| location | TEXT | 不可 | '' | NOT NULL | 撮影場所 |

## hints
| カラム | SQLite型 | NULL可 | 既定値 | 制約 | 意味 |
|---|---|---|---|---|---|
| image_id | TEXT | 不可 | なし | NOT NULL、複合PRIMARY KEY | 対象画像ID |
| instrument_uid | TEXT | 不可 | なし | NOT NULL、複合PRIMARY KEY | 器具ID |
| instance_no | INTEGER | 不可 | なし | NOT NULL、複合PRIMARY KEY | 器具の個体番号 |
| visible | INTEGER | 不可 | なし | NOT NULL | 器具が見えているかどうか |
| hint_source | TEXT | 不可 | なし | NOT NULL | ヒントの生成元 |
| center_json | TEXT | 可 | なし | なし | 中心点のJSON |
| end_a_json | TEXT | 可 | なし | なし | 端点AのJSON |
| end_b_json | TEXT | 可 | なし | なし | 端点BのJSON |
| occluded | INTEGER | 不可 | なし | NOT NULL | 遮蔽されているかどうか |
| added_after_capture | INTEGER | 不可 | なし | NOT NULL | 撮影後に追加されたかどうか |

点のJSONは `x`、`y`、`status` を持つ。座標は画像サイズに対して0〜1に正規化する。

## annotation_revisions
| カラム | SQLite型 | NULL可 | 既定値 | 制約 | 意味 |
|---|---|---|---|---|---|
| session_id | TEXT | 不可 | なし | NOT NULL、複合PRIMARY KEY | セッションID |
| image_id | TEXT | 不可 | なし | NOT NULL、複合PRIMARY KEY | 画像ID |
| tag_revision | INTEGER | 不可 | なし | NOT NULL | タグのリビジョン |
| revision | TEXT | 不可 | なし | NOT NULL、複合PRIMARY KEY | 注釈リビジョン |
| status | TEXT | 不可 | なし | NOT NULL、CHECK（inferred / reviewed / approved / revoked / exported） | 注釈の状態 |
| approval_id | TEXT | 可 | なし | なし | 承認ID |
| reviewer | TEXT | 可 | なし | なし | レビュー担当者 |
| approved_at | TEXT | 可 | なし | なし | 承認日時 |
| manifest_path | TEXT | 可 | なし | なし | マニフェストのパス |
| annotation_path | TEXT | 可 | なし | なし | 注釈のパス |
| annotation_sha256 | TEXT | 不可 | なし | NOT NULL | 注釈のSHA-256 |
| exported_at | TEXT | 可 | なし | なし | エクスポート日時 |
| updated_at | TEXT | 不可 | なし | NOT NULL | 更新日時 |

## session_splits
| カラム | SQLite型 | NULL可 | 既定値 | 制約 | 意味 |
|---|---|---|---|---|---|
| session_id | TEXT | 可 | なし | PRIMARY KEY | セッションID |
| split | TEXT | 不可 | なし | NOT NULL、CHECK（train / val / test） | セッションの分割先 |
| assigned_at | TEXT | 不可 | なし | NOT NULL | 割り当て日時 |
| policy_version | TEXT | 不可 | なし | NOT NULL | 割り当てポリシーのバージョン |
| image_count_at_assignment | INTEGER | 不可 | なし | NOT NULL | 割り当て時の画像数 |

## DDL・索引・保存時点

- テーブルと索引はストア初期化時に `CREATE ... IF NOT EXISTS` で作成する。外部キー制約は定義されていない。
- 明示的な索引は `ix_images_session`（`images(session_id)`）、`ix_images_decl`（`images(declaration_id)`）、`ix_images_date`（`images(captured_at)`）、`ix_annotation_image`（`annotation_revisions(session_id, image_id, tag_revision)`）。
- データルートは `IC_DATA_DIR` で指定し、既定はプロジェクトの親ディレクトリの `shared_data`。API初期化時に保存先を準備し、セッション開始時に開始日の `YYYY-MM-DD/{session_id}/metadata.sqlite3` を作成して `sessions` に保存する。宣言作成・確認・配置変更、撮影、タグ保存、セッション終了などの処理で該当DBを更新し、取得時に参照する。
- 既存DBをストアで開く際、`images.camera_name`、`camera_status`、`location`、`depth_path` と `annotation_revisions.exported_at` が不足していれば、それぞれ上記の定義で `ALTER TABLE` により追加する。追加列の物理的な順序は新規DBと異なり得る。
- 既存DBをストアで開く際、`sessions.camera_device_json` と `camera_mount_type` が不足していれば、それぞれ `TEXT` 列として `ALTER TABLE` で追加する。既存行の値は `NULL` となる。追加列の物理的な順序は新規DBと異なり得る。
- 画像削除時は対象の `hints`、`annotation_revisions`、`images` の行を明示的に削除する。セッション削除時はDBを含むバンドルを削除する。

## 受け入れ条件

- 既存6テーブルの列、型、NULL可否、既定値、DDL制約、意味は現行実装と一致し、`sessions`には合意済みの2列を追加する。
- 明示的な索引、DB配置、作成・更新時点と既存DBへの列追加が現行仕様および本書の追加仕様と一致する。
- 外部連携SQL、器具マスタ、旧DB移行SQLは対象外。今回のセッションAPI契約は[セッションメタデータAPI契約](../contracts/session-metadata.md)で定める。
