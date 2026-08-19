"""分析研判相关数据模型。"""
from pydantic import BaseModel, Field


class DimensionScore(BaseModel):
    """单个维度的评分与结论。"""

    name: str = Field(..., description="维度名称")
    score: float = Field(..., ge=0, le=100, description="维度得分 0-100")
    weight: float = Field(..., description="权重")
    summary: str = Field(..., description="维度结论摘要")
    signals: list[str] = Field(default_factory=list, description="关键信号")


class AnalysisOverview(BaseModel):
    """六维分析总览。"""

    code: str
    name: str
    trade_date: str
    total_score: float = Field(..., ge=0, le=100, description="综合评分")
    rating: str = Field(..., description="评级")
    dimensions: list[DimensionScore] = Field(..., description="六维得分")
    summary: str = Field(..., description="综合研判摘要")


class RiskItem(BaseModel):
    risk_type: str
    level: str = Field(..., pattern="^(high|medium|low)$")
    title: str
    detail: str | None = None


class AnalysisReport(BaseModel):
    """AI 生成的研究报告。"""

    code: str
    name: str
    title: str
    sections: dict[str, str] = Field(..., description="{章节标题: 内容}")
    conclusion: str
    disclaimer: str = "本报告由 AI 自动生成，仅供研究参考，不构成投资建议。"


class ReportRequest(BaseModel):
    code: str
    focus: list[str] = Field(default_factory=list, description="关注维度")
    style: str = Field(default="balanced", description="balanced | aggressive | conservative")
