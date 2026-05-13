# LeonAI (Terminal Chatbot mit Ollama)

Ein terminalbasierter Chatbot mit deinem Branding **LeonAI**, der lokal über **Ollama** läuft und als **.exe** gebaut werden kann.

## Voraussetzungen

1. Python 3.10+
2. Ollama installiert: https://ollama.com
3. Modell geladen, z. B.:
   ```bash
   ollama pull llama3.1
   ```

## Installation

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
# source .venv/bin/activate

pip install -r requirements.txt
```

## Starten

1. Ollama starten:
   ```bash
   ollama serve
   ```
2. Chatbot starten:
   ```bash
   python leoniai_chatbot.py
   ```

## Befehle im Chat

- `/model <name>`: Modell wechseln (z. B. `mistral`, `llama3.1`)
- `/clear`: Gesprächskontext leeren
- `/exit`: Beenden

## Als .exe bauen (Windows)

```bash
build_exe.bat
```

Danach liegt die Datei unter:

- `dist/LeonAI.exe`

## Hinweis

Der Bot nutzt die lokale Ollama-API unter `http://127.0.0.1:11434/api/chat`.
