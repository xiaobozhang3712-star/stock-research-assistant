"""估值面分析：PE/PB/PS、PEG、行业分位。"""
from app.services.base import BaseAnalyzer
from app.schemas.analysis import DimensionScore


class ValuationAnalyzer(BaseAnalyzer):
    """估值水位评分。"""

    name = "估值面"
    weight = 0.2

    async def analyze(self, code: str) -> DimensionScore:
        # TODO: 接入估值数据（akshare: stock_a_indicator_lg）与行业对比
        pe = 25.0
        pe_percentile = 0.4  # 当前 PE 在近 5 年历史分位
        peg = 1.2

        score = 50.0
        score += (1 - pe_percentile) * 40  # 分位越低越便宜
        score += self._score(peg, [(0, 0.5, 95), (0.5, 1, 80), (1, 1.5, 60), (1.5, 2.5, 40), (2.5, 1e9, 20)]) * 0.3
        score = min(max(score, 0), 100)

        signals = [f"PE {pe:.1f}（历史分位 {pe_percentile * 100:.0f}%）", f"PEG {peg:.2f}"]
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary="估值处于历史中位，性价比一般", signals=signals)
