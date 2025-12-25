"""
ポートフォワーダーメインアプリケーション
"""

import asyncio
import signal
import sys
import socket
import aiohttp.web
from pathlib import Path
from typing import List, Optional

from .config_loader import ConfigLoader
from .logger import initialize_logger, logger
from .forwarder import PortForwarder


class PortForwarderApp:
    """ポートフォワーダーアプリケーション"""

    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = None
        self.forwarder = None
        self.runner = None
        self.site = None

    async def initialize(self):
        """アプリケーションを初期化する"""
        try:
            # 設定の読み込み
            self.config = ConfigLoader.load_config(self.config_path)
            
            # ロガーの初期化
            initialize_logger(self.config.logging)
            
            # フォワーダーの作成
            self.forwarder = PortForwarder(self.config)
            await self.forwarder.start()
            
            logger.info("ポートフォワーダーを初期化しました")
            
        except Exception as e:
            logger.error(f"初期化エラー: {e}")
            raise

    async def create_app(self):
        """aiohttpアプリケーションを作成する"""
        app = aiohttp.web.Application()
        
        # すべてのリクエストをハンドラーにルーティング
        app.router.add_route('*', '/{path:.*}', self.forwarder.handle_request)
        
        return app

    async def run(self):
        """アプリケーションを実行する"""
        try:
            # アプリケーションの作成
            app = await self.create_app()
            
            # サーバーの起動
            self.runner = aiohttp.web.AppRunner(app)
            await self.runner.setup()
            
            self.site = aiohttp.web.TCPSite(
                self.runner,
                '0.0.0.0',
                self.config.server.port
            )
            
            await self.site.start()
            
            # IPアドレスの取得
            ip_address = get_primary_ip_address()
            if ip_address:
                logger.info(f"サーバーを起動しました: http://{ip_address}:{self.config.server.port}")
            else:
                logger.info(f"ポート: {self.config.server.port} でサーバーを起動しました")
            
            logger.info("Ctrl+Cで停止します")
            
            # シグナルハンドラーの設定
            loop = asyncio.get_running_loop()
            stop_event = asyncio.Event()
            
            for sig in (signal.SIGINT, signal.SIGTERM):
                loop.add_signal_handler(sig, stop_event.set)
            
            # 停止イベントを待機
            await stop_event.wait()
            
            logger.info("停止シグナルを受信しました")
            
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"実行エラー: {e}")
            raise
        finally:
            await self.shutdown()

    async def shutdown(self):
        """アプリケーションをシャットダウンする"""
        logger.info("シャットダウンを開始します")
        
        if self.site:
            await self.site.stop()
            self.site = None
            
        if self.runner:
            await self.runner.cleanup()
            self.runner = None
            
        if self.forwarder:
            await self.forwarder.stop()
            self.forwarder = None
            
        logger.info("シャットダウン完了")

    def run_sync(self):
        """同期インターフェースでアプリケーションを実行する"""
        try:
            asyncio.run(self._run_async())
        except KeyboardInterrupt:
            logger.info("ユーザーによって中断されました")
        except Exception as e:
            logger.error(f"アプリケーションエラー: {e}")
            sys.exit(1)

    async def _run_async(self):
        """非同期実行"""
        await self.initialize()
        await self.run()


def get_local_ip_addresses() -> List[str]:
    """
    マシンの外部からアクセス可能なIPv4アドレスを取得する
    
    Returns:
        List[str]: IPv4アドレスのリスト
    """
    ip_addresses = []
    
    try:
        # ホスト名からすべてのIPアドレスを取得
        host_name = socket.gethostname()
        # ホスト名に対応するすべてのIPアドレスを取得
        _, _, ip_list = socket.gethostbyname_ex(host_name)
        
        for ip in ip_list:
            # IPv4アドレスのみを対象
            if ':' not in ip:  # IPv6アドレスを除外
                # ループバックアドレスとリンクローカルアドレスを除外
                if not ip.startswith('127.') and not ip.startswith('169.254.'):
                    ip_addresses.append(ip)
        
        # 外部インターフェースからもIPアドレスを取得
        try:
            # 外部サービスに接続して自身のIPを取得（フォールバック）
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            # 実際には接続しないが、ローカルアドレスを取得するために接続を試みる
            s.connect(('8.8.8.8', 80))
            local_ip = s.getsockname()[0]
            s.close()
            
            if local_ip not in ip_addresses and not local_ip.startswith('127.'):
                ip_addresses.append(local_ip)
        except:
            pass
            
    except Exception as e:
        logger.warning(f"IPアドレスの取得に失敗しました: {e}")
    
    return ip_addresses


def get_primary_ip_address() -> Optional[str]:
    """
    プライマリの外部IPアドレスを取得する
    
    Returns:
        Optional[str]: プライマリIPアドレス、取得できない場合はNone
    """
    ip_addresses = get_local_ip_addresses()
    
    if not ip_addresses:
        return None
    
    # 優先順位: プライベートIP（10.x.x.x, 172.16.x.x-172.31.x.x, 192.168.x.x）を優先
    for ip in ip_addresses:
        if ip.startswith('10.') or ip.startswith('192.168.'):
            return ip
        if ip.startswith('172.'):
            # 172.16.0.0 - 172.31.255.255 の範囲をチェック
            parts = ip.split('.')
            if len(parts) >= 2:
                second_octet = int(parts[1])
                if 16 <= second_octet <= 31:
                    return ip
    
    # 優先するIPがない場合は最初のものを返す
    return ip_addresses[0]


def main():
    """メインエントリーポイント"""
    import argparse
    
    parser = argparse.ArgumentParser(description="HTTPポートフォワーダー")
    parser.add_argument(
        "-c", "--config",
        default="config.yaml",
        help="設定ファイルのパス (デフォルト: config.yaml)"
    )
    
    args = parser.parse_args()
    
    # アプリケーションの実行
    app = PortForwarderApp(args.config)
    app.run_sync()


if __name__ == "__main__":
    main()
