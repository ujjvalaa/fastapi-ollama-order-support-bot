import httpx

print("Type your message (or 'quit' to stop)")

while True:
    message = input("\nYou: ").strip()
    if message.lower() == "quit":
        break
    if not message:
        continue

    print("Bot: ", end="", flush=True)
    with httpx.stream("POST", "http://localhost:8000/chat",
                      json={"message": message}, timeout=120) as r:
        r.raise_for_status()
        for piece in r.iter_text():
            print(piece, end="", flush=True)
    print()