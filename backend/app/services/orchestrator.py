"""分析编排器：聚合六维评分 + 风险，生成综合研判。"""
from datetime import date

from app.datasource import get_stock_detail
from app.services.base import BaseAnalyzer
from app.services.capital_flow import CapitalFlowAnalyzer
from app.services.fundamental import FundamentalAnalyzer
from app.services.risk import RiskEngine
from app.services.sentiment import SentimentAnalyzer
from app.services.technical import TechnicalAnalyzer
from app.services.valuation import ValuationAnalyzer
from app.schemas.analysis import AnalysisOverview, DimensionScore, RiskItem


def _rating_of(score: float) -> str:
    if score >= 80:
        return "强烈看多"
    if score >= 65:
        return "看多"
    if score >= 45:
        return "中性"
    if score >= 30:
        return "看空"
    return "强烈看空"


class AnalysisOrchestrator:
    """六维分析编排器。"""

    def __init__(self) -> None:
        self.analyzers: list[BaseAnalyzer] = [
            FundamentalAnalyzer(),
            TechnicalAnalyzer(),
            CapitalFlowAnalyzer(),
            SentimentAnalyzer(),
            ValuationAnalyzer(),
        ]
        self.risk_engine = RiskEngine()

    async def analyze(self, code: str, name: str = "", trade_date: str = "") -> AnalysisOverview:
        dimensions: list[DimensionScore] = []
        for analyzer in self.analyzers:
            dimensions.append(await analyzer.analyze(code))

        if not name:
            detail = get_stock_detail(code)
            name = (detail or {}).get("name", code)

        risks = await self.risk_engine.scan(code)
        risk_penalty = sum({"high": 15, "medium": 8, "low": 3}[r.level] for r in risks)
        risk_penalty = min(risk_penalty, 30)

        total_weight = sum(d.weight for d in dimensions)
        total_score = sum(d.score * d.weight for d in dimensions) / total_weight
        total_score = max(0.0, min(100.0, total_score - risk_penalty))

        return AnalysisOverview(
            code=code,
            name=name,
            trade_date=trade_date or date.today().isoformat(),
            total_score=round(total_score, 1),
            rating=_rating_of(total_score),
            dimensions=dimensions,
            summary=self._build_summary(dimensions, risks),
        )

    @staticmethod
    def _build_summary(dimensions: list[DimensionScore], risks: list[RiskItem]) -> str:
        best = max(dimensions, key=lambda d: d.score)
        worst = min(dimensions, key=lambda d: d.score)
        avg = sum(d.score * d.weight for d in dimensions) / sum(d.weight for d in dimensions)
        parts = [f"综合评分 {avg:.0f} 分，最强维度为「{best.name}」（{best.score:.0f}分），最弱维度为「{worst.name}」（{worst.score:.0f}分）。"]
        if risks:
            high = [r for r in risks if r.level == "high"]
            parts.append(f"提示 {len(high)} 项高风险：{'、'.join(r.title for r in high)}。" if high else f"存在 {len(risks)} 项一般性风险提示。")
        return " ".join(parts)
