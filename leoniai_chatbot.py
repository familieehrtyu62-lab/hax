import json
import sys
from typing import List, Dict

import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
DEFAULT_MODEL = "llama3.1"
BRAND = "LeonAI"


def print_banner() -> None:
    print("=" * 60)
    print(f" {BRAND} Terminal Chatbot ")
    print(" Lokal via Ollama | Befehle: /exit, /model <name>, /clear")
    print("=" * 60)


def ask_ollama(model: str, messages: List[Dict[str, str]]) -> str:
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
    }

    response = requests.post(OLLAMA_URL, json=payload, timeout=120)
    response.raise_for_status()

    data = response.json()
    return data.get("message", {}).get("content", "")


def main() -> int:
    model = DEFAULT_MODEL
    history: List[Dict[str, str]] = [
        {
            "role": "system",
            "content": (
                "Du bist LeonAI, ein hilfsbereiter, präziser und freundlicher Assistent. "
                "Antworte standardmäßig auf Deutsch."
            ),
        }
    ]

    print_banner()
    print(f"Aktives Modell: {model}")

    while True:
        try:
            user_input = input("\nDu > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBis bald mit LeonAI!")
            return 0

        if not user_input:
            continue

        if user_input.lower() in {"/exit", "exit", "quit", "/quit"}:
            print("Bis bald mit LeonAI!")
            return 0

        if user_input.startswith("/model "):
            new_model = user_input.split(maxsplit=1)[1].strip()
            if new_model:
                model = new_model
                print(f"Modell gewechselt zu: {model}")
            continue

        if user_input == "/clear":
            history = history[:1]
            print("Kontext geleert.")
            continue

        history.append({"role": "user", "content": user_input})

        try:
            answer = ask_ollama(model, history)
        except requests.exceptions.ConnectionError:
            print("LeonAI > Fehler: Ollama nicht erreichbar. Läuft 'ollama serve'?")
            history.pop()
            continue
        except requests.HTTPError as exc:
            detail = ""
            try:
                detail = json.dumps(exc.response.json(), ensure_ascii=False)
            except Exception:
                detail = exc.response.text if exc.response is not None else str(exc)
            print(f"LeonAI > HTTP-Fehler von Ollama: {detail}")
            history.pop()
            continue
        except requests.RequestException as exc:
            print(f"LeonAI > Anfragefehler: {exc}")
            history.pop()
            continue

        if not answer:
            answer = "(Keine Antwort vom Modell erhalten.)"

        print(f"LeonAI > {answer}")
        history.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    sys.exit(main())
