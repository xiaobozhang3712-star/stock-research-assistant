"""个股基础信息与行情接口（akshare 真实数据）。"""
from fastapi import APIRouter, HTTPException, Query

from app.datasource import get_kline, get_realtime_quote, get_stock_detail, search_stocks
from app.schemas.stock import KlineItem, StockInfo, StockSearchResult
from app.utils.stock_code import normalize_code

router = APIRouter(prefix="/stocks", tags=["个股"])


@router.get("/search", response_model=StockSearchResult)
async def search(q: str = Query(..., min_length=1, max_length=20)) -> StockSearchResult:
    """按代码/名称搜索股票。"""
    items = search_stocks(q)
    return StockSearchResult(items=[StockInfo(**i) for i in items], total=len(items))


@router.get("/{code}", response_model=StockInfo)
async def get_stock(code: str) -> StockInfo:
    """个股基础信息与最新价。"""
    try:
        code = normalize_code(code)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    detail = get_stock_detail(code)
    quote = get_realtime_quote(code)
    if not detail and not quote:
        raise HTTPException(status_code=404, detail=f"未找到股票 {code}")

    return StockInfo(
        code=code,
        name=(detail or {}).get("name", ""),
        exchange=code.split(".")[1],
        industry=(detail or {}).get("industry"),
        close=(quote or {}).get("close"),
        pct_change=(quote or {}).get("pct_change"),
    )


@router.get("/{code}/kline", response_model=list[KlineItem])
async def kline(code: str, days: int = Query(120, ge=10, le=1000)) -> list[KlineItem]:
    """日 K 线数据。"""
    try:
        code = normalize_code(code)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    df = get_kline(code, days=days)
    if df is None or df.empty:
        raise HTTPException(status_code=404, detail=f"未获取到 {code} 的行情数据")
    items = []
    for row in df.itertuples():
        items.append(KlineItem(
            trade_date=str(row.trade_date),
            open=float(row.open), high=float(row.high),
            low=float(row.low), close=float(row.close),
            volume=float(row.volume), amount=float(row.amount),
            pct_change=float(row.pct_change) if row.pct_change is not None else None,
        ))
    return items
