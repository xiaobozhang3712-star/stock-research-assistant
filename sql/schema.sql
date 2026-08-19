-- ============================================
-- 智能投研助手 · 数据库初始化脚本 (MySQL 8.0)
-- ============================================

CREATE DATABASE IF NOT EXISTS stock_research DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE stock_research;

-- 股票基础信息
CREATE TABLE IF NOT EXISTS stock (
    id           BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    code         VARCHAR(10)  NOT NULL COMMENT '股票代码 600519.SH',
    name         VARCHAR(64)  NOT NULL COMMENT '股票名称',
    exchange     VARCHAR(8)   NOT NULL COMMENT '交易所 SH/SZ/BJ',
    industry     VARCHAR(64)  DEFAULT NULL COMMENT '所属行业',
    listing_date DATE         DEFAULT NULL COMMENT '上市日期',
    total_share  FLOAT        DEFAULT NULL COMMENT '总股本(亿)',
    float_share  FLOAT        DEFAULT NULL COMMENT '流通股本(亿)',
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_stock_code (code),
    KEY idx_stock_name (name)
) ENGINE = InnoDB COMMENT '股票基础信息';

-- 日线行情
CREATE TABLE IF NOT EXISTS daily_quote (
    id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    code       VARCHAR(10) NOT NULL COMMENT '股票代码',
    trade_date DATE        NOT NULL COMMENT '交易日期',
    open       FLOAT       NOT NULL COMMENT '开盘价',
    high       FLOAT       NOT NULL COMMENT '最高价',
    low        FLOAT       NOT NULL COMMENT '最低价',
    close      FLOAT       NOT NULL COMMENT '收盘价',
    volume     FLOAT       NOT NULL COMMENT '成交量(手)',
    amount     FLOAT       NOT NULL COMMENT '成交额(元)',
    turnover   FLOAT       DEFAULT NULL COMMENT '换手率%',
    pct_change FLOAT       DEFAULT NULL COMMENT '涨跌幅%',
    UNIQUE KEY uk_quote_code_date (code, trade_date),
    KEY idx_quote_date (trade_date)
) ENGINE = InnoDB COMMENT '日线行情';

-- 财务指标（报告期维度）
CREATE TABLE IF NOT EXISTS financial_indicator (
    id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    code           VARCHAR(10) NOT NULL COMMENT '股票代码',
    report_date    VARCHAR(10) NOT NULL COMMENT '报告期 YYYY-MM-DD',
    revenue        FLOAT       DEFAULT NULL COMMENT '营业收入(元)',
    revenue_yoy    FLOAT       DEFAULT NULL COMMENT '营收同比%',
    net_profit     FLOAT       DEFAULT NULL COMMENT '归母净利润(元)',
    profit_yoy     FLOAT       DEFAULT NULL COMMENT '净利同比%',
    gross_margin   FLOAT       DEFAULT NULL COMMENT '毛利率%',
    roe            FLOAT       DEFAULT NULL COMMENT 'ROE%',
    debt_ratio     FLOAT       DEFAULT NULL COMMENT '资产负债率%',
    eps            FLOAT       DEFAULT NULL COMMENT '每股收益',
    bps            FLOAT       DEFAULT NULL COMMENT '每股净资产',
    ocf_per_share  FLOAT       DEFAULT NULL COMMENT '每股经营现金流',
    created_at     DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_fin_code_period (code, report_date)
) ENGINE = InnoDB COMMENT '财务指标';

-- 六维分析结果快照
CREATE TABLE IF NOT EXISTS analysis_result (
    id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    code        VARCHAR(10) NOT NULL COMMENT '股票代码',
    trade_date  VARCHAR(10) NOT NULL COMMENT '分析日期',
    total_score FLOAT       NOT NULL COMMENT '综合评分 0-100',
    rating      VARCHAR(16) NOT NULL COMMENT '评级',
    dimensions  JSON        NOT NULL COMMENT '六维得分',
    summary     TEXT        DEFAULT NULL COMMENT '研判摘要',
    created_at  DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_result_code_date (code, trade_date)
) ENGINE = InnoDB COMMENT '分析结果快照';

-- 风险预警
CREATE TABLE IF NOT EXISTS risk_alert (
    id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    code       VARCHAR(10) NOT NULL COMMENT '股票代码',
    risk_type  VARCHAR(32) NOT NULL COMMENT '风险类型',
    level      VARCHAR(8)  NOT NULL COMMENT '风险等级 high/medium/low',
    title      VARCHAR(128) NOT NULL COMMENT '风险标题',
    detail     TEXT        DEFAULT NULL COMMENT '风险详情',
    created_at DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_risk_code (code)
) ENGINE = InnoDB COMMENT '风险预警';

-- 自选股
CREATE TABLE IF NOT EXISTS watchlist (
    id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id    VARCHAR(64) NOT NULL COMMENT '用户标识',
    code       VARCHAR(10) NOT NULL COMMENT '股票代码',
    note       VARCHAR(255) DEFAULT NULL COMMENT '备注',
    created_at DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_watch_user_code (user_id, code)
) ENGINE = InnoDB COMMENT '自选股';
