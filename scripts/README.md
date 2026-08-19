# 数据抓取与运维脚本

## 抓取行情/财务数据

```bash
# 需要 backend 虚拟环境
cd ../backend && source .venv/bin/activate

python ../scripts/fetch_data.py --code 600519.SH --start 2024-01-01 --end 2024-12-31 --type all
```

## 初始化数据库

```bash
mysql -u root -p < ../sql/schema.sql
```

## 定时任务示例 (crontab)

```bash
# 每个交易日 18:30 抓取全量行情
30 18 * * 1-5 cd /home/zxb/code/stock-research-assistant && bash scripts/cron_daily.sh
```
