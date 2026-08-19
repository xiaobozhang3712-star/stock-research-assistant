"""AI 研判报告生成器：基于六维分析结果调用 LLM 生成结构化研报。"""
from app.schemas.analysis import AnalysisOverview, AnalysisReport, ReportRequest


class ReportGenerator:
    """调用 LLM 生成投资研判报告。"""

    async def generate(self, overview: AnalysisOverview, req: ReportRequest) -> AnalysisReport:
        # TODO: 接入 LLM（openai SDK / 国产模型），构造 prompt 并流式输出
        # 骨架阶段返回模板化内容，保证接口可用
        dim_lines = "\n".join(f"- {d.name}: {d.score}分 - {d.summary}" for d in overview.dimensions)
        sections = {
            "一、核心观点": f"{overview.name}({overview.code}) 综合评分 {overview.total_score}，评级「{overview.rating}」。",
            "二、六维扫描": dim_lines,
            "三、关键逻辑": "（待 LLM 生成：核心驱动、业绩拐点、催化因素）",
            "四、风险提示": "（待 LLM 生成：结合风险引擎输出）",
        }
        return AnalysisReport(
            code=overview.code,
            name=overview.name,
            title=f"{overview.name} 投资研判报告",
            sections=sections,
            conclusion=f"综合研判：{overview.rating}。评分 {overview.total_score}/100。",
        )
