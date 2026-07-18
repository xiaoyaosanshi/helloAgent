from __future__ import annotations

import argparse
import re
from typing import Callable

from config import API_KEY, BASE_URL, MODEL_ID, validate_llm_config
from llm_client import OpenAICompatibleClient
from prompts import AGENT_SYSTEM_PROMPT
from tools import available_tools


MAX_STEPS = 5


def truncate_to_first_thought_action(text: str) -> str:
    """如果模型一次输出了多组 Thought-Action，只保留第一组。"""
    match = re.search(
        r"(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)",
        text,
        re.DOTALL,
    )
    if not match:
        return text.strip()
    return match.group(1).strip()


def parse_action(llm_output: str) -> str | None:
    match = re.search(r"Action:\s*(.*)", llm_output, re.DOTALL)
    if not match:
        return None
    return match.group(1).strip()


def parse_finish(action: str) -> str | None:
    match = re.fullmatch(r"Finish\[(.*)\]", action, re.DOTALL)
    if not match:
        return None
    return match.group(1).strip()


def parse_tool_call(action: str) -> tuple[str, dict[str, str]] | None:
    match = re.fullmatch(r"(\w+)\((.*)\)", action, re.DOTALL)
    if not match:
        return None

    tool_name, args_text = match.groups()
    kwargs = dict(re.findall(r'(\w+)="([^"]*)"', args_text))
    return tool_name, kwargs


def execute_action(
    action: str,
    tools: dict[str, Callable[..., str]],
) -> tuple[bool, str]:
    final_answer = parse_finish(action)
    if final_answer is not None:
        return True, final_answer

    tool_call = parse_tool_call(action)
    if tool_call is None:
        return False, (
            "错误: Action 格式无效。请使用 "
            'function_name(arg_name="arg_value") 或 Finish[最终答案]。'
        )

    tool_name, kwargs = tool_call
    tool = tools.get(tool_name)
    if tool is None:
        return False, f"错误: 未定义的工具 '{tool_name}'。"

    try:
        return False, tool(**kwargs)
    except TypeError as exc:
        return False, f"错误: 工具参数不匹配 - {exc}"


def run_agent(user_prompt: str, max_steps: int = MAX_STEPS) -> str | None:
    validate_llm_config()

    llm = OpenAICompatibleClient(
        model=MODEL_ID,
        api_key=API_KEY,
        base_url=BASE_URL,
    )

    prompt_history = [f"用户请求: {user_prompt}"]
    print(f"用户输入: {user_prompt}\n" + "=" * 40)

    for index in range(max_steps):
        print(f"--- 循环 {index + 1} ---\n")

        full_prompt = "\n".join(prompt_history)
        llm_output = llm.generate(full_prompt, system_prompt=AGENT_SYSTEM_PROMPT)
        llm_output = truncate_to_first_thought_action(llm_output)

        print(f"模型输出:\n{llm_output}\n")
        prompt_history.append(llm_output)

        action = parse_action(llm_output)
        if action is None:
            observation = (
                "错误: 未能解析到 Action 字段。请确保回复严格遵循 "
                "'Thought: ... Action: ...' 的格式。"
            )
            observation_text = f"Observation: {observation}"
            print(f"{observation_text}\n" + "=" * 40)
            prompt_history.append(observation_text)
            continue

        is_finished, result = execute_action(action, available_tools)
        if is_finished:
            print(f"任务完成，最终答案: {result}")
            return result

        observation_text = f"Observation: {result}"
        print(f"{observation_text}\n" + "=" * 40)
        prompt_history.append(observation_text)

    print("已达到最大循环次数，任务未完成。")
    return None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Thought-Action-Observation 旅行智能体")
    parser.add_argument(
        "prompt",
        nargs="?",
        default="你好，请帮我查询一下今天北京的天气，然后根据天气推荐一个合适的旅游景点。",
        help="用户请求",
    )
    parser.add_argument("--max-steps", type=int, default=MAX_STEPS, help="最大循环次数")
    return parser


if __name__ == "__main__":
    args = build_parser().parse_args()
    run_agent(args.prompt, max_steps=args.max_steps)
