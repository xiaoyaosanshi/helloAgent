"""ReAct 教学项目：让模型在“思考 -> 行动 -> 观察”中完成任务。"""
import ast
import json
import operator
from llm_client import LLMClient


class ToolBox:
    """工具箱：集中注册工具，并阻止模型调用不存在的工具。"""

    def __init__(self):
        self.tools = {"calculator": self.calculator, "knowledge": self.knowledge}

    def descriptions(self) -> str:
        return (
            "calculator: 计算四则运算，输入 expression，例如 '(123+456)*789/12'。\n"
            "knowledge: 查询本地演示知识，输入 query，例如 'Python' 或 'ReAct'。"
        )

    def run(self, name: str, arguments: dict) -> str:
        """执行工具；错误也作为观察结果返回给模型，帮助下一轮纠正。"""
        if name not in self.tools:
            return f"工具错误：不存在 {name}。可用工具只有：{', '.join(self.tools)}。"
        try:
            return self.tools[name](**arguments)
        except (TypeError, ValueError, SyntaxError) as error:
            return f"工具参数错误：{error}。请检查 arguments 后重试。"

    def calculator(self, expression: str) -> str:
        """安全计算基本数学表达式，不使用危险的 eval。"""
        allowed = {
            ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
            ast.Div: operator.truediv, ast.USub: operator.neg,
        }

        def evaluate(node):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in allowed:
                return allowed[type(node.op)](evaluate(node.left), evaluate(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in allowed:
                return allowed[type(node.op)](evaluate(node.operand))
            raise ValueError("只允许数字和 + - * / 括号")

        return str(evaluate(ast.parse(expression, mode="eval").body))

    def knowledge(self, query: str) -> str:
        """本地知识工具，便于没有搜索 API 时也能演示 ReAct 流程。"""
        data = {
            "react": "ReAct 将推理、工具调用和观察结果交替组合。",
            "python": "Python 是强调可读性的解释型编程语言。",
        }
        return data.get(query.lower(), "没有找到本地知识；请换一个关键词。")


SYSTEM_PROMPT = """你是 ReAct 智能体。根据任务决定下一步。只输出一个 JSON 对象，禁止 Markdown：
继续调用工具：{"thought":"简短说明下一步", "action":{"tool":"工具名", "arguments":{}}}
任务完成：{"thought":"简短说明", "final":"给用户的中文答案"}
可用工具：
{tools}
"""


def parse_json(text: str) -> dict:
    """严格解析 JSON；格式不对时让上层把错误反馈给模型。"""
    return json.loads(text.strip().removeprefix("```json").removesuffix("```").strip())


def run_agent(task: str, max_steps: int = 6) -> str:
    client, tools = LLMClient(), ToolBox()
    messages = [{"role": "system", "content": SYSTEM_PROMPT.format(tools=tools.descriptions())},
                {"role": "user", "content": f"任务：{task}"}]
    for step in range(1, max_steps + 1):
        raw = client.ask(messages)
        print(f"\n第 {step} 轮模型输出：{raw}")
        try:
            result = parse_json(raw)
        except json.JSONDecodeError:
            messages.append({"role": "user", "content": "格式错误：请只输出合法 JSON，重新回答。"})
            continue
        if "final" in result:
            return result["final"]
        action = result.get("action", {})
        observation = tools.run(action.get("tool", ""), action.get("arguments", {}))
        print(f"观察结果：{observation}")
        messages.append({"role": "assistant", "content": raw})
        messages.append({"role": "user", "content": f"Observation: {observation}"})
    return "达到最大循环次数，任务停止。"


if __name__ == "__main__":
    question = input("请输入任务（例如：计算 (123+456)*789/12）：\n")
    print("\n最终答案：", run_agent(question))
