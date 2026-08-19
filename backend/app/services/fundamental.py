"""基本面分析：基于最新财报的财务质量评分（akshare 实时数据）。"""
from app.datasource import get_financials
from app.schemas.analysis import DimensionScore
from app.services.base import BaseAnalyzer


class FundamentalAnalyzer(BaseAnalyzer):
    """财务健康度、成长性、盈利能力评分。"""

    name = "基本面"
    weight = 0.25

    async def analyze(self, code: str) -> DimensionScore:
        fin = get_financials(code)
        if not fin:
            return DimensionScore(name=self.name, weight=self.weight, score=50.0, summary="财务数据暂不可用", signals=["数据源获取失败"])

        roe = fin.get("roe")
        revenue_yoy = fin.get("revenue_yoy")
        profit_yoy = fin.get("profit_yoy")
        gross_margin = fin.get("gross_margin")
        debt_ratio = fin.get("debt_ratio")

        score = 50.0
        n = 0
        if roe is not None:
            score += self._score(roe, [(0, 5, 20), (5, 10, 45), (10, 15, 65), (15, 25, 85), (25, 1e9, 95)]) * 0.3
            n += 0.3
        if revenue_yoy is not None:
            score += self._score(revenue_yoy, [(-1e9, 0, 20), (0, 10, 55), (10, 25, 80), (25, 1e9, 92)]) * 0.2
            n += 0.2
        if profit_yoy is not None:
            score += self._score(profit_yoy, [(-1e9, 0, 15), (0, 10, 50), (10, 30, 78), (30, 1e9, 92)]) * 0.2
            n += 0.2
        if gross_margin is not None:
            score += self._score(gross_margin, [(0, 15, 25), (15, 30, 55), (30, 50, 75), (50, 1e9, 90)]) * 0.15
            n += 0.15
        if debt_ratio is not None:
            score += self._score(debt_ratio, [(0, 30, 90), (30, 50, 75), (50, 70, 50), (70, 1e9, 20)]) * 0.15
            n += 0.15
        score = score / n if n else 50.0
        score = min(max(score, 0), 100)

        signals = []
        if roe is not None:
            signals.append(f"ROE {roe:.1f}%")
        if revenue_yoy is not None:
            signals.append(f"营收同比 {revenue_yoy:+.1f}%")
        if profit_yoy is not None:
            signals.append(f"净利同比 {profit_yoy:+.1f}%")
        if gross_margin is not None:
            signals.append(f"毛利率 {gross_margin:.1f}%")
        if debt_ratio is not None:
            signals.append(f"负债率 {debt_ratio:.1f}%")
        signals.append(f"报告期 {fin.get('report_date', '')}")

        summary = "盈利与成长性良好" if score >= 65 else "基本面偏弱" if score < 45 else "财务表现中性"
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary=summary, signals=signals)
