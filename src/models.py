"""
設定データモデル
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum


class Protocol(Enum):
    """プロトコル列挙型"""
    HTTP = "http"
    HTTPS = "https"


@dataclass
class ForwardConfig:
    """フォワード先設定"""
    protocol: Protocol
    host: str
    port: int
    strip_matched_path: bool = False


@dataclass
class MatchCondition:
    """ルールマッチ条件"""
    path_prefix: Optional[str] = None
    methods: Optional[List[str]] = None
    query_params: Optional[Dict[str, str]] = None
    rule_header_value: Optional[str] = None  # X-Forward-Ruleヘッダーの値（例: "api-service"）


@dataclass
class ForwardRule:
    """フォワードルール"""
    name: str
    match: MatchCondition
    forward: ForwardConfig


@dataclass
class ServerConfig:
    """サーバー設定"""
    port: int = 8080


@dataclass
class LoggingConfig:
    """ログ設定"""
    level: str = "INFO"
    file: str = "port-forwarder.log"


@dataclass
class ForwardingConfig:
    """フォワード設定"""
    timeout: int = 30
    max_retries: int = 3
    follow_redirects: bool = False


@dataclass
class AppConfig:
    """アプリケーション設定"""
    server: ServerConfig
    logging: LoggingConfig
    rules: List[ForwardRule]
    forwarding: ForwardingConfig
