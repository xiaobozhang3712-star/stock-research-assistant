"""分析结果与风险预警模型。"""
from datetime import datetime

from sqlalchemy import JSON, BigInteger, DateTime, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class AnalysisResult(Base):
    """个股六维分析结果快照。"""

    __tablename__ = "analysis_result"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(10), index=True, comment="股票代码")
    trade_date: Mapped[str] = mapped_column(String(10), comment="分析日期")
    total_score: Mapped[float] = mapped_column(Float, comment="综合评分 0-100")
    rating: Mapped[str] = mapped_column(String(16), comment="评级 强烈看多/看多/中性/看空/强烈看空")
    dimensions: Mapped[dict] = mapped_column(JSON, comment="六维得分 {dim: {score, summary}}")
    summary: Mapped[str | None] = mapped_column(Text, comment="研判摘要")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class RiskAlert(Base):
    """风险预警记录。"""

    __tablename__ = "risk_alert"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(10), index=True, comment="股票代码")
    risk_type: Mapped[str] = mapped_column(String(32), comment="风险类型")
    level: Mapped[str] = mapped_column(String(8), comment="风险等级 high/medium/low")
    title: Mapped[str] = mapped_column(String(128), comment="风险标题")
    detail: Mapped[str | None] = mapped_column(Text, comment="风险详情")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
