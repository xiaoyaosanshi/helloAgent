# Thought-Action-Observation 旅行智能体

这是按照教程整理出的完整 Python 项目。它会让大语言模型先思考，再选择工具行动，最后根据观察结果继续下一轮循环，直到输出最终答案。

## 项目结构

```text
py/
├── main.py              # 智能体主循环
├── config.py            # API_KEY、BASE_URL、MODEL_ID、TAVILY_API_KEY 配置
├── prompts.py           # 系统提示词
├── llm_client.py        # 兼容 OpenAI 接口的 LLM 客户端
├── getweather.py        # 天气查询工具
├── get_attraction.py    # 景点推荐搜索工具
├── tools.py             # 工具注册表
├── requirements.txt     # 依赖列表
└── README.md            # 使用说明
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置

打开 `config.py`，把下面四个占位值替换成你的真实配置：

```python
API_KEY = "YOUR_API_KEY"
BASE_URL = "YOUR_BASE_URL"
MODEL_ID = "YOUR_MODEL_ID"
TAVILY_API_KEY = "YOUR_TAVILY_API_KEY"
```

## 运行

```bash
python main.py
```

也可以传入自己的任务：

```bash
python main.py "请查询今天上海的天气，并推荐一个适合游玩的景点。"
```
