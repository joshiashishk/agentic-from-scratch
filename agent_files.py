import json
from llm import ask
from llm import ask_with_usage

import httpx
from pathlib import Path
BASE = (Path.cwd() / "sample_notes").resolve()

def safe_path(name):
    p = (BASE / name).resolve()
    if BASE not in p.parents and p != BASE:
        return None
    return p

def list_files():
    return "\n".join(sorted(x.name for x in BASE.iterdir()))

def read_file(name):
    p = safe_path(name)
    if p is None:
        return "blocked: outside playground"
    return p.read_text(encoding="utf-8")[:4000]

COST_PER_1M_INPUT = 0.10   # placeholder $/1M tokens, check real price later
COST_PER_1M_OUTPUT = 0.40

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

total_prompt = 0
total_completion = 0

for step in range(5):
    state["step"] = step
    print("STATE:", json.dumps(state, indent=2))
    prompt = f"""You are an agent. Use tools when needed.
        Tools: get_weather(city), calculate(expression), list_files(), read_file(name)
        Reply ONLY tool JSON like {{"tool":"get_weather","args":{{"city":"McKinney"}}}}
        or plain text final answer.
        State: {json.dumps(state)}"""
    out, usage = ask_with_usage(prompt, temperature=0)
    print("USAGE:", usage)

    total_prompt += usage.get("promptTokenCount", 0)
    total_completion += usage.get("candidatesTokenCount", 0)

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
    elif tool == "list_files":
        result = list_files()
    elif tool == "read_file":
        result = read_file(args["name"])
    else:
        result = "unknown tool, blocked"

    print(f"Result: {result}")
    state["tool_results"].append({"tool": tool, "args": args, "result": result})
else:
    print("Stopped: max steps reached.")

print(f"TOTALS: prompt={total_prompt} completion={total_completion} total={total_prompt + total_completion}")

cost = total_prompt / 1_000_000 * COST_PER_1M_INPUT + total_completion / 1_000_000 * COST_PER_1M_OUTPUT
print(f"COST: ${cost:.6f}")