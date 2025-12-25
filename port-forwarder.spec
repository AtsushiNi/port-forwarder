# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from pathlib import Path

# プロジェクトのルートディレクトリを追加
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

block_cipher = None

# 追加のデータファイル
datas = []

# 設定ファイルの例を追加
config_example = str(project_root / 'config.example.yaml')
if os.path.exists(config_example):
    datas.append((config_example, '.'))

# 隠しインポート（自動検出されないモジュール）
hiddenimports = [
    'aiohttp',
    'aiohttp.web',
    'aiohttp.client',
    'aiohttp.server',
    'aiohttp.connector',
    'aiohttp.helpers',
    'aiohttp.multipart',
    'aiohttp.payload',
    'aiohttp.streams',
    'aiohttp.typedefs',
    'aiohttp.web_app',
    'aiohttp.web_exceptions',
    'aiohttp.web_fileresponse',
    'aiohttp.web_log',
    'aiohttp.web_middlewares',
    'aiohttp.web_request',
    'aiohttp.web_response',
    'aiohttp.web_routedef',
    'aiohttp.web_runner',
    'aiohttp.web_server',
    'aiohttp.web_urldispatcher',
    'aiohttp.web_ws',
    'aiohttp.client_exceptions',
    'aiohttp.client_reqrep',
    'aiohttp.connector',
    'aiohttp.cookiejar',
    'aiohttp.formdata',
    'aiohttp.http',
    'aiohttp.http_exceptions',
    'aiohttp.http_parser',
    'aiohttp.http_websocket',
    'aiohttp.http_writer',
    'aiohttp.locks',
    'aiohttp.log',
    'aiohttp.resolver',
    'aiohttp.signals',
    'aiohttp.tracing',
    'aiohttp.typedefs',
    'yaml',
    'yaml.reader',
    'yaml.scanner',
    'yaml.parser',
    'yaml.composer',
    'yaml.constructor',
    'yaml.resolver',
    'yaml.representer',
    'yaml.emitter',
    'yaml.serializer',
    'yaml.dumper',
    'yaml.loader',
    'yaml.cyaml',
    'aiofiles',
    'aiofiles.threadpool',
    'aiofiles.os',
    'aiofiles.base',
]

# 除外するモジュール
excludes = [
    'tkinter',
    'PyQt5',
    'PyQt6',
    'PySide2',
    'PySide6',
    'wx',
    'matplotlib',
    'scipy',
    'numpy',
    'pandas',
    'sqlite3',
    'test',
    'unittest',
    'pydoc',
    'pdb',
]

# バンドルオプション
pyz = None

# 実行ファイルの設定
a = Analysis(
    ['src/main.py'],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# PyInstallerのバージョンに応じた処理
try:
    # PyInstaller >= 5.0
    from PyInstaller import __version__ as pyi_version
    if int(pyi_version.split('.')[0]) >= 5:
        a.datas += [(str(project_root / 'pyproject.toml'), '.')]
except (ImportError, ValueError, IndexError):
    pass

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 実行ファイルの設定
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='port-forwarder',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # コンソールウィンドウを表示（ログ出力用）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # アイコンファイルを追加する場合はここにパスを指定
)

# 単一ファイル実行ファイルの場合は以下をコメントアウト
# ディレクトリ形式で出力する場合は以下を有効化
# coll = COLLECT(
#     exe,
#     a.binaries,
#     a.zipfiles,
#     a.datas,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     name='port-forwarder',
# )
