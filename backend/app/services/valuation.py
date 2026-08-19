"""估值面分析：PE / PB / PEG（历史分位暂缺时降级为区间评分）。"""
from app.datasource import get_financials, get_valuation
from app.schemas.analysis import DimensionScore
from app.services.base import BaseAnalyzer


class ValuationAnalyzer(BaseAnalyzer):
    """估值水位评分。"""

    name = "估值面"
    weight = 0.2

    async def analyze(self, code: str) -> DimensionScore:
        val = get_valuation(code)
        if not val or val.get("pe_ttm") is None:
            return DimensionScore(name=self.name, weight=self.weight, score=50.0, summary="估值数据暂不可用", signals=["数据源获取失败"])

        pe_ttm = val["pe_ttm"]
        pb = val.get("pb")
        percentile = val.get("pe_percentile")

        fin = get_financials(code) or {}
        profit_yoy = fin.get("profit_yoy")
        peg = pe_ttm / profit_yoy if profit_yoy and profit_yoy > 0 else None

        score = 50.0
        n = 1
        if percentile is not None:
            score += (1 - percentile) * 40
            n += 1
        else:
            # 无历史分位时用绝对 PE 区间
            score += self._score(pe_ttm, [(0, 10, 88), (10, 20, 72), (20, 35, 55), (35, 60, 38), (60, 1e9, 22)]) * 0.4
            n += 0.4
        if peg is not None:
            score += self._score(peg, [(0, 0.5, 95), (0.5, 1, 80), (1, 1.5, 60), (1.5, 2.5, 40), (2.5, 1e9, 20)]) * 0.3
            n += 0.3
        score = min(max(score / n * 1.2, 0), 100)

        signals = [f"PE(TTM) {pe_ttm:.1f}"]
        if percentile is not None:
            signals.append(f"历史分位 {percentile * 100:.0f}%")
        if pb is not None:
            signals.append(f"PB {pb:.2f}")
        if peg is not None:
            signals.append(f"PEG {peg:.2f}")
        signals.append("PE 由最新财报 EPS 估算")

        summary = "估值偏低，安全边际较好" if score >= 65 else "估值偏高，注意回调风险" if score < 45 else "估值处于合理区间"
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary=summary, signals=signals)
