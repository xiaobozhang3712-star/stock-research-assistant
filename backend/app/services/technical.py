"""技术面分析：均线、MACD、RSI、量比（基于真实 K 线计算）。"""
import numpy as np

from app.datasource import get_kline
from app.schemas.analysis import DimensionScore
from app.services.base import BaseAnalyzer


def _ema(values: np.ndarray, span: int) -> np.ndarray:
    alpha = 2 / (span + 1)
    out = np.empty_like(values, dtype=float)
    out[0] = values[0]
    for i in range(1, len(values)):
        out[i] = alpha * values[i] + (1 - alpha) * out[i - 1]
    return out


def _rsi(closes: np.ndarray, period: int = 14) -> float:
    if len(closes) <= period:
        return 50.0
    diff = np.diff(closes)
    gains = np.where(diff > 0, diff, 0.0)[-period:]
    losses = np.where(diff < 0, -diff, 0.0)[-period:]
    avg_gain = gains.mean()
    avg_loss = losses.mean()
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - 100 / (1 + rs)


class TechnicalAnalyzer(BaseAnalyzer):
    """趋势与动量评分。"""

    name = "技术面"
    weight = 0.2

    async def analyze(self, code: str) -> DimensionScore:
        df = get_kline(code, days=250)
        if df is None or len(df) < 30:
            return DimensionScore(name=self.name, weight=self.weight, score=50.0, summary="K线数据不足", signals=["数据不足"])

        closes = df["close"].astype(float).to_numpy()
        volumes = df["volume"].astype(float).to_numpy()
        close = closes[-1]

        ma5, ma10, ma20, ma60 = (closes[-n:].mean() for n in (5, 10, 20, 60))
        ma_bull = ma5 > ma10 > ma20 > ma60
        ma_bear = ma5 < ma10 < ma20 < ma60

        dif = _ema(closes, 12) - _ema(closes, 26)
        dea = _ema(dif, 9)
        macd_hist = (dif[-1] - dea[-1]) * 2
        macd_gold = dif[-1] > dea[-1]

        rsi = _rsi(closes)

        vol_ratio = volumes[-1] / max(volumes[-6:-1].mean(), 1e-9)

        score = 50.0
        score += 22 if ma_bull else -22 if ma_bear else 0
        score += 12 if macd_gold else -12
        score += self._score(rsi, [(0, 20, 20), (20, 30, 35), (30, 70, 55), (70, 80, 35), (80, 1e9, 15)]) * 0.2
        score += self._score(vol_ratio, [(0, 0.8, 40), (0.8, 1.5, 60), (1.5, 3, 75), (3, 1e9, 60)]) * 0.2
        score = min(max(score, 0), 100)

        signals = [
            "均线多头排列" if ma_bull else "均线空头排列" if ma_bear else "均线交织",
            f"MACD {'金叉' if macd_gold else '死叉'} ({macd_hist:+.2f})",
            f"RSI {rsi:.0f}",
            f"量比 {vol_ratio:.2f}",
            f"MA20 {ma20:.2f} / 现价 {close:.2f}",
        ]
        summary = "趋势向上，量价配合良好" if score >= 65 else "趋势偏弱，注意风险" if score < 45 else "震荡格局，方向未明"
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary=summary, signals=signals)
