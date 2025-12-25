"""
設定ファイルの読み込み
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any
from .models import (
    AppConfig, ServerConfig, LoggingConfig, ForwardingConfig,
    ForwardRule, MatchCondition, ForwardConfig, Protocol
)


class ConfigLoader:
    """設定ファイルローダー"""

    @staticmethod
    def load_config(config_path: str = "config.yaml") -> AppConfig:
        """
        設定ファイルを読み込む

        Args:
            config_path: 設定ファイルのパス

        Returns:
            AppConfig: 読み込まれた設定

        Raises:
            FileNotFoundError: 設定ファイルが見つからない場合
            yaml.YAMLError: YAMLのパースエラー
            ValueError: 設定のバリデーションエラー
        """
        config_path = Path(config_path)
        if not config_path.exists():
            # exeと同じディレクトリをチェック
            exe_dir = Path(os.path.dirname(os.path.abspath(__file__))).parent
            exe_config_path = exe_dir / "config.yaml"
            if exe_config_path.exists():
                config_path = exe_config_path
            else:
                raise FileNotFoundError(
                    f"設定ファイルが見つかりません: {config_path}. "
                    f"config.example.yamlをconfig.yamlにリネームしてください。"
                )

        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)

        return ConfigLoader._parse_config(config_data)

    @staticmethod
    def _parse_config(data: Dict[str, Any]) -> AppConfig:
        """生の設定データをパースする"""
        # サーバー設定
        server_data = data.get('server', {})
        server_config = ServerConfig(
            host='0.0.0.0',
            port=server_data.get('port', 8080)
        )

        # ログ設定
        logging_data = data.get('logging', {})
        logging_config = LoggingConfig(
            level=logging_data.get('level', 'INFO'),
            file=logging_data.get('file', 'port-forwarder.log')
        )

        # フォワード設定
        forwarding_data = data.get('forwarding', {})
        forwarding_config = ForwardingConfig(
            timeout=forwarding_data.get('timeout', 30),
            max_retries=forwarding_data.get('max_retries', 3),
            follow_redirects=forwarding_data.get('follow_redirects', False)
        )

        # ルール設定
        rules_data = data.get('rules', [])
        rules = []
        for rule_data in rules_data:
            rule = ConfigLoader._parse_rule(rule_data)
            rules.append(rule)

        if not rules:
            # デフォルトルールを追加
            default_rule = ForwardRule(
                name="Default rule",
                match=MatchCondition(path_prefix="/"),
                forward=ForwardConfig(
                    protocol=Protocol.HTTP,
                    host="localhost",
                    port=3000
                )
            )
            rules.append(default_rule)

        return AppConfig(
            server=server_config,
            logging=logging_config,
            rules=rules,
            forwarding=forwarding_config
        )

    @staticmethod
    def _parse_rule(rule_data: Dict[str, Any]) -> ForwardRule:
        """ルールデータをパースする"""
        name = rule_data['name']
        
        # マッチ条件
        match_data = rule_data.get('match', {})
        match_condition = MatchCondition(
            path_prefix=match_data.get('path_prefix'),
            methods=match_data.get('methods'),
            query_params=match_data.get('query_params'),
            rule_header_value=match_data.get('rule_header_value')
        )

        # フォワード設定
        forward_data = rule_data['forward']
        protocol_str = forward_data.get('protocol', 'http').lower()
        protocol = Protocol.HTTP if protocol_str == 'http' else Protocol.HTTPS
        
        # strip_matched_pathの処理
        strip_matched_path = forward_data.get('strip_matched_path', False)
        
        forward_config = ForwardConfig(
            protocol=protocol,
            host=forward_data['host'],
            port=forward_data['port'],
            strip_matched_path=strip_matched_path
        )

        return ForwardRule(
            name=name,
            match=match_condition,
            forward=forward_config
        )
