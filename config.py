"""配置管理模块"""
import os
from typing import Dict, Any
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Config:
    """配置类"""

    # API密钥配置
    QWEN_API_KEY = os.getenv("QWEN_API_KEY") or os.getenv("DASHSCOPE_API_KEY", "")
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    DOUBAO_API_KEY = os.getenv("DOUBAO_API_KEY", "")

    # 模型配置
    MODEL_CONFIGS: Dict[str, Dict[str, Any]] = {
        "qwen-max": {
            "api_key": QWEN_API_KEY,
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "max_tokens": 8000,
            "display_name": "通义千问 Max"
        },
        "qwen-plus": {
            "api_key": QWEN_API_KEY,
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "max_tokens": 8000,
            "display_name": "通义千问 Plus"
        },
        "qwen-turbo": {
            "api_key": QWEN_API_KEY,
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "max_tokens": 8000,
            "display_name": "通义千问 Turbo"
        },
        "deepseek-chat": {
            "api_key": DEEPSEEK_API_KEY,
            "base_url": "https://api.deepseek.com/v1",
            "max_tokens": 4096,
            "display_name": "DeepSeek Chat"
        },
        "deepseek-coder": {
            "api_key": DEEPSEEK_API_KEY,
            "base_url": "https://api.deepseek.com/v1",
            "max_tokens": 4096,
            "display_name": "DeepSeek Coder"
        },
        "doubao-pro": {
            "api_key": DOUBAO_API_KEY,
            "base_url": "https://ark.cn-beijing.volces.com/api/v3",
            "max_tokens": 4096,
            "display_name": "豆包 Pro"
        },
        "doubao-lite": {
            "api_key": DOUBAO_API_KEY,
            "base_url": "https://ark.cn-beijing.volces.com/api/v3",
            "max_tokens": 4096,
            "display_name": "豆包 Lite"
        }
    }

    # 默认配置
    DEFAULT_MODEL = "qwen-plus"
    MAX_TOKENS = 8000
    TEMPERATURE = 0.7
    TOP_P = 0.9

    # 文件配置
    OUTPUT_DIR = "outputs"
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_FILE_TYPES = ["pdf", "docx"]

    # 提示词配置
    PROMPT_TEMPLATES_DIR = "templates/prompts"

    @classmethod
    def get_model_config(cls, model: str) -> Dict[str, Any]:
        """获取指定模型的配置"""
        if model not in cls.MODEL_CONFIGS:
            raise ValueError(f"不支持的模型: {model}")
        return cls.MODEL_CONFIGS[model]

    @classmethod
    def get_available_models(cls) -> Dict[str, str]:
        """获取可用模型列表"""
        available = {}
        for model_id, config in cls.MODEL_CONFIGS.items():
            if config.get("api_key"):
                available[model_id] = config["display_name"]
        return available

    @classmethod
    def validate_api_key(cls, model: str) -> bool:
        """验证模型API密钥是否配置"""
        try:
            config = cls.get_model_config(model)
            return bool(config.get("api_key"))
        except ValueError:
            return False
