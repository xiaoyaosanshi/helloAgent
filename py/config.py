"""
项目配置。

暂时不使用环境变量，直接在这里填写你自己的服务配置即可。
"""

API_KEY = "sk-31b5aaad31f940d49881825e13c91f23"
BASE_URL = "https://api.deepseek.com"
MODEL_ID = "deepseek-v4-flash"
TAVILY_API_KEY = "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"


def validate_llm_config() -> None:
    missing = []
    if API_KEY == "YOUR_API_KEY":
        missing.append("API_KEY")
    if BASE_URL == "YOUR_BASE_URL":
        missing.append("BASE_URL")
    if MODEL_ID == "YOUR_MODEL_ID":
        missing.append("MODEL_ID")

    if missing:
        names = "、".join(missing)
        raise ValueError(f"请先在 config.py 中配置: {names}")


def validate_tavily_config() -> str:
    if TAVILY_API_KEY == "YOUR_TAVILY_API_KEY":
        raise ValueError("请先在 config.py 中配置: TAVILY_API_KEY")
    return TAVILY_API_KEY
