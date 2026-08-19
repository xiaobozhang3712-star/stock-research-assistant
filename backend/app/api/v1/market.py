"""市场总览接口。"""
from fastapi import APIRouter

from app.datasource import get_market_overview

router = APIRouter(prefix="/market", tags=["市场"])


@router.get("/overview")
async def market_overview() -> dict:
    """大盘指数、涨跌分布与涨幅榜。"""
    data = get_market_overview()
    if not data:
        return {"indices": [], "breadth": {"up": 0, "down": 0, "flat": 0}, "gainers": []}
    return data
