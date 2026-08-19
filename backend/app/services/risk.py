"""风险引擎：基于真实数据的风险扫描。"""
from app.datasource import get_financials, get_kline, get_news, get_stock_detail, get_valuation
from app.schemas.analysis import RiskItem


class RiskEngine:
    """个股风险扫描器。"""

    async def scan(self, code: str) -> list[RiskItem]:
        risks: list[RiskItem] = []
        risks.extend(await self._special_risk(code))
        risks.extend(await self._financial_risk(code))
        risks.extend(await self._market_risk(code))
        return sorted(risks, key=lambda r: {"high": 0, "medium": 1, "low": 2}[r.level])

    async def _special_risk(self, code: str) -> list[RiskItem]:
        risks = []
        detail = get_stock_detail(code)
        name = (detail or {}).get("name", "")
        if "ST" in name.upper():
            risks.append(RiskItem(risk_type="special", level="high", title="ST 风险警示", detail=f"股票简称含 ST：{name}，存在退市风险"))
        return risks

    async def _financial_risk(self, code: str) -> list[RiskItem]:
        risks = []
        fin = get_financials(code)
        if not fin:
            return risks
        profit_yoy = fin.get("profit_yoy")
        if profit_yoy is not None and profit_yoy < -30:
            risks.append(RiskItem(risk_type="financial", level="high", title="业绩大幅下滑", detail=f"最新报告期净利润同比 {profit_yoy:+.1f}%"))
        debt = fin.get("debt_ratio")
        if debt is not None and debt > 70:
            risks.append(RiskItem(risk_type="financial", level="medium", title="资产负债率偏高", detail=f"资产负债率 {debt:.1f}%"))
        return risks

    async def _market_risk(self, code: str) -> list[RiskItem]:
        risks = []
        df = get_kline(code, days=30)
        if df is not None and len(df) >= 6:
            recent = df["close"].astype(float)
            drop_5d = (recent.iloc[-1] / recent.iloc[-6] - 1) * 100
            if drop_5d < -15:
                risks.append(RiskItem(risk_type="market", level="medium", title="短期急跌", detail=f"近5个交易日累计下跌 {drop_5d:.1f}%"))

        val = get_valuation(code)
        if val and val.get("pe_percentile") is not None and val["pe_percentile"] > 0.95:
            risks.append(RiskItem(risk_type="valuation", level="medium", title="估值处于历史高位", detail=f"PE(TTM) 历史分位 {val['pe_percentile'] * 100:.0f}%"))

        news = get_news(code) or []
        neg = [n for n in news if n["sentiment"] == "negative"]
        if len(neg) >= 5:
            risks.append(RiskItem(risk_type="sentiment", level="medium", title="负面舆情密集", detail=f"近期负面新闻 {len(neg)} 条，如：{neg[0]['title'][:40]}"))
        return risks
