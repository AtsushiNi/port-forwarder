"""
ロギングシステム
"""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logger(
    name: str = "port-forwarder",
    level: str = "INFO",
    log_file: Optional[Path] = None,
) -> logging.Logger:
    """
    ロガーを設定します。

    Args:
        name: ロガー名
        level: ログレベル（文字列: "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"）
        log_file: ログファイルのパス（指定しない場合はコンソールのみ）

    Returns:
        設定済みのロガー
    """
    # ログレベルを文字列から数値に変換
    level_map = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }
    numeric_level = level_map.get(level.upper(), logging.INFO)

    logger = logging.getLogger(name)
    logger.setLevel(numeric_level)

    # 既存のハンドラーをクリア
    logger.handlers.clear()

    # フォーマッターの設定
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # コンソールハンドラー
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # ファイルハンドラー（指定がある場合）
    if log_file:
        # ログディレクトリを作成
        log_file.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(numeric_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# デフォルトロガー（後で設定される）
logger: logging.Logger = None


def initialize_logger(config_logging) -> logging.Logger:
    """
    設定に基づいてロガーを初期化します。

    Args:
        config_logging: LoggingConfigオブジェクト

    Returns:
        初期化されたロガー
    """
    global logger
    
    # ログファイルのパスを決定
    log_file_path = None
    if config_logging.file:
        # exeと同じディレクトリにログファイルを作成
        import os
        exe_dir = Path(os.path.dirname(os.path.abspath(__file__))).parent
        log_file_path = exe_dir / config_logging.file
    
    logger = setup_logger(
        name="port-forwarder",
        level=config_logging.level,
        log_file=log_file_path
    )
    
    return logger
