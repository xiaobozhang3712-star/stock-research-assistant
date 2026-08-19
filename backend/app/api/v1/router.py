"""API v1 路由聚合。"""
from fastapi import APIRouter

from app.api.v1 import analysis, market, report, stock

api_router = APIRouter()
api_router.include_router(stock.router, tags=["个股"])
api_router.include_router(market.router, tags=["市场"])
api_router.include_router(analysis.router, tags=["分析研判"])
api_router.include_router(report.router, tags=["AI 研报"])
