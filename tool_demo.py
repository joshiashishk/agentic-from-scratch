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

city = input("City: ")
out = ask(
    f"Should I play tennis in {city} today?",
    system='Return only JSON: {"tool": "get_weather", "city": "..."}',
    temperature=0,
    json_mode=True,
)
print(out)
call = json.loads(out)
if call["tool"] == "get_weather":
    result = get_weather(call["city"])
    print(result)
    print(ask(f"Weather is {result}. Should I play tennis? Answer in one sentence."))
else:
    print("unknown tool, blocked")