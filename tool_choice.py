import json
from llm import ask

import httpx

def get_weather(city: str) -> str:
    geo = httpx.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=30,
    ).json()
    place = geo["results"][0]
    wx = httpx.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,wind_speed_10m",
            "temperature_unit": "fahrenheit",
            "wind_speed_unit": "mph",
        },
        timeout=30,
    ).json()
    cur = wx["current"]
    return f"{city}: {cur['temperature_2m']}F, wind {cur['wind_speed_10m']} mph"

def calculate(expression: str) -> str:
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "blocked: invalid characters"
    return str(eval(expression))

question = input("Ask: ")
out = ask(
    question,
    system=(
        'You have two tools: get_weather with {"city": "..."} '
        'and calculate with {"expression": "..."}. '
        'If a tool is needed, return only JSON: '
        '{"tool": "tool_name", "args": {...}}. '
        'If no tool is needed, answer normally in plain text.'
    ),
    temperature=0,
)
print(out)

clean = out.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
if clean.startswith("{"):
    call = json.loads(clean)
    tool = call.get("tool")
    args = call.get("args", {})

    if tool == "get_weather":
        result = get_weather(args["city"])
    elif tool == "calculate":
        result = calculate(args["expression"])
    else:
        result = "unknown tool, blocked"

    print(result)
    print(ask(f"Question: {question}. Tool result: {result}. Answer in one sentence."))
else:
    print("No tool needed.")