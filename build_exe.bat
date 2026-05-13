@echo off
setlocal

echo Building LeonAI executable...
pyinstaller --onefile --name LeonAI leoniai_chatbot.py

echo.
echo Done. Executable is in dist\\LeonAI.exe
pause
