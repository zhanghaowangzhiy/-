"""配置管理模块"""
import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # DeepSeek API
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    # LLM 模型配置（硅基流动用这个）
    # 可选：Qwen/Qwen3.5-35B-A3B、deepseek-ai/DeepSeek-V3 等
    llm_model: str = ""

    # 剪映 API
    jianying_api_key: str = ""
    jianying_api_secret: str = ""
    jianying_api_url: str = "https://open.jianying.com/v2/draft"

    # 语音合成
    tts_api_key: str = ""
    tts_region: str = "cn-shanghai"
    tts_audio_url: str = "https://nls-gateway-cn-shanghai.aliyuncs.com/stream/v1/tts"

    # 搜索服务
    search_api_key: str = ""

    # 服务配置
    host: str = "0.0.0.0"
    port: int = 8080
    log_level: str = "info"

    # 视频输出目录
    output_dir: str = "/workspace/projects/outputs"


@lru_cache
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
