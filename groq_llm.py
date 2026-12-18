import os
import httpx
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GROQ_API_KEY")
if not key:
    raise SystemExit("GROQ_API_KEY missing in .env")

URL = "https://api.groq.com/openai/v1/chat/completions"

def ask_groq(prompt: str) -> str:
    body = {
        "model": "openai/gpt-oss-120b",
        "messages": [{"role": "user", "content": prompt}],
    }
    r = httpx.post(URL, headers={"Authorization": f"Bearer {key}"}, json=body, timeout=30)
    print("status", r.status_code)
    if r.status_code != 200:
        raise SystemExit(r.text[:1000])
    data = r.json()
    return data["choices"][0]["message"]["content"]

if __name__ == "__main__":
    print(ask_groq("In one sentence, what is an AI agent?"))