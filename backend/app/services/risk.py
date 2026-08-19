"""风险引擎：财务风险、质押、商誉、减持、ST 等预警。"""
from app.schemas.analysis import RiskItem


class RiskEngine:
    """个股风险扫描器。"""

    async def scan(self, code: str) -> list[RiskItem]:
        """扫描全部风险项，返回风险列表（按等级排序）。"""
        risks: list[RiskItem] = []
        # TODO: 接入质押比例、商誉占比、减持公告、诉讼、ST 标记等数据
        risks.extend(await self._financial_risk(code))
        risks.extend(await self._special_risk(code))
        return sorted(risks, key=lambda r: {"high": 0, "medium": 1, "low": 2}[r.level])

    async def _financial_risk(self, code: str) -> list[RiskItem]:
        # 占位：财务风险检查（连续亏损、高负债、现金流恶化）
        return []

    async def _special_risk(self, code: str) -> list[RiskItem]:
        # 占位：质押/商誉/减持/诉讼
        return []
