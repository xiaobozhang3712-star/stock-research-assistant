# 智能投研助手 · 个股多维分析研判系统

> AI 驱动的个股多维分析研判平台：整合行情、基本面、技术面、资金面、舆情、估值六大维度，输出综合评分与 AI 研判报告。

## 🎯 系统定位

面向个人投资者与投研人员的一站式个股分析工具，以「数据 + 模型 + AI」三层架构，对单只股票进行全维度扫描与智能研判。

## 🧭 六大分析维度

| 维度 | 说明 | 核心指标 |
|------|------|----------|
| 📈 行情面 | 价格走势与量能 | K线、成交量、换手率、振幅 |
| 📊 基本面 | 财务健康与成长性 | ROE、毛利率、营收/净利增速、负债率 |
| 📉 技术面 | 趋势与择时信号 | 均线、MACD、RSI、KDJ、BOLL |
| 💰 资金面 | 主力与北向动向 | 主力净流入、大单占比、北向持仓 |
| 📰 舆情面 | 新闻公告情绪 | 新闻情感分、公告事件、研报覆盖 |
| ⚖️ 估值面 | 估值水位与性价比 | PE/PB/PS、PEG、行业分位 |

## 🏗️ 技术架构

```
┌─────────────────────────────────────────────────┐
│                  前端 (Vue3 + Element Plus)       │
│   个股详情 / 多维雷达图 / 研判报告 / 自选监控      │
└──────────────────────┬──────────────────────────┘
                       │ REST API (FastAPI)
┌──────────────────────▼──────────────────────────┐
│              后端服务 (Python FastAPI)            │
│  ┌──────────┬──────────┬──────────┬──────────┐  │
│  │ 行情服务  │ 财务服务  │ 技术指标  │ 资金流   │  │
│  ├──────────┼──────────┼──────────┼──────────┤  │
│  │ 舆情NLP  │ 估值计算  │ 风险引擎  │ AI研判   │  │
│  └──────────┴──────────┴──────────┴──────────┘  │
└──────────┬──────────────────────────┬───────────┘
           ▼                          ▼
   ┌──────────────┐          ┌──────────────┐
   │  MySQL 8.0   │          │ 数据源适配层   │
   │ (行情/财务库) │          │ akshare/tushare│
   └──────────────┘          │ 聚宽/自建爬虫  │
                             └──────────────┘
```

## 📁 目录结构

```
stock-research-assistant/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── api/v1/         # 接口路由层
│   │   ├── core/           # 配置、日志、安全
│   │   ├── models/         # SQLAlchemy 数据模型
│   │   ├── schemas/        # Pydantic 请求/响应模型
│   │   ├── services/       # 六大维度分析 + AI 研判服务
│   │   └── utils/          # 工具函数
│   └── tests/              # 单元测试
├── frontend/               # Vue3 前端
│   └── src/
│       ├── api/            # 接口封装
│       ├── views/          # 页面
│       ├── components/     # 组件（雷达图、K线图等）
│       ├── stores/         # Pinia 状态
│       └── router/         # 路由
├── sql/                    # 数据库初始化脚本
├── docs/                   # 架构与接口文档
├── scripts/                # 数据抓取与运维脚本
└── docker-compose.yml      # 一键启动编排
```

## 🚀 快速开始

### 后端

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # 配置数据库与 LLM Key
uvicorn app.main:app --reload --port 8000
# API 文档: http://localhost:8000/docs
```

### 前端

```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

### Docker 一键启动

```bash
docker compose up -d          # MySQL + 后端 + 前端
```

## 🔑 核心 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/stocks/{code}/overview` | 个股全景概览 |
| GET | `/api/v1/stocks/{code}/analysis` | 六维分析结果 + 综合评分 |
| GET | `/api/v1/stocks/{code}/report` | AI 研判报告 |
| GET | `/api/v1/stocks/{code}/kline` | K线数据 |
| GET | `/api/v1/stocks/search?q=` | 股票搜索 |
| POST | `/api/v1/watchlist` | 自选股管理 |

## 🗺️ Roadmap

- [x] 项目骨架搭建
- [ ] 行情数据接入（akshare）
- [ ] 财务数据 ETL
- [ ] 六大维度分析引擎
- [ ] AI 研判报告生成（LLM）
- [ ] 自选股与预警推送
- [ ] 组合回测

## ⚠️ 免责声明

本项目仅供技术学习与研究使用，不构成任何投资建议。股市有风险，投资需谨慎。
