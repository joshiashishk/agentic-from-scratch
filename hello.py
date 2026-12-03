def greet(name: str) -> str:
    return f"Hello, {name}!"

def main() -> None:
    names = ["Ashish", "Divya"]
    greetings = [greet(n) for n in names]
    for g in greetings:
        print(g)


if __name__ == "__main__":
    main()