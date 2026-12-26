@echo off
cd /d "%~dp0"
python -m venv .venv || goto :fail
call .venv\Scripts\activate
pip install -r requirements.txt || goto :fail
ollama pull qwen2.5:3b || goto :fail
python -m piper.download_voices en_US-lessac-medium hi_IN-pratham-medium --data-dir voices || goto :fail
echo Setup finished. Now double-click run.bat
pause
exit /b 0
:fail
echo Setup failed. Copy the error above.
pause
exit /b 1
