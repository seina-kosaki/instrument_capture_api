# セッションメタデータAPI契約

## 提供側と利用側

- **API提供側:** Python / FastAPI のセッションAPI。
- **API利用側:** React / TypeScript の開始画面およびセッション画面。
- **保存先:** セッションバンドル内の `metadata.sqlite3` の `sessions` テーブル。SQLite列の定義は[データ辞書](../database/data-dictionary.md#sessions)を参照。
- **関連仕様:** [セッションのカメラ情報記録仕様](../camera-session-recording-spec.md)。

## `POST /sessions`

セッションを開始する。カメラ設定はAPIが `IC_CAMERA_ID_YAML` から取得し、クライアントは設定値を送らない。

### 入力

以下の項目をJSONオブジェクトで受け取る。

| フィールド | 型 | 値 | 説明 |
|---|---|---|---|
| `operator` | string | 省略時 `""` | 撮影者 |
| `location` | string | 省略時 `""` | 撮影場所 |
| `lighting` | string | 省略時 `""` | 照明 |
| `camera_model` | string | 省略時 `""` | カメラ型番。既存の意味を維持 |
| `notes` | string | 省略時 `""` | 備考 |
| `camera_mount_type` | string | `fixed` / `robot_hand_mounted` | 必須。固定カメラか移動カメラか |

カメラ設定オブジェクトはリクエストに含めない。APIが設定ファイルから取得する。

### 出力

成功時は `201` と次のフィールドを持つセッションオブジェクトを返す。

| フィールド | 型 | NULL可 | 説明 |
|---|---|---|---|
| `session_id` | string | いいえ | セッションID |
| `started_at` | string | いいえ | 開始日時 |
| `closed_at` | string \| null | はい | 終了日時。開始直後は `null` |
| `operator` | string | いいえ | 撮影者 |
| `location` | string | いいえ | 撮影場所 |
| `lighting` | string | いいえ | 照明 |
| `camera_model` | string | いいえ | カメラ型番 |
| `notes` | string | いいえ | 備考 |
| `camera_mount_type` | string \| null | はい | 設置タイプ。新規セッションでは `fixed` または `robot_hand_mounted` |
| `camera_device` | object \| null | はい | 設定ファイルから取得した使用中カメラの設定。`cameras`をルートキーとする。既存セッションでは `null` |

`camera_device` の形:

```json
{
  "cameras": {
    "realsense": {
      "device_id": "260322278031"
    }
  }
}
```

設定ファイルのカメラ項目が1つの場合はその項目を選択する。複数の場合は `IC_CAMERA_NAME` が指す項目を選択する。保存するJSONには選択したカメラ項目だけを含める。

## `GET /sessions/{session_id}` と `POST /sessions/{session_id}/close`

どちらも既存のセッション出力項目を返し、`camera_mount_type` と `camera_device` を含める。終了APIは既存どおりセッションを終了し、カメラ記録は変更しない。

## 保存・読み取り可能時点

- セッション開始処理で、セッション行とカメラ設定のスナップショットを同じ `metadata.sqlite3` に保存する。
- `POST /sessions` の成功応答時点から、開始・終了API応答および `GET /sessions/{session_id}` で保存値を読み取れる。
- 既存セッションでは新しい保存値がないため、追加フィールドは `null` となる。
- データ辞書に定める `camera_device_json` はJSON文字列を格納するSQLite `TEXT` 列であり、API出力の `camera_device` はJSONオブジェクトである。
