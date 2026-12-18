import os
import httpx
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GEMINI_API_KEY")
if not key:
    raise SystemExit("GEMINI_API_KEY missing in .env")

url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
body = {"contents": [{"parts": [{"text": "In one sentence, what is an AI agent?"}]}]}

r = httpx.post(url, headers={"x-goog-api-key": key}, json=body, timeout=30)
print("status", r.status_code)
data = r.json()
print(data["candidates"][0]["content"]["parts"][0]["text"])