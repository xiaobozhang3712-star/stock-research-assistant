"""资金面分析：主力资金、大单动向、北向持仓。"""
from app.services.base import BaseAnalyzer
from app.schemas.analysis import DimensionScore


class CapitalFlowAnalyzer(BaseAnalyzer):
    """资金流向评分。"""

    name = "资金面"
    weight = 0.15

    async def analyze(self, code: str) -> DimensionScore:
        # TODO: 接入主力资金流数据（akshare: stock_individual_fund_flow）
        net_main_inflow = 5_000_000.0  # 当日主力净流入(元)
        main_ratio = 0.08  # 主力净流入占成交额比

        score = 50.0
        score += self._score(net_main_inflow, [(-1e18, -5e7, 15), (-5e7, 0, 35), (0, 5e7, 60), (5e7, 2e8, 78), (2e8, 1e18, 90)]) * 0.5
        score += self._score(main_ratio, [(-1, -0.1, 15), (-0.1, 0, 35), (0, 0.05, 58), (0.05, 0.15, 75), (0.15, 1, 88)]) * 0.5

        signals = [f"主力净流入 {net_main_inflow / 1e8:.2f}亿", f"主力占比 {main_ratio * 100:.1f}%"]
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary="主力资金净流入，做多意愿较强", signals=signals)
