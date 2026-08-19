"""应用配置：基于 pydantic-settings 从环境变量/.env 加载。"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # 应用
    app_name: str = "智能投研助手"
    app_env: str = "dev"
    debug: bool = True
    secret_key: str = "change-me"
    api_prefix: str = "/api/v1"

    # MySQL
    mysql_host: str = "127.0.0.1"
    mysql_port: int = 3306
    mysql_user: str = "invest"
    mysql_password: str = "invest123"
    mysql_db: str = "stock_research"

    # 数据源
    data_provider: str = "akshare"  # akshare | tushare
    tushare_token: str = ""

    # LLM
    llm_provider: str = "openai"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"

    # 缓存
    redis_url: str = "redis://127.0.0.1:6379/0"
    cache_ttl: int = 300

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}?charset=utf8mb4"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
