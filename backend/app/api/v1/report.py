"""AI 研判报告接口。"""
from fastapi import APIRouter, HTTPException

from app.schemas.analysis import AnalysisReport, ReportRequest
from app.services.orchestrator import AnalysisOrchestrator
from app.services.report_generator import ReportGenerator

router = APIRouter(prefix="/stocks", tags=["AI 研报"])

_orchestrator = AnalysisOrchestrator()
_generator = ReportGenerator()


@router.post("/{code}/report", response_model=AnalysisReport)
async def generate_report(code: str, req: ReportRequest | None = None) -> AnalysisReport:
    """基于六维分析结果生成 AI 研判报告。"""
    req = req or ReportRequest(code=code)
    if req.code != code:
        raise HTTPException(status_code=400, detail="路径与请求体代码不一致")
    overview = await _orchestrator.analyze(code=code)
    return await _generator.generate(overview, req)
