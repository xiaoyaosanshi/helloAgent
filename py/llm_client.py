from __future__ import annotations

from openai import OpenAI


class OpenAICompatibleClient:
    """
    用于调用任何兼容 OpenAI 接口的大语言模型服务。
    """

    def __init__(self, model: str, api_key: str, base_url: str):
        self.model = model
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def generate(self, prompt: str, system_prompt: str) -> str:
        """调用 LLM API 生成回应。"""
        print("正在调用大语言模型...")
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ]
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=False,
            )
            answer = response.choices[0].message.content
            print("大语言模型响应成功。")
            return answer or ""
        except Exception as exc:
            print(f"调用 LLM API 时发生错误: {exc}")
            return "错误: 调用语言模型服务时出错。"
