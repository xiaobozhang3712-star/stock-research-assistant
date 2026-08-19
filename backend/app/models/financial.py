"""财务指标模型。"""
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Float, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class FinancialIndicator(Base):
    """季度财务指标（报告期维度）。"""

    __tablename__ = "financial_indicator"
    __table_args__ = (Index("idx_fin_code_period", "code", "report_date", unique=True),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(10), index=True, comment="股票代码")
    report_date: Mapped[str] = mapped_column(String(10), comment="报告期 YYYY-MM-DD")
    revenue: Mapped[float | None] = mapped_column(Float, comment="营业收入(元)")
    revenue_yoy: Mapped[float | None] = mapped_column(Float, comment="营收同比%")
    net_profit: Mapped[float | None] = mapped_column(Float, comment="归母净利润(元)")
    profit_yoy: Mapped[float | None] = mapped_column(Float, comment="净利同比%")
    gross_margin: Mapped[float | None] = mapped_column(Float, comment="毛利率%")
    roe: Mapped[float | None] = mapped_column(Float, comment="ROE%")
    debt_ratio: Mapped[float | None] = mapped_column(Float, comment="资产负债率%")
    eps: Mapped[float | None] = mapped_column(Float, comment="每股收益")
    bps: Mapped[float | None] = mapped_column(Float, comment="每股净资产")
    ocf_per_share: Mapped[float | None] = mapped_column(Float, comment="每股经营现金流")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
