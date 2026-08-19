"""SQLAlchemy 数据模型。"""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


from app.models.stock import Stock, DailyQuote  # noqa: E402
from app.models.financial import FinancialIndicator  # noqa: E402
from app.models.analysis import AnalysisResult, RiskAlert  # noqa: E402

__all__ = ["Base", "Stock", "DailyQuote", "FinancialIndicator", "AnalysisResult", "RiskAlert"]
