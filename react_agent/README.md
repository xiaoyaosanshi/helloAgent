# ReAct 智能体

这是“思考 -> 行动 -> 观察”循环的最小实现。模型以 JSON 选择工具，程序执行工具后把结果反馈给模型。

## 运行

1. 在本目录执行 `python -m venv .venv`。
2. 激活虚拟环境后执行 `pip install -r requirements.txt`。
3. 将 `.env.example` 复制为 `.env`，填写模型配置。
4. 执行 `python main.py`。

可尝试：`计算 (123+456)*789/12`，或 `查询 ReAct 是什么`。

重点阅读 `main.py` 中的 `ToolBox.run`、`parse_json` 与 `run_agent`。最大轮数和工具错误反馈避免了无限循环。
