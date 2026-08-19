"""六维分析与风险接口。"""
from fastapi import APIRouter, HTTPException

from app.schemas.analysis import AnalysisOverview, RiskItem
from app.services.orchestrator import AnalysisOrchestrator

router = APIRouter(prefix="/stocks", tags=["分析研判"])

_orchestrator = AnalysisOrchestrator()


@router.get("/{code}/analysis", response_model=AnalysisOverview)
async def analyze_stock(code: str) -> AnalysisOverview:
    """对个股执行六维分析，返回综合评分与研判。"""
    if not code:
        raise HTTPException(status_code=400, detail="股票代码不能为空")
    return await _orchestrator.analyze(code=code, name="", trade_date="")


@router.get("/{code}/risks", response_model=list[RiskItem])
async def scan_risks(code: str) -> list[RiskItem]:
    """扫描个股风险项。"""
    return await _orchestrator.risk_engine.scan(code)
