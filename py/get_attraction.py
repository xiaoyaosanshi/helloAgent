from __future__ import annotations

from tavily import TavilyClient

from config import validate_tavily_config


def get_attraction(city: str, weather: str) -> str:
    """
    根据城市和天气，使用 Tavily Search API 搜索并返回景点推荐。
    """
    try:
        tavily = TavilyClient(api_key=validate_tavily_config())
    except ValueError as exc:
        return f"错误: {exc}"

    query = f"'{city}' 在'{weather}'天气下最值得去的旅游景点推荐及理由"

    try:
        response = tavily.search(query=query, search_depth="basic", include_answer=True)

        if response.get("answer"):
            return response["answer"]

        formatted_results = []
        for result in response.get("results", []):
            title = result.get("title", "无标题")
            content = result.get("content", "")
            formatted_results.append(f"- {title}: {content}")

        if not formatted_results:
            return "抱歉，没有找到相关的旅游景点推荐。"

        return "根据搜索，为您找到以下信息:\n" + "\n".join(formatted_results)
    except Exception as exc:
        return f"错误: 执行 Tavily 搜索时出现问题 - {exc}"
