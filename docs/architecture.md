# 系统架构

## 总体架构

```
[Vue3 前端] --REST--> [FastAPI 后端] --SQL--> [MySQL 8.0]
                            |
                            +---> [akshare/tushare 数据源]
                            +---> [LLM 服务 (AI 研判)]
```

## 后端模块划分

| 模块 | 职责 |
|------|------|
| `api/v1` | 路由层：个股 / 分析 / 研报 |
| `services` | 业务层：六维分析器 + 风险引擎 + 编排器 + 报告生成 |
| `models` | ORM 模型：stock / daily_quote / financial_indicator / analysis_result / risk_alert |
| `core` | 配置 / 数据库 / 日志 |
| `utils` | 代码校验等工具 |

## 六维分析流程

```
个股代码
   │
   ├─ FundamentalAnalyzer  ─ 基本面评分 (权重 0.25)
   ├─ TechnicalAnalyzer    ─ 技术面评分 (权重 0.20)
   ├─ CapitalFlowAnalyzer  ─ 资金面评分 (权重 0.15)
   ├─ SentimentAnalyzer    ─ 舆情面评分 (权重 0.10)
   ├─ ValuationAnalyzer    ─ 估值面评分 (权重 0.20)
   │
   ├─ RiskEngine           ─ 风险扫描 (高风险扣分)
   │
   ▼
AnalysisOrchestrator 聚合 → 综合评分 + 评级 → ReportGenerator(LLM) → 研判报告
```

## 数据流

1. `scripts/fetch_data.py` 定时从 akshare 抓取行情/财务数据入库
2. 前端请求分析接口 → 编排器并行执行六维分析
3. 结果快照落库 `analysis_result`，供历史回溯
4. 报告生成调用 LLM，prompt 注入六维结果与风险清单

## 待办（Roadmap）

- [ ] 数据源适配层抽象（akshare → tushare/聚宽可切换）
- [ ] 技术指标计算库（talib 或 pandas 实现）
- [ ] 舆情 NLP 情感模型
- [ ] 北向资金、龙虎榜数据
- [ ] 定时任务（celery/apscheduler）
- [ ] 前端 K 线图接入真实行情
