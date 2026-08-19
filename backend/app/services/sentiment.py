"""舆情面分析：新闻情绪打分（关键词法）。"""
from app.datasource import get_news
from app.schemas.analysis import DimensionScore
from app.services.base import BaseAnalyzer


class SentimentAnalyzer(BaseAnalyzer):
    """舆情情绪评分。"""

    name = "舆情面"
    weight = 0.1

    async def analyze(self, code: str) -> DimensionScore:
        news = get_news(code) or []
        if not news:
            return DimensionScore(name=self.name, weight=self.weight, score=50.0, summary="暂无舆情数据", signals=["无近期新闻"])

        pos = sum(1 for n in news if n["sentiment"] == "positive")
        neg = sum(1 for n in news if n["sentiment"] == "negative")
        total = len(news)
        pos_ratio = pos / total

        score = 50.0 + (pos - neg) / total * 80
        score = min(max(score, 0), 100)

        hot_titles = [n["title"][:36] for n in news[:3]]
        signals = [f"近期新闻 {total} 条（正面 {pos} / 负面 {neg}）", f"正面占比 {pos_ratio * 100:.0f}%"] + hot_titles
        summary = "舆情整体偏正面" if score >= 65 else "舆情偏负面，注意发酵" if score < 45 else "舆情中性"
        return DimensionScore(name=self.name, weight=self.weight, score=round(score, 1), summary=summary, signals=signals)
