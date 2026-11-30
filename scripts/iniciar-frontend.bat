@echo off
REM ============================================================
REM  ProcessHub - Iniciar FRONTEND (las pantallas)
REM  Doble clic para abrir la interfaz en http://localhost:5173
REM  Para apagarlo: presiona Ctrl + C en esta ventana.
REM ============================================================

cd /d "C:\Users\diego\Kiro-agent-main\Kiro-agent-main\frontend"

REM Si no estan instaladas las dependencias, las instala (solo la 1a vez).
if not exist "node_modules" (
    echo [ProcessHub] Primera vez: instalando dependencias, esto puede tardar unos minutos...
    call npm install
)

echo.
echo [ProcessHub] Frontend en marcha. Abre tu navegador en:
echo              http://localhost:5173
echo [ProcessHub] Para apagarlo: presiona Ctrl + C.
echo.
call npm run dev

pause
