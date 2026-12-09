@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Installation de l'environnement Python...
  py -3.11 -m venv .venv
  if errorlevel 1 (
    echo ERREUR : Python 3.11 est introuvable. Installe Python 3.11 64 bits puis relance.
    pause
    exit /b 1
  )
  ".venv\Scripts\python.exe" -m pip install --upgrade pip
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 (
    echo ERREUR pendant l'installation des dependances.
    pause
    exit /b 1
  )
)
".venv\Scripts\python.exe" -m d2r_agent.app
if errorlevel 1 pause
