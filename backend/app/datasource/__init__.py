"""数据源适配层。"""

from app.datasource.akshare_source import (  # noqa: F401
    get_capital_flow,
    get_financials,
    get_kline,
    get_market_overview,
    get_news,
    get_realtime_quote,
    get_stock_detail,
    get_stock_list,
    get_valuation,
    search_stocks,
)

__all__ = [
    "get_stock_list",
    "search_stocks",
    "get_stock_detail",
    "get_kline",
    "get_realtime_quote",
    "get_financials",
    "get_capital_flow",
    "get_valuation",
    "get_news",
    "get_market_overview",
]
