from pathlib import Path
import httpx

def greet(name: str) -> str:
    return f"Hello, {name}!"

def fetch_page(url: str) -> str:
    response = httpx.get(url, timeout=10)
    print(f"Status: {response.status_code}")
    return response.text[:200]

def main() -> None:
    names = ["Ashish","Divya"]
    for name in names:
        print(greet(name))
    text = Path("README.md").read_text()
    print(text.splitlines()[0])
    print(fetch_page("https://example.com"))


if __name__ == "__main__":
    main()