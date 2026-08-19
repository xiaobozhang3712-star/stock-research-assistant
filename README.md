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

### 本机部署（当前环境）

```bash
# 后端
cd backend && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
nohup .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 &

# 前端构建
cd frontend && npm install --registry=https://registry.npmmirror.com && npm run build

# nginx 监听 3002，反代 /api 到 8000（见 /etc/nginx/conf.d/invest.conf）
```

> 数据源说明：行情走新浪、资金流走同花顺、新闻走东财、财务走新浪
> （本服务器环境中东财 push2 行情接口会拒绝 Python 请求，已自动切换通道）。
> 在 `.env` 配置 `LLM_API_KEY` 后，研报将由 LLM 生成叙事版本，否则使用数据模板。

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
- [x] 行情数据接入（新浪通道：日 K、指数）
- [x] 财务数据接入（新浪：ROE/增速/毛利率/负债率）
- [x] 资金流数据接入（同花顺：全市场即时资金流）
- [x] 舆情数据接入（东财个股新闻 + 关键词情绪）
- [x] 六大维度分析引擎（评分 + 信号 + 风险引擎）
- [x] AI 研判报告生成（LLM 优先，未配置 Key 时自动降级模板）
- [x] 前端部署（nginx 反代 + SPA）
- [ ] LLM Key 配置后启用 AI 叙事研报
- [ ] 历史分位估值（东财通道恢复后启用 PE 分位）
- [ ] 自选股后端持久化（当前前端 localStorage）
- [ ] 组合回测

## ⚠️ 免责声明

本项目仅供技术学习与研究使用，不构成任何投资建议。股市有风险，投资需谨慎。
