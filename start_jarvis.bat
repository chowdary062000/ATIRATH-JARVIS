@echo off
title ATIRATH JARVIS
cd /d "%~dp0"
if not exist .venv (
  echo Creating Python 3.11 virtual environment...
  py -3.11 -m venv .venv
  if errorlevel 1 (
    echo Python 3.11 was not found. Install Python 3.11 64-bit and enable the Python Launcher.
    pause
    exit /b 1
  )
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Check Python version and microphone/PyAudio compatibility.
  pause
  exit /b 1
)
if not exist .env (
  copy .env.example .env >nul
  echo A new .env file was created. Add your OpenAI API key and a unique access token.
  notepad .env
  echo Save and close Notepad to continue.
  pause
)
echo Starting ATIRATH JARVIS...
echo Open http://127.0.0.1:8000 in your browser.
python main.py
pause
