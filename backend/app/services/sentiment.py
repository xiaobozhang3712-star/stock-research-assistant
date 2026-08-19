"""舆情面分析：新闻、公告、研报情绪。"""
from app.services.base import BaseAnalyzer
from app.schemas.analysis import DimensionScore


class SentimentAnalyzer(BaseAnalyzer):
    """舆情情绪评分（NLP 情感分析）。"""

    name = "舆情面"
    weight = 0.1

    async def analyze(self, code: str) -> DimensionScore:
        # TODO: 接入新闻/公告数据 + 情感模型（可调 LLM 批量打标）
        sentiment_score = 0.6  # 归一化情绪值 0-1，0.5 中性
        news_count = 12
        positive_ratio = 0.58

        score = 50.0 + (sentiment_score - 0.5) * 120 + (positive_ratio - 0.5) * 60
        score = min(max(score, 0), 100)

        signals = [f"近{news_count}条资讯", f"正面占比 {positive_ratio * 100:.0f}%"]
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary="舆情整体偏正面，关注度适中", signals=signals)
