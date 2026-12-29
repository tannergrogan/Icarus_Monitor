@echo off
setlocal

cd /d "%~dp0"

set "VM_URL=http://127.0.0.1:8428/health"
set "VM_READY=0"
for /L %%i in (1,1,15) do (
    curl -sf "%VM_URL%" >nul 2>&1
    if not errorlevel 1 (
        set "VM_READY=1"
        goto :run_monitor
    )
    timeout /t 1 /nobreak >nul
)

echo [launch_monitor] Warning: VictoriaMetrics did not respond at %VM_URL%; starting monitor anyway.

:run_monitor
python -m icarus_monitor.main
set "EXIT_CODE=%ERRORLEVEL%"

endlocal & exit /b %EXIT_CODE%