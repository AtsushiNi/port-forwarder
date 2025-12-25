# ポートフォワーダーツール

開発環境用のHTTPポートフォワーダーツールです。  
特定のポートでHTTPリクエストを受信し、設定に基づいて別のサーバーにフォワードします。

## 特徴

- 設定ファイルによる柔軟なルール定義
- リクエストの内容（パス、メソッド、ヘッダー）に基づいたフォワード先の振り分け
- 複数のフォワード先をサポート（HTTP/HTTPS、任意のポート）
- ログファイル出力
- pyinstallerによるexe化対応

## 要件

- Python 3.8以上
- 依存パッケージ:
  - aiohttp >= 3.9.0
  - aiofiles >= 23.0.0
  - pyyaml >= 6.0

## 使用方法(開発環境)

### インストール

```bash
# リポジトリのクローン
git clone <repository-url>
cd port-forwarder

uv pip install -r requirements.txt
```

### 実行方法

```bash
# デフォルト設定ファイルを使用
uv run src.main

# もしくは、カスタム設定ファイルを指定
uv run src.main --config /path/to/config.yaml
```

### パッケージ方法

#### 自動でパッケージする方法
```bash
uv run build.py
```
`build.py` スクリプトを実行すると、`dist/port-forwarder-package/` ディレクトリに以下のファイルが生成されます：
- `port-forwarder.exe` (実行ファイル)
- `config.example.yaml` (設定ファイルの例)
- `README.md` (このファイル)

#### 手動でビルドする方法

```bash
# 依存関係のインストール
uv pip install pyinstaller

# specファイルを使用してビルド
uv run pyinstaller port-forwarder.spec

# または直接ビルド
uv run pyinstaller --onefile --name port-forwarder --add-data "config.example.yaml:." src/main.py
```

ビルド後、`dist/`ディレクトリに実行ファイルが生成されます。

##### ビルドオプション

- 単一ファイル実行ファイル: `--onefile`
- コンソールウィンドウを非表示: `--windowed` (Windowsのみ)

## 使用方法(本番環境)

### 必要なファイルの配置

以下のファイルを同じディレクトリに配置してください：
- `port-forwarder.exe` (実行ファイル)
- `config.yaml` (設定ファイル - config.example.yamlをリネームして編集)


### ダブルクリックで実行
`port-forwarder.exe`をダブルクリックして実行

### コマンドで実行

```bash
# Windows
port-forwarder.exe

# カスタム設定ファイルを指定
port-forwarder.exe --config /path/to/config.yaml
```


## 設定の詳細

### ルールマッチ条件

ルールは以下の条件でマッチします：

1. **path_prefix**: パスのプレフィックス（例: `/api`）
2. **methods**: HTTPメソッドのリスト（例: `["GET", "POST"]`）
3. **headers**: ヘッダーのキーバリューペア（例: `{"Content-Type": "application/json"}`）
4. **query_params**: クエリパラメータのキーバリューペア

### フォワード設定

各ルールのフォワード設定：

- **protocol**: `http` または `https`
- **host**: ターゲットホスト名またはIPアドレス
- **port**: ターゲットポート
- **path_rewrite**: `true`の場合、元のパスを維持してフォワード

## ログ

ログは以下の場所に出力されます：

- コンソール（常時）
- ファイル（設定で指定した場合）: exeと同じディレクトリの`port-forwarder.log`

ログレベルは設定ファイルで変更可能です。
