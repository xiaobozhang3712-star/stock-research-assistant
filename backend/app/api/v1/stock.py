"""个股基础信息与行情接口。"""
from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas.stock import KlineItem, StockInfo, StockSearchResult

router = APIRouter(prefix="/stocks", tags=["个股"])


@router.get("/search", response_model=StockSearchResult)
async def search_stocks(q: str = Query(..., min_length=1, max_length=20)) -> StockSearchResult:
    """按代码/名称模糊搜索股票。"""
    # TODO: 查询 stock 表
    if not q:
        raise HTTPException(status_code=400, detail="搜索词不能为空")
    return StockSearchResult(items=[], total=0)


@router.get("/{code}", response_model=StockInfo)
async def get_stock(code: str) -> StockInfo:
    """获取个股基础信息与最新价。"""
    # TODO: 查询 stock 表 + 最新 daily_quote
    raise HTTPException(status_code=404, detail=f"未找到股票 {code}")


@router.get("/{code}/kline", response_model=list[KlineItem])
async def get_kline(code: str, days: int = Query(120, ge=10, le=1000)) -> list[KlineItem]:
    """获取日 K 线数据。"""
    # TODO: 查询 daily_quote 表
    return []
