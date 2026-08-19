"""股票相关数据模型。"""
from datetime import date

from pydantic import BaseModel, Field


class StockInfo(BaseModel):
    code: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    exchange: str = Field(..., description="交易所")
    industry: str | None = None
    close: float | None = Field(None, description="最新收盘价")
    pct_change: float | None = Field(None, description="涨跌幅%")


class KlineItem(BaseModel):
    trade_date: date
    open: float
    high: float
    low: float
    close: float
    volume: float
    amount: float
    pct_change: float | None = None


class StockSearchResult(BaseModel):
    items: list[StockInfo]
    total: int
