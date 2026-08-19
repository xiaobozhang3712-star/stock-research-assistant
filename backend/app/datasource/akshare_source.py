"""akshare 数据源实现：全部外部数据访问统一入口，带 TTL 缓存与降级处理。

说明：本服务器环境中东财 push2 行情接口会拒绝 Python 请求（TLS 指纹拦截），
因此行情/资金流走新浪与同花顺通道，新闻仍走东财（可用），财务走新浪。
所有函数均不抛异常 —— 数据获取失败时返回 None / 空结构，由上层服务降级处理。
"""
from __future__ import annotations

from functools import wraps

import pandas as pd

from app.core.cache import ttl_cache
from app.core.logger import logger


def _safe(fn):
    """捕获所有异常并记录日志，返回 None。"""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"[datasource] {fn.__name__} 调用失败: {exc}")
            return None

    return wrapper


def _sina_symbol(code: str) -> str:
    """转新浪格式：sh600519 / sz000858 / bj430047。"""
    c = code.split(".")[0]
    market = "sh" if c[0] in "69" else "sz" if c[0] in "0123" else "bj"
    return f"{market}{c}"


def _num(value) -> float | None:
    """安全转 float：容忍 '%'、','、'亿'/'万' 单位与缺失值。"""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        s = str(value).replace("%", "").replace(",", "").strip()
        if not s or s in ("-", "--", "None", "nan"):
            return None
        if s.endswith("亿"):
            return float(s[:-1]) * 1e8
        if s.endswith("万"):
            return float(s[:-1]) * 1e4
        return float(s)
    except (ValueError, TypeError):
        return None


# ============================================================
# 股票基础信息
# ============================================================

@_safe
@ttl_cache(ttl=6 * 3600)
def get_stock_list() -> pd.DataFrame:
    """全量 A 股代码表 [code, name]。"""
    import akshare as ak

    df = ak.stock_info_a_code_name()
    return df


@_safe
def search_stocks(q: str, limit: int = 20) -> list[dict]:
    """按代码/名称搜索。"""
    import akshare as ak

    df = ak.stock_info_a_code_name()
    q = q.strip().upper()
    if not q:
        return []
    code_hit = df[df["code"].str.startswith(q)].head(limit)
    name_hit = df[df["name"].str.contains(q, na=False)].head(limit)
    merged = pd.concat([code_hit, name_hit]).drop_duplicates(subset="code").head(limit)
    result = []
    for row in merged.itertuples():
        c = str(row.code)
        exchange = "SH" if c[0] in "69" else "SZ" if c[0] in "0123" else "BJ"
        result.append({"code": f"{c}.{exchange}", "name": str(row.name), "exchange": exchange})
    return result


@_safe
def get_stock_detail(code: str) -> dict | None:
    """个股基础信息（名称等；行业字段依赖东财，不可用时为 None）。"""
    df = get_stock_list()
    if df is None or df.empty:
        return {"code": code, "name": "", "industry": None}
    c = code.split(".")[0]
    hit = df[df["code"] == c]
    return {
        "code": code,
        "name": str(hit.iloc[0]["name"]) if not hit.empty else "",
        "industry": None,
    }


# ============================================================
# 行情数据（新浪通道）
# ============================================================

@_safe
@ttl_cache(ttl=5 * 60)
def get_kline(code: str, days: int = 250) -> pd.DataFrame:
    """日 K 线（前复权），列: trade_date/open/high/low/close/volume/amount/turnover/pct_change。"""
    import akshare as ak

    df = ak.stock_zh_a_daily(symbol=_sina_symbol(code), adjust="qfq")
    if df is None or df.empty:
        return pd.DataFrame()
    df = df.rename(columns={"date": "trade_date"})
    closes = df["close"].astype(float)
    df["pct_change"] = (closes.pct_change() * 100).round(2)
    df = df[["trade_date", "open", "high", "low", "close", "volume", "amount", "turnover", "pct_change"]].tail(days)
    return df


@_safe
def get_realtime_quote(code: str) -> dict | None:
    """最新行情快照。"""
    df = get_kline(code, days=5)
    if df is None or df.empty:
        return None
    last = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else last
    close, prev_close = _num(last["close"]), _num(prev["close"])
    pct = (close / prev_close - 1) * 100 if close and prev_close else None
    return {
        "code": code,
        "close": close,
        "pct_change": round(pct, 2) if pct is not None else None,
        "volume": _num(last["volume"]),
        "amount": _num(last["amount"]),
        "trade_date": str(last["trade_date"]),
    }


# ============================================================
# 财务数据（新浪通道）
# ============================================================

@_safe
@ttl_cache(ttl=60 * 60)
def get_financials(code: str) -> dict | None:
    """最新财务指标：ROE / 营收增速 / 净利增速 / 毛利率 / 负债率 / EPS。

    数据表结构：列0=选项(分组)，列1=指标名，其余列=报告期。
    """
    import akshare as ak

    symbol = code.split(".")[0]
    df = ak.stock_financial_abstract(symbol=symbol)
    if df is None or df.empty:
        return None
    df = df.set_index(df.columns[1])
    df = df[~df.index.duplicated(keep="first")]  # 指标名去重
    periods = [c for c in df.columns if str(c)[:4].isdigit()]
    if not periods:
        return None

    def pick(metric: str) -> float | None:
        for p in periods[:3]:
            try:
                v = df.loc[metric, p]
            except KeyError:
                continue
            n = _num(v)
            if n is not None:
                return n
        return None

    return {
        "report_date": str(periods[0]),
        "revenue": pick("营业总收入"),
        "revenue_yoy": pick("营业总收入增长率"),
        "net_profit": pick("归母净利润"),
        "profit_yoy": pick("归属母公司净利润增长率"),
        "gross_margin": pick("毛利率"),
        "roe": pick("净资产收益率(ROE)"),
        "debt_ratio": pick("资产负债率"),
        "eps": pick("基本每股收益"),
        "bps": pick("每股净资产"),
    }


# ============================================================
# 资金流向（同花顺通道）
# ============================================================

@_safe
@ttl_cache(ttl=10 * 60)
def get_capital_flow(code: str) -> dict | None:
    """当日资金净流入（同花顺全市场即时资金流）。"""
    import akshare as ak

    c = code.split(".")[0]
    df = ak.stock_fund_flow_individual(symbol="即时")
    if df is None or df.empty:
        return None
    hit = df[df["股票代码"].astype(str) == c]
    if hit.empty:
        return None
    row = hit.iloc[0]

    def col(*names):
        for n in names:
            if n in df.columns:
                return _num(row[n])
        return None

    net = col("净额", "资金净流入")
    inflow = col("流入资金")
    outflow = col("流出资金")
    if net is None and inflow is not None and outflow is not None:
        net = inflow - outflow
    amount = col("成交额")
    return {
        "trade_date": "",
        "main_net": net,
        "main_ratio": (net / amount * 100) if net is not None and amount else None,
        "main_net_5d": None,
        "close": col("最新价"),
    }


# ============================================================
# 估值数据（PE 由价格与 EPS 估算；历史分位依赖东财，不可用时为 None）
# ============================================================

@_safe
@ttl_cache(ttl=60 * 60)
def get_valuation(code: str) -> dict | None:
    """估值：PE(TTM 估算) / PB 估算，历史分位暂不可用。"""
    quote = get_realtime_quote(code)
    fin = get_financials(code)
    if not quote or quote.get("close") is None:
        return None
    close = quote["close"]
    eps = (fin or {}).get("eps")
    bps = (fin or {}).get("bps")
    return {
        "trade_date": quote.get("trade_date", ""),
        "pe": round(close / eps, 2) if eps else None,
        "pe_ttm": round(close / eps, 2) if eps else None,
        "pb": round(close / bps, 2) if bps else None,
        "ps_ttm": None,
        "total_mv": None,
        "pe_percentile": None,
    }


# ============================================================
# 舆情新闻（东财通道，可用）
# ============================================================

_POS_WORDS = {"增长", "上涨", "涨停", "利好", "中标", "签约", "突破", "创新高", "回购", "增持", "超预期", "扭亏", "盈利", "获批", "合作", "扩产", "预增", "新高"}
_NEG_WORDS = {"下跌", "跌停", "利空", "亏损", "减持", "质押", "处罚", "违规", "立案", "调查", "诉讼", "退市", "预亏", "下滑", "爆雷", "违约", "警示", "冻结", "商誉减值", "问询"}


@_safe
@ttl_cache(ttl=15 * 60)
def get_news(code: str, limit: int = 20) -> list[dict]:
    """个股新闻列表 + 关键词情绪。"""
    import akshare as ak

    symbol = code.split(".")[0]
    df = ak.stock_news_em(symbol=symbol)
    if df is None or df.empty:
        return []
    items = []
    for row in df.head(limit).itertuples():
        title = str(getattr(row, "新闻标题", ""))
        content = str(getattr(row, "新闻内容", ""))
        text = title + content
        pos = sum(1 for w in _POS_WORDS if w in text)
        neg = sum(1 for w in _NEG_WORDS if w in text)
        items.append({
            "title": title,
            "time": str(getattr(row, "发布时间", ""))[:16],
            "source": str(getattr(row, "文章来源", "")),
            "url": str(getattr(row, "新闻链接", "")),
            "sentiment": "positive" if pos > neg else "negative" if neg > pos else "neutral",
        })
    return items


# ============================================================
# 市场总览（新浪通道）
# ============================================================

@_safe
@ttl_cache(ttl=60)
def get_market_overview() -> dict | None:
    """大盘指数 + 涨跌分布 + 涨幅榜。"""
    import akshare as ak

    indices = []
    for symbol, kw in (("sh000001", "上证指数"), ("sz399001", "深证成指"), ("sz399006", "创业板指"), ("sh000688", "科创50")):
        try:
            df = ak.stock_zh_index_daily(symbol=symbol)
            if df is None or len(df) < 2:
                continue
            close = _num(df.iloc[-1]["close"])
            prev = _num(df.iloc[-2]["close"])
            pct = (close / prev - 1) * 100 if close and prev else None
            indices.append({"name": kw, "close": close, "pct_change": round(pct, 2) if pct is not None else None, "amount": None})
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"[datasource] 指数 {kw} 获取失败: {exc}")

    # 涨跌分布与涨幅榜：同花顺全市场资金流表（含涨跌幅）
    ff = ak.stock_fund_flow_individual(symbol="即时")
    up = down = flat = 0
    gainers = []
    if ff is not None and not ff.empty and "涨跌幅" in ff.columns:
        ff["涨跌幅"] = pd.to_numeric(ff["涨跌幅"].astype(str).str.replace("%", ""), errors="coerce")
        pct = ff["涨跌幅"].dropna()
        up = int((pct > 0).sum())
        down = int((pct < 0).sum())
        flat = int((pct == 0).sum())
        for row in ff.nlargest(10, "涨跌幅").itertuples():
            c = str(getattr(row, "股票代码", ""))
            exchange = "SH" if c[0] in "69" else "SZ" if c[0] in "0123" else "BJ"
            gainers.append({
                "code": f"{c}.{exchange}", "name": str(getattr(row, "股票简称", "")),
                "close": _num(getattr(row, "最新价", None)), "pct_change": _num(getattr(row, "涨跌幅", None)),
            })

    return {"indices": indices, "breadth": {"up": up, "down": down, "flat": flat}, "gainers": gainers}
