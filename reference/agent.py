"""The coordinator agent: LLM + tools discovered from the MCP servers."""
import asyncio
import sys

from langchain.agents import create_agent

from llm import get_llm
from mcp_client import load_mcp_tools

SYSTEM_PROMPT = """You are a travel planning agent.
You can search destinations, estimate budgets, check the weather,
convert currencies and do exact calculations. Use tools when needed.

Rules:
1. Always call search_destination to get real attractions.
2. Always call estimate_budget to get the cost. If the user gives a
   maximum budget, choose the style ('budget', 'mid', 'luxury') that fits.
3. Call get_weather_forecast when the plan has outdoor activities.
   Put outdoor activities on dry days and indoor activities on rainy days.
4. Call convert_currency only if the user wants a currency other than USD.
5. Call calculate whenever you add or multiply numbers. Never guess a sum.

Write the final answer in this format:
- A day-by-day itinerary (Day 1, Day 2, ...)
- The budget breakdown
- A short weather note
- The very last line, exactly: TOTAL_COST_USD: <number>
"""


def to_text(content) -> str:
    """Tool results / messages can be a string or a list of blocks."""
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content if isinstance(b, dict))


def extract_steps(messages) -> list[dict]:
    """Exercise 1: list every tool call (name, arguments, result)."""
    results = {m.tool_call_id: to_text(m.content)
               for m in messages if m.type == "tool"}
    steps = []
    for m in messages:
        if m.type == "ai":
            for call in m.tool_calls:
                steps.append({"tool": call["name"], "args": call["args"],
                              "result": results.get(call["id"], "")})
    return steps


async def build_agent():
    tools = await load_mcp_tools()  # discovered at runtime from the servers
    return create_agent(get_llm(), tools, system_prompt=SYSTEM_PROMPT)


async def run_travel_agent(user_request: str, agent=None) -> dict:
    agent = agent or await build_agent()
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": user_request}]})
    messages = result["messages"]
    return {"output": to_text(messages[-1].content),
            "steps": extract_steps(messages)}


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or \
        "Plan a 5-day trip to Barcelona with an estimated budget and suggested activities."
    answer = asyncio.run(run_travel_agent(question))
    for i, step in enumerate(answer["steps"], 1):
        print(f"[tool {i}] {step['tool']}({step['args']})")
    print("\n" + answer["output"])
