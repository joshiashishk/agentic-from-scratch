import os
import httpx
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GEMINI_API_KEY")
if not key:
    raise SystemExit("GEMINI_API_KEY missing in .env")

URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"

def ask(prompt: str, system: str = "Answer clearly.", temperature: float = 0, json_mode: bool = False) -> str:   
    config = {"temperature": temperature}
    if json_mode:
        config["responseMimeType"] = "application/json"
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": config,
    }   
    for attempt in range(3):
        try:
            r = httpx.post(URL, headers={"x-goog-api-key": key}, json=body, timeout=30)
            break
        except httpx.ConnectError:
            print(f"connect failed, retry {attempt + 1}/3")
            time.sleep(2)
    else:
        raise SystemExit("network failed after 3 tries")
    print("status", r.status_code)
    if r.status_code != 200:
        raise SystemExit(r.text[:1000])
    data = r.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


def ask_with_usage(prompt, system="Answer clearly.", temperature=0):
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature},
    }
    r = httpx.post(URL, headers={"x-goog-api-key": key}, json=body, timeout=30)
    print("status", r.status_code)
    if r.status_code != 200:
        raise SystemExit(r.text[:1000])     
    data = r.json()
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    usage = data.get("usageMetadata", {})
    return text, usage

if __name__ == "__main__":
    print(ask("In one sentence, what is an AI agent?"))
    print(ask("In one sentence, what is a tool call?"))