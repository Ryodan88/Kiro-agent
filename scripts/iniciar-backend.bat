@echo off
REM ============================================================
REM  ProcessHub - Iniciar BACKEND (el motor)
REM  Doble clic para arrancar la API en http://localhost:8000
REM  Para apagarlo: presiona Ctrl + C en esta ventana.
REM ============================================================

cd /d "C:\Users\diego\Kiro-agent-main\Kiro-agent-main\backend"

REM Si no existe el entorno virtual, lo crea e instala todo (solo la 1a vez).
if not exist ".venv\Scripts\activate.bat" (
    echo [ProcessHub] Primera vez: preparando el entorno, esto puede tardar unos minutos...
    python -m venv .venv
    call ".venv\Scripts\activate.bat"
    python -m pip install --upgrade pip
    pip install -e ".[dev]"
    if not exist ".env" copy ".env.example" ".env"
    echo [ProcessHub] Creando la base de datos...
    alembic upgrade head
    echo [ProcessHub] Cargando datos de demostracion...
    python -m app.seed
) else (
    call ".venv\Scripts\activate.bat"
    REM Aplica migraciones pendientes por si hubo cambios.
    alembic upgrade head
)

echo.
echo [ProcessHub] Backend en marcha. Deja esta ventana abierta.
echo [ProcessHub] Para apagarlo: presiona Ctrl + C.
echo.
uvicorn app.main:app --reload

pause
