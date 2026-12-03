@echo off
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
 set "PY=py -3"
) else (
 where python >nul 2>&1
 if errorlevel 1 (
  start "" "%~dp0index.html"
  exit /b
 )
 set "PY=python"
)
start "" /b cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:8000/"
%PY% -m http.server 8000 --bind 127.0.0.1
pause
