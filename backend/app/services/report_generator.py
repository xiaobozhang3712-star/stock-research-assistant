"""AI 研判报告生成器：优先调用 LLM，失败/未配置时降级为数据模板。"""
import json

from app.config import settings
from app.schemas.analysis import AnalysisOverview, AnalysisReport, ReportRequest

_SYSTEM_PROMPT = """你是一位严谨的证券投资研究员。请基于用户提供的个股六维分析数据，输出结构化投资研判报告。
要求：
1. 语言客观专业，不夸大不承诺收益；
2. 每节 100-200 字，结合数据给出逻辑；
3. 结尾必须包含风险提示。
输出 JSON 格式：{"sections": {"一、核心观点": "...", "二、基本面分析": "...", "三、技术面分析": "...", "四、资金与舆情": "...", "五、估值与风险": "..."}, "conclusion": "..."}"""


def _build_payload(overview: AnalysisOverview, req: ReportRequest) -> dict:
    return {
        "code": overview.code,
        "name": overview.name,
        "total_score": overview.total_score,
        "rating": overview.rating,
        "dimensions": [d.model_dump() for d in overview.dimensions],
        "summary": overview.summary,
        "focus": req.focus,
        "style": req.style,
    }


def _template_report(overview: AnalysisOverview) -> AnalysisReport:
    """无 LLM 时的数据模板报告。"""
    dim_lines = "\n".join(f"- {d.name}（{d.score}分）：{d.summary}" for d in overview.dimensions)
    detail_lines = "\n".join(f"- {d.name}：{'；'.join(d.signals[:4])}" for d in overview.dimensions)
    sections = {
        "一、核心观点": f"{overview.name}（{overview.code}）综合评分 {overview.total_score} 分，评级「{overview.rating}」。{overview.summary}",
        "二、六维扫描": dim_lines,
        "三、关键数据": detail_lines,
        "四、风险提示": "详见风险扫描结果。本报告由系统基于公开数据自动生成，不构成投资建议。",
    }
    return AnalysisReport(
        code=overview.code,
        name=overview.name,
        title=f"{overview.name}（{overview.code}）投资研判报告",
        sections=sections,
        conclusion=f"综合研判：{overview.rating}（{overview.total_score}/100）。建议结合自身风险偏好与持仓情况审慎决策。",
    )


class ReportGenerator:
    """生成研报：LLM 优先，模板兜底。"""

    async def generate(self, overview: AnalysisOverview, req: ReportRequest) -> AnalysisReport:
        if settings.llm_api_key:
            try:
                return await self._generate_by_llm(overview, req)
            except Exception as exc:  # noqa: BLE001
                from app.core.logger import logger

                logger.warning(f"[report] LLM 生成失败，降级模板: {exc}")
        return _template_report(overview)

    async def _generate_by_llm(self, overview: AnalysisOverview, req: ReportRequest) -> AnalysisReport:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
        resp = await client.chat.completions.create(
            model=settings.llm_model,
            temperature=0.4,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(_build_payload(overview, req), ensure_ascii=False)},
            ],
        )
        data = json.loads(resp.choices[0].message.content or "{}")
        sections = data.get("sections") or {}
        if not sections:
            raise ValueError("LLM 返回内容为空")
        return AnalysisReport(
            code=overview.code,
            name=overview.name,
            title=f"{overview.name}（{overview.code}）投资研判报告",
            sections=sections,
            conclusion=data.get("conclusion", ""),
        )
