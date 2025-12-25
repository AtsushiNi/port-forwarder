"""
HTTPポートフォワーダー
"""

import aiohttp
import asyncio
from typing import Optional
from urllib.parse import urljoin
from .models import AppConfig, ForwardRule, Protocol
from .logger import logger


class PortForwarder:
    """ポートフォワーダー"""

    def __init__(self, config: AppConfig):
        self.config = config
        self.session: Optional[aiohttp.ClientSession] = None

    async def start(self):
        """フォワーダーを開始する"""
        # クライアントセッションの作成
        timeout = aiohttp.ClientTimeout(total=self.config.forwarding.timeout)
        self.session = aiohttp.ClientSession(
            timeout=timeout,
            connector=aiohttp.TCPConnector(ssl=False)
        )

        logger.info(f"ポートフォワーダーを開始します")
        logger.info(f"ルール数: {len(self.config.rules)}")

        # ルール情報をログ出力
        for rule in self.config.rules:
            forward = rule.forward
            logger.info(f"ルール '{rule.name}': {forward.protocol.value}://{forward.host}:{forward.port}")

    async def stop(self):
        """フォワーダーを停止する"""
        if self.session:
            await self.session.close()
            self.session = None
        logger.info("ポートフォワーダーを停止しました")

    def find_matching_rule(self, path: str, method: str, headers: dict) -> Optional[ForwardRule]:
        """
        リクエストにマッチするルールを見つける

        Args:
            path: リクエストパス
            method: HTTPメソッド
            headers: リクエストヘッダー

        Returns:
            マッチしたルール、またはNone
        """
        for rule in self.config.rules:
            if self._matches_rule(rule, path, method, headers):
                return rule
        return None

    def _matches_rule(self, rule: ForwardRule, path: str, method: str, headers: dict) -> bool:
        """ルールにマッチするかチェックする"""
        match_cond = rule.match

        # X-Forward-Ruleヘッダーによるマッチング
        if match_cond.rule_header_value:
            header_value = headers.get("X-Forward-Rule")
            if header_value != match_cond.rule_header_value:
                return False

        # パスプレフィックスのチェック
        if match_cond.path_prefix and not path.startswith(match_cond.path_prefix):
            return False

        # メソッドのチェック
        if match_cond.methods and method not in match_cond.methods:
            return False

        # すべての条件にマッチ
        return True

    async def forward_request(self, rule: ForwardRule, method: str, path: str,
                             headers: dict, body: Optional[bytes] = None) -> aiohttp.ClientResponse:
        """
        リクエストをフォワードする

        Args:
            rule: フォワードルール
            method: HTTPメソッド
            path: リクエストパス
            headers: リクエストヘッダー
            body: リクエストボディ

        Returns:
            フォワード先からのレスポンス
        """
        forward = rule.forward

        # ターゲットURLの構築
        base_url = f"{forward.protocol.value}://{forward.host}:{forward.port}"
        
        # マッチングに使用したパスプレフィックスを除去するかどうか
        forward_path = path
        if forward.strip_matched_path and rule.match.path_prefix:
            # マッチングに使用したパスプレフィックスを除去
            if path.startswith(rule.match.path_prefix):
                forward_path = path[len(rule.match.path_prefix):]
                # パスが空の場合はルートパスにする
                if not forward_path:
                    forward_path = "/"
                # パスがスラッシュで始まらない場合はスラッシュを追加
                elif not forward_path.startswith("/"):
                    forward_path = "/" + forward_path
        
        target_url = urljoin(base_url, forward_path)

        # ヘッダーの調整（Hostヘッダーをターゲットに合わせる）
        forward_headers = headers.copy()
        forward_headers['Host'] = f"{forward.host}:{forward.port}"
        
        # X-Forward-Ruleヘッダーを削除（マッチングに使用したヘッダー）
        if "X-Forward-Rule" in forward_headers:
            del forward_headers["X-Forward-Rule"]

        logger.debug(f"フォワード: {method} {path} -> {target_url}")

        # リクエストの実行
        for attempt in range(self.config.forwarding.max_retries + 1):
            try:
                async with self.session.request(
                    method=method,
                    url=target_url,
                    headers=forward_headers,
                    data=body,
                    allow_redirects=self.config.forwarding.follow_redirects
                ) as response:
                    return response

            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                if attempt < self.config.forwarding.max_retries:
                    logger.warning(f"リクエスト失敗 (試行 {attempt + 1}/{self.config.forwarding.max_retries + 1}): {e}")
                    await asyncio.sleep(1)  # リトライ前に少し待機
                else:
                    logger.error(f"リクエスト失敗 (最終試行): {e}")
                    raise

    async def handle_request(self, request: aiohttp.web.Request) -> aiohttp.web.Response:
        """
        受信したリクエストを処理する

        Args:
            request: 受信リクエスト

        Returns:
            レスポンス
        """
        # リクエスト情報の抽出
        path = request.path
        method = request.method
        headers = dict(request.headers)
        
        # ボディの読み込み
        body = None
        if request.can_read_body:
            body = await request.read()

        # ログ出力
        client_ip = request.remote
        logger.info(f"受信: {client_ip} - {method} {path}")

        # マッチするルールを探す
        rule = self.find_matching_rule(path, method, headers)
        if not rule:
            logger.warning(f"マッチするルールが見つかりません: {method} {path}")
            return aiohttp.web.Response(
                status=404,
                text="No matching forward rule found"
            )

        try:
            # リクエストをフォワード
            response = await self.forward_request(rule, method, path, headers, body)

            # レスポンスを構築
            response_headers = dict(response.headers)
            
            # レスポンスボディの読み込み
            response_body = await response.read()

            logger.info(f"応答: {method} {path} -> {response.status}")

            return aiohttp.web.Response(
                status=response.status,
                headers=response_headers,
                body=response_body
            )

        except Exception as e:
            logger.error(f"フォワードエラー: {e}")
            return aiohttp.web.Response(
                status=502,
                text=f"Forwarding error: {str(e)}"
            )
