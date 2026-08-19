"""分析器基类：统一评分接口。"""
from abc import ABC, abstractmethod

from app.schemas.analysis import DimensionScore


class BaseAnalyzer(ABC):
    """所有维度分析器的抽象基类。"""

    name: str = "base"
    weight: float = 1.0  # 综合评分权重

    @abstractmethod
    async def analyze(self, code: str) -> DimensionScore:
        """对个股执行该维度分析，返回评分与结论。"""
        raise NotImplementedError

    def _score(self, value: float, bands: list[tuple[float, float, float]]) -> float:
        """按分段区间映射得分。

        bands: [(区间下界, 区间上界, 得分)]，取 value 命中的区间得分。
        """
        for lo, hi, s in bands:
            if lo <= value < hi:
                return s
        return 50.0
