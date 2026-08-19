#!/usr/bin/env bash
# 每日行情抓取（示例：抓取自选股列表）
set -euo pipefail

cd "$(dirname "$0")/.."
source backend/.venv/bin/activate

CODES=("600519.SH" "000858.SZ" "300750.SZ")
TODAY=$(date +%Y-%m-%d)
START=$(date -d "-30 days" +%Y-%m-%d)

for code in "${CODES[@]}"; do
  python scripts/fetch_data.py --code "$code" --start "$START" --end "$TODAY" --type quote
done

echo "[$(date '+%F %T')] 行情抓取完成"
