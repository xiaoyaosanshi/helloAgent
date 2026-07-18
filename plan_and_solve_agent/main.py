"""Plan-and-Solve 教学项目：先获得完整计划，再按顺序执行每一步。"""
import json
from llm_client import LLMClient


PLAN_PROMPT = """你是任务规划器。把用户任务拆成不超过 6 个可执行步骤。
只返回 JSON 数组，每个元素为 {"step": 1, "instruction": "具体动作"}。禁止 Markdown。"""
SOLVE_PROMPT = """你是严谨的执行者。根据原任务、完整计划、已完成步骤，完成当前步骤。
给出该步骤的结果；计算要展示过程，信息不足要明确指出。"""


def make_plan(client: LLMClient, task: str) -> list[dict]:
    """第一阶段：一次性生成计划，并在程序中验证其结构。"""
    raw = client.ask([{"role": "system", "content": PLAN_PROMPT}, {"role": "user", "content": task}])
    plan = json.loads(raw.strip().removeprefix("```json").removesuffix("```").strip())
    if not isinstance(plan, list) or not all("instruction" in item for item in plan):
        raise ValueError("模型计划格式不正确，请重新运行。")
    return plan


def solve(client: LLMClient, task: str, plan: list[dict]) -> str:
    """第二阶段：严格按计划序号执行，每步的结果成为下一步上下文。"""
    completed = []
    for item in plan:
        prompt = f"原任务：{task}\n完整计划：{json.dumps(plan, ensure_ascii=False)}\n已完成：{completed}\n当前步骤：{item['instruction']}"
        result = client.ask([{"role": "system", "content": SOLVE_PROMPT}, {"role": "user", "content": prompt}])
        completed.append({"step": item.get("step"), "result": result})
        print(f"\n步骤 {item.get('step')}：{item['instruction']}\n结果：{result}")
    return client.ask([{"role": "user", "content": f"根据任务“{task}”和步骤结果 {completed}，给出简洁最终答案。"}])


if __name__ == "__main__":
    task = input("请输入一个需要多步处理的任务：\n")
    llm = LLMClient()
    plan = make_plan(llm, task)
    print("\n生成的计划：")
    for item in plan:
        print(f"{item.get('step')}. {item['instruction']}")
    print("\n最终答案：\n", solve(llm, task, plan))
