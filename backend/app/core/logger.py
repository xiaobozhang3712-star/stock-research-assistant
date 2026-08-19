"""统一日志配置。"""
import sys

from loguru import logger


def setup_logger(level: str = "INFO") -> None:
    logger.remove()
    logger.add(sys.stderr, level=level, format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {name}:{line} - {message}")
    logger.add("logs/app_{time:YYYY-MM-DD}.log", rotation="1 day", retention="30 days", level=level, encoding="utf-8")


logger = logger.bind(name="invest")
