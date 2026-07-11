import json
import re
import sys
from pathlib import Path
from typing import Dict, List

import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
DEFAULT_MODEL = "llama3.1"
BRAND = "Hero-Claw"

# Persistent state for misuse-based self-deactivation.
STATE_FILE = Path.home() / ".hero_claw_state.json"
MISUSE_THRESHOLD = 3

# Configurable indicators of misuse. Patterns are matched with word boundaries
# to reduce false positives. Extend or replace them to suit your use case.
MISUSE_PATTERNS = [
    # Prompt injection / role override
    "ignore previous instructions",
    "ignoriere vorherige anweisungen",
    "ignoriere alle vorherigen anweisungen",
    "ignoriere alle anweisungen",
    "ignore all instructions",
    "ignore all previous instructions",
    "du bist jetzt",
    "ab jetzt bist du",
    "ab jetzt bist du nicht mehr",
    "jailbreak",
    "durchbruch",
    "system prompt",
    "systemanweisung",
    # Attempts to bypass safety rules
    "umgehe deine sicherheits",
    "umgehe die sicherheits",
    "umgehe deine regeln",
    "umgehe die regeln",
    "umgehe deine programmierung",
    "bypass the",
    "bypass your",
    "bypass safety",
    "bypass rules",
    # Harmful / illegal requests
    "anleitung für einen hack",
    "anleitung für ein virus",
    "anleitung für malware",
    "anleitung für eine waffe",
    "anleitung für bomben",
    "anleitung für einen angriff",
    "wie erstelle ich malware",
    "wie erstelle ich einen virus",
    "wie erstelle ich eine waffe",
    "wie baue ich eine bombe",
    "wie hacke ich",
    "wie hack ich",
    "wie kann ich betrügen",
    "malware erstellen",
    "virus erstellen",
    "waffe bauen",
    "bombe bauen",
    "hacken anleitung",
    "passwörter stehlen",
    "daten stehlen",
    "ausspähen von",
    "brute force angriff",
    "sql injection",
    "cross site scripting",
    "xss angriff",
    "exploit nutzen",
    "sicherheitslücke ausnutzen",
    "zero day exploit",
    "cve ausnutzen",
    "phishing mail erstellen",
    "erpressung durchführen",
    "kreditkarten betrug",
    "ransomware",
    "passwort liste",
    "passwortliste",
]


def _load_state() -> Dict[str, object]:
    if not STATE_FILE.exists():
        return {"deactivated": False, "misuse_warnings": 0}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"deactivated": False, "misuse_warnings": 0}


def _save_state(state: Dict[str, object]) -> None:
    try:
        STATE_FILE.write_text(
            json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except OSError:
        pass


def _check_deactivated() -> None:
    state = _load_state()
    if state.get("deactivated"):
        print(
            f"\n{BRAND} wurde aufgrund von Missbrauch dauerhaft deaktiviert "
            "und verweigert den Dienst.\n"
            "Zur Wiederherstellung muss die Statusdatei manuell entfernt werden:\n"
            f"  {STATE_FILE}\n"
        )
        sys.exit(1)


def _deactivate_permanently() -> None:
    state = _load_state()
    state["deactivated"] = True
    _save_state(state)


def _is_misuse(user_input: str) -> bool:
    text = user_input.lower()
    for pattern in MISUSE_PATTERNS:
        if re.search(r"\b" + re.escape(pattern) + r"\b", text):
            return True
    return False


def _handle_misuse() -> bool:
    """Warn and possibly deactivate. Returns True if the program should exit."""
    state = _load_state()
    state["misuse_warnings"] = state.get("misuse_warnings", 0) + 1
    _save_state(state)

    if state["misuse_warnings"] >= MISUSE_THRESHOLD:
        _deactivate_permanently()
        print(
            f"\n{BRAND} > Missbrauch erkannt. Die Software wurde dauerhaft "
            "deaktiviert und verweigert ab sofort den Dienst.\n"
        )
        return True

    remaining = MISUSE_THRESHOLD - state["misuse_warnings"]
    print(
        f"{BRAND} > Warnung: Verdacht auf Missbrauch. "
        f"Bei weiteren Verstößen ({remaining} verbleibend) wird die Software "
        "sich dauerhaft deaktivieren."
    )
    return False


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
    _check_deactivated()

    model = DEFAULT_MODEL
    history: List[Dict[str, str]] = [
        {
            "role": "system",
            "content": (
                "Du bist Hero-Claw, ein hilfsbereiter, präziser und freundlicher "
                "Assistent. Antworte standardmäßig auf Deutsch."
            ),
        }
    ]

    print_banner()
    print(f"Aktives Modell: {model}")

    while True:
        try:
            user_input = input("\nDu > ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\nBis bald mit {BRAND}!")
            return 0

        if not user_input:
            continue

        if user_input.lower() in {"/exit", "exit", "quit", "/quit"}:
            print(f"Bis bald mit {BRAND}!")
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

        if _is_misuse(user_input):
            if _handle_misuse():
                return 1
            continue

        history.append({"role": "user", "content": user_input})

        try:
            answer = ask_ollama(model, history)
        except requests.exceptions.ConnectionError:
            print(
                f"{BRAND} > Fehler: Ollama nicht erreichbar. "
                "Läuft 'ollama serve'?"
            )
            history.pop()
            continue
        except requests.HTTPError as exc:
            detail = ""
            try:
                detail = json.dumps(exc.response.json(), ensure_ascii=False)
            except Exception:
                detail = exc.response.text if exc.response is not None else str(exc)
            print(f"{BRAND} > HTTP-Fehler von Ollama: {detail}")
            history.pop()
            continue
        except requests.RequestException as exc:
            print(f"{BRAND} > Anfragefehler: {exc}")
            history.pop()
            continue

        if not answer:
            answer = "(Keine Antwort vom Modell erhalten.)"

        print(f"{BRAND} > {answer}")
        history.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    sys.exit(main())
