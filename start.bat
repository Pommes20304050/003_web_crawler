@echo off
cd /d "%~dp0"
pip install -r requirements.txt -q
echo.
python -m src.main --help
echo.
echo Tippe Befehle direkt ein (Beispiel: python -m src.main ^<command^> [args])
echo Druecke STRG+C zum Beenden.
echo.
cmd /k "cd /d %~dp0"
