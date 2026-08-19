"""资金面分析：当日资金净流入（同花顺通道）。"""
from app.datasource import get_capital_flow
from app.schemas.analysis import DimensionScore
from app.services.base import BaseAnalyzer


class CapitalFlowAnalyzer(BaseAnalyzer):
    """资金流向评分。"""

    name = "资金面"
    weight = 0.15

    async def analyze(self, code: str) -> DimensionScore:
        flow = get_capital_flow(code)
        if not flow or flow.get("main_net") is None:
            return DimensionScore(name=self.name, weight=self.weight, score=50.0, summary="资金数据暂不可用", signals=["数据源获取失败"])

        main_net = flow["main_net"]
        main_ratio = flow.get("main_ratio") or 0.0
        main_net_5d = flow.get("main_net_5d")

        score = 50.0
        score += self._score(main_net, [(-1e18, -5e7, 15), (-5e7, 0, 35), (0, 5e7, 60), (5e7, 2e8, 78), (2e8, 1e18, 90)]) * 0.6
        score += self._score(main_ratio, [(-1, -0.1, 15), (-0.1, 0, 35), (0, 0.05, 58), (0.05, 0.15, 75), (0.15, 1, 88)]) * 0.4
        score = min(max(score, 0), 100)

        signals = [
            f"当日资金净流入 {main_net / 1e8:+.2f}亿",
            f"净流入占成交额 {main_ratio:+.1f}%",
        ]
        if main_net_5d is not None:
            signals.append(f"近5日累计 {main_net_5d / 1e8:+.2f}亿")
        summary = "资金净流入，做多意愿较强" if score >= 65 else "资金净流出，注意回调" if score < 45 else "资金面中性"
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary=summary, signals=signals)
