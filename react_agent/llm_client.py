"""把模型调用细节集中在这里，主程序只负责智能体逻辑。"""
import os
from openai import OpenAI
from dotenv import load_dotenv


class LLMClient:
    """一个最小的、兼容 OpenAI Chat Completions 的客户端。"""

    def __init__(self):
        load_dotenv()
        api_key = os.getenv("LLM_API_KEY")
        self.model = os.getenv("LLM_MODEL_ID")
        base_url = os.getenv("LLM_BASE_URL") or None
        if not api_key or not self.model:
            raise ValueError("请复制 .env.example 为 .env，并填写 LLM_API_KEY 与 LLM_MODEL_ID。")
        self.client = OpenAI(api_key=api_key, base_url=base_url, timeout=60)

    def ask(self, messages: list[dict[str, str]]) -> str:
        """发送一轮对话，并返回模型完整文本。"""
        response = self.client.chat.completions.create(
            model=self.model, messages=messages, temperature=0
        )
        return response.choices[0].message.content or ""
