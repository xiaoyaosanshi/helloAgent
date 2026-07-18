"""Plan-and-Solve 项目的模型客户端。"""
import os
from dotenv import load_dotenv
from openai import OpenAI


class LLMClient:
    def __init__(self):
        load_dotenv()
        key, self.model = os.getenv("LLM_API_KEY"), os.getenv("LLM_MODEL_ID")
        if not key or not self.model:
            raise ValueError("请配置 .env 中的 LLM_API_KEY 和 LLM_MODEL_ID。")
        self.client = OpenAI(api_key=key, base_url=os.getenv("LLM_BASE_URL") or None, timeout=60)

    def ask(self, messages: list[dict[str, str]]) -> str:
        response = self.client.chat.completions.create(model=self.model, messages=messages, temperature=0)
        return response.choices[0].message.content or ""
