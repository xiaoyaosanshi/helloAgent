"""Reflection 教学项目：生成初稿、审查初稿、根据审查改进，直到满足停止条件。"""
import json
from llm_client import LLMClient


WRITER = "你是 Python 开发者。按用户要求只生成可运行的 Python 代码，并写必要的中文注释。"
REVIEWER = """你是严格的 Python 代码审查者。检查正确性、边界情况、可读性和复杂度。
只返回 JSON：{"approved": true 或 false, "feedback": "具体建议"}。当代码已足够好时 approved 必须为 true。"""
IMPROVER = "你是 Python 开发者。按审查意见改进代码。只输出完整可运行 Python 代码和必要中文注释。"


def review(client: LLMClient, code: str) -> dict:
    """让审查模型产生机器可读的反馈，避免用关键词判断是否结束。"""
    raw = client.ask([{"role": "system", "content": REVIEWER}, {"role": "user", "content": code}])
    return json.loads(raw.strip().removeprefix("```json").removesuffix("```").strip())


def improve_code(task: str, max_rounds: int = 2) -> str:
    """执行 -> 反思 -> 优化循环；max_rounds 是成本和延迟的安全上限。"""
    client = LLMClient()
    code = client.ask([{"role": "system", "content": WRITER}, {"role": "user", "content": task}])
    print("\n初稿：\n", code)
    for round_no in range(1, max_rounds + 1):
        feedback = review(client, code)
        print(f"\n第 {round_no} 轮审查：{feedback.get('feedback')}")
        if feedback.get("approved") is True:
            print("审查通过，停止优化。")
            break
        code = client.ask([{"role": "system", "content": IMPROVER},
                           {"role": "user", "content": f"原始需求：{task}\n当前代码：\n{code}\n审查意见：{feedback.get('feedback')}"}])
        print(f"\n第 {round_no} 轮优化后代码：\n{code}")
    return code


if __name__ == "__main__":
    task = input("请输入代码需求（例如：写函数找出 1 到 n 的质数）：\n")
    print("\n最终代码：\n", improve_code(task))
