@echo off
setlocal

echo Building HeroClaw executable...
pyinstaller --onefile --name HeroClaw hero_claw.py

echo.
echo Done. Executable is in dist\\HeroClaw.exe
pause
