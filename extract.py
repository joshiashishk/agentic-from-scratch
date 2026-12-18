import json
from llm import ask

text = "Divya birthday Dec 14, Yohaan tennis, Viaan Yoyo"
out = ask(
    f"Extract people and interests from: {text}",
    system='Return only JSON: {"people": [{"name": "...", "interest": "..."}]}',
    temperature=0,
)
print(out)
data = json.loads(out)
print(data["people"][0]["name"])