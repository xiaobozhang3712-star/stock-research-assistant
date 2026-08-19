"""数据抓取脚本：接入 akshare 行情与财务数据。"""
import argparse

import akshare as ak
import pandas as pd

from app.config import settings


def fetch_daily_quotes(code: str, start: str, end: str) -> pd.DataFrame:
    """抓取日线行情。"""
    symbol = code.split(".")[0]
    df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start.replace("-", ""), end_date=end.replace("-", ""), adjust="qfq")
    df.rename(columns={"日期": "trade_date", "开盘": "open", "最高": "high", "最低": "low", "收盘": "close", "成交量": "volume", "成交额": "amount", "换手率": "turnover", "涨跌幅": "pct_change"}, inplace=True)
    return df


def fetch_financials(code: str) -> pd.DataFrame:
    """抓取财务指标。"""
    symbol = code.split(".")[0]
    return ak.stock_financial_abstract(symbol=symbol)


def main() -> None:
    parser = argparse.ArgumentParser(description="行情/财务数据抓取")
    parser.add_argument("--code", required=True, help="股票代码，如 600519.SH")
    parser.add_argument("--start", default="20240101")
    parser.add_argument("--end", default="20241231")
    parser.add_argument("--type", choices=["quote", "financial", "all"], default="all")
    args = parser.parse_args()

    if args.type in ("quote", "all"):
        df = fetch_daily_quotes(args.code, args.start, args.end)
        df.to_csv(f"data/{args.code}_daily.csv", index=False)
        print(f"[行情] {args.code}: {len(df)} 条 -> data/{args.code}_daily.csv")

    if args.type in ("financial", "all"):
        df = fetch_financials(args.code)
        df.to_csv(f"data/{args.code}_financial.csv", index=False)
        print(f"[财务] {args.code}: {len(df)} 条 -> data/{args.code}_financial.csv")


if __name__ == "__main__":
    main()
