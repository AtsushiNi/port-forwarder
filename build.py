"""
ビルドスクリプト
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, cwd=None):
    """コマンドを実行する"""
    print(f"実行: {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"エラー: {result.stderr}")
        return False
    print(f"成功: {result.stdout}")
    return True


def install_dependencies():
    """依存関係をインストールする"""
    print("依存関係をインストール中...")
    
    # uvを使用して依存関係をインストール
    if not run_command("uv pip install -r requirements.txt"):
        return False
    
    # pyinstallerをインストール
    if not run_command("uv pip install pyinstaller"):
        return False
    
    return True


def build_exe():
    """exeファイルをビルドする"""
    print("exeファイルをビルド中...")
    
    # specファイルを使用してビルド
    if not run_command("pyinstaller port-forwarder.spec"):
        return False
    
    # ビルド結果を確認
    dist_dir = Path("dist")
    if not dist_dir.exists():
        print("エラー: distディレクトリが作成されていません")
        return False
    
    exe_files = list(dist_dir.glob("port-forwarder*"))
    if not exe_files:
        print("エラー: 実行ファイルが生成されていません")
        return False
    
    print(f"生成されたファイル: {[f.name for f in exe_files]}")
    return True


def create_distribution():
    """配布用パッケージを作成する"""
    print("配布用パッケージを作成中...")
    
    # distディレクトリに必要なファイルをコピー
    import shutil
    
    dist_dir = Path("dist")
    package_dir = dist_dir / "port-forwarder-package"
    
    # 既存のパッケージディレクトリを削除
    if package_dir.exists():
        shutil.rmtree(package_dir)
    
    # パッケージディレクトリを作成
    package_dir.mkdir(parents=True, exist_ok=True)
    
    # 実行ファイルをコピー
    exe_files = list(dist_dir.glob("port-forwarder*"))
    for exe_file in exe_files:
        if exe_file.is_file():
            shutil.copy2(exe_file, package_dir)
    
    # 設定ファイルをコピー
    config_files = ["config.example.yaml", "README.md"]
    for config_file in config_files:
        src = Path(config_file)
        if src.exists():
            shutil.copy2(src, package_dir)
    
    # ディレクトリ内のファイルリストを表示
    print(f"パッケージ内容 ({package_dir}):")
    for item in package_dir.iterdir():
        print(f"  - {item.name}")
    
    return True


def main():
    """メイン関数"""
    print("ポートフォワーダービルドスクリプト")
    print("=" * 50)
    
    # 現在のディレクトリを確認
    current_dir = Path(__file__).parent
    print(f"作業ディレクトリ: {current_dir}")
    
    # 依存関係のインストール
    if not install_dependencies():
        print("依存関係のインストールに失敗しました")
        sys.exit(1)
    
    # exeのビルド
    if not build_exe():
        print("exeのビルドに失敗しました")
        sys.exit(1)
    
    # 配布用パッケージの作成
    if not create_distribution():
        print("配布用パッケージの作成に失敗しました")
        sys.exit(1)
    
    print("=" * 50)
    print("ビルド完了!")
    print(f"実行ファイル: dist/port-forwarder-package/ にあります")
    print("使用方法:")
    print("  1. config.example.yaml を config.yaml にリネーム")
    print("  2. 必要に応じて設定を編集")
    print("  3. port-forwarder.exe を実行")


if __name__ == "__main__":
    main()
