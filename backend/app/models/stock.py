"""股票基础信息与行情数据模型。"""
from datetime import date, datetime

from sqlalchemy import BigInteger, Date, DateTime, Float, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class Stock(Base):
    """股票基础信息。"""

    __tablename__ = "stock"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(10), unique=True, index=True, comment="股票代码 600519.SH")
    name: Mapped[str] = mapped_column(String(64), comment="股票名称")
    exchange: Mapped[str] = mapped_column(String(8), comment="交易所 SH/SZ/BJ")
    industry: Mapped[str | None] = mapped_column(String(64), comment="所属行业")
    listing_date: Mapped[date | None] = mapped_column(Date, comment="上市日期")
    total_share: Mapped[float | None] = mapped_column(Float, comment="总股本(亿)")
    float_share: Mapped[float | None] = mapped_column(Float, comment="流通股本(亿)")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)


class DailyQuote(Base):
    """日线行情。"""

    __tablename__ = "daily_quote"
    __table_args__ = (Index("idx_quote_code_date", "code", "trade_date", unique=True),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(10), index=True, comment="股票代码")
    trade_date: Mapped[date] = mapped_column(Date, comment="交易日期")
    open: Mapped[float] = mapped_column(Float, comment="开盘价")
    high: Mapped[float] = mapped_column(Float, comment="最高价")
    low: Mapped[float] = mapped_column(Float, comment="最低价")
    close: Mapped[float] = mapped_column(Float, comment="收盘价")
    volume: Mapped[float] = mapped_column(Float, comment="成交量(手)")
    amount: Mapped[float] = mapped_column(Float, comment="成交额(元)")
    turnover: Mapped[float | None] = mapped_column(Float, comment="换手率%")
    pct_change: Mapped[float | None] = mapped_column(Float, comment="涨跌幅%")
