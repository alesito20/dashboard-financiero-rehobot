@echo off
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
 echo No se encontro Python. Instala Python 3.10 o superior.
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" python -m venv .venv
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
 echo Error instalando dependencias. Revisa la conexion e intenta de nuevo.
 pause
 exit /b 1
)
python -m streamlit run app.py
pause
