"""基本面分析：财务健康度、成长性、盈利能力。"""
from app.services.base import BaseAnalyzer
from app.schemas.analysis import DimensionScore


class FundamentalAnalyzer(BaseAnalyzer):
    """基于最新财报的财务质量评分。"""

    name = "基本面"
    weight = 0.25

    async def analyze(self, code: str) -> DimensionScore:
        # TODO: 从 financial_indicator 表读取最新报告期数据
        # roe, revenue_yoy, profit_yoy, gross_margin, debt_ratio
        roe = 15.0
        revenue_yoy = 12.0
        profit_yoy = 18.0
        gross_margin = 40.0
        debt_ratio = 45.0

        score = 0.0
        score += self._score(roe, [(0, 5, 20), (5, 10, 45), (10, 15, 65), (15, 25, 85), (25, 1e9, 95)]) * 0.3
        score += self._score(revenue_yoy, [(-1e9, 0, 20), (0, 10, 55), (10, 25, 80), (25, 1e9, 92)]) * 0.2
        score += self._score(profit_yoy, [(-1e9, 0, 15), (0, 10, 50), (10, 30, 78), (30, 1e9, 92)]) * 0.2
        score += self._score(gross_margin, [(0, 15, 25), (15, 30, 55), (30, 50, 75), (50, 1e9, 90)]) * 0.15
        score += self._score(debt_ratio, [(0, 30, 90), (30, 50, 75), (50, 70, 50), (70, 1e9, 20)]) * 0.15

        signals = [
            f"ROE {roe:.1f}%",
            f"营收同比 {revenue_yoy:+.1f}%",
            f"净利同比 {profit_yoy:+.1f}%",
            f"毛利率 {gross_margin:.1f}%",
            f"资产负债率 {debt_ratio:.1f}%",
        ]
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary="财务质量良好，盈利与成长兼具", signals=signals)
