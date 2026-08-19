"""技术面分析：趋势、动量、量价关系。"""
from app.services.base import BaseAnalyzer
from app.schemas.analysis import DimensionScore


class TechnicalAnalyzer(BaseAnalyzer):
    """基于 K 线与技术指标的趋势评分。"""

    name = "技术面"
    weight = 0.2

    async def analyze(self, code: str) -> DimensionScore:
        # TODO: 读取 daily_quote 计算 MA5/MA20/MA60、MACD、RSI、量比
        # 此处为占位实现，接入行情数据后替换
        ma_trend = 1.0  # 1=多头排列 -1=空头排列
        rsi = 55.0
        volume_ratio = 1.2

        score = 50.0
        score += ma_trend * 25
        score += self._score(rsi, [(0, 20, 30), (20, 30, 40), (30, 70, 60), (70, 80, 40), (80, 1e9, 25)]) * 0.3
        score += self._score(volume_ratio, [(0, 0.8, 40), (0.8, 1.5, 60), (1.5, 3, 75), (3, 1e9, 65)]) * 0.2
        score = min(max(score, 0), 100)

        signals = ["均线多头排列" if ma_trend > 0 else "均线空头排列", f"RSI {rsi:.0f}", f"量比 {volume_ratio:.2f}"]
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary="趋势偏强，量能配合良好", signals=signals)
