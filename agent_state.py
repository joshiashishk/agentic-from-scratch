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
state = {"goal": question, "step": 0, "tool_results": []}

for step in range(5):
    state["step"] = step
    print("STATE:", json.dumps(state, indent=2))
    prompt = f"""You are an agent. Use tools when needed.
        Tools: get_weather(city), calculate(expression)
        Reply ONLY tool JSON like {{"tool":"get_weather","args":{{"city":"McKinney"}}}}
        or plain text final answer.
        State: {json.dumps(state)}"""
    out = ask(prompt, temperature=0)

    print(f"Step {step + 1}: {out}")

    clean = out.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    if not clean.startswith("{"):
        break

    call = json.loads(clean)
    tool = call.get("tool")
    args = call.get("args", {})

    if tool == "get_weather":
        result = get_weather(args["city"])
    elif tool == "calculate":
        result = calculate(args["expression"])
    else:
        result = "unknown tool, blocked"

    print(f"Result: {result}")
    state["tool_results"].append({"tool": tool, "args": args, "result": result})
else:
    print("Stopped: max steps reached.")