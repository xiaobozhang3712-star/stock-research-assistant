# API 接口文档

Base URL: `/api/v1`

## 个股

### 搜索股票
`GET /stocks/search?q={关键词}`

```json
{ "items": [{ "code": "600519.SH", "name": "贵州茅台", "exchange": "SH", "close": 1680.0 }], "total": 1 }
```

### 个股详情
`GET /stocks/{code}` → `StockInfo`

### K线数据
`GET /stocks/{code}/kline?days=120` → `KlineItem[]`

## 分析研判

### 六维分析
`GET /stocks/{code}/analysis`

```json
{
  "code": "600519.SH",
  "name": "贵州茅台",
  "total_score": 72.5,
  "rating": "看多",
  "dimensions": [
    { "name": "基本面", "score": 85.0, "weight": 0.25, "summary": "...", "signals": ["ROE 30.2%"] }
  ],
  "summary": "综合评分 73 分，最强维度为「基本面」..."
}
```

### 风险扫描
`GET /stocks/{code}/risks` → `RiskItem[]`

## AI 研判报告

### 生成报告
`POST /stocks/{code}/report`

```json
{
  "code": "600519.SH",
  "focus": ["基本面", "估值"],
  "style": "balanced"
}
```

响应：`AnalysisReport`（结构化章节 + 结论 + 免责声明）

## 错误码

| 状态码 | 说明 |
|--------|------|
| 400 | 参数错误 |
| 404 | 股票不存在 |
| 429 | 数据源限流 |
| 500 | 服务内部错误 |

所有错误响应：`{ "detail": "错误描述" }`
