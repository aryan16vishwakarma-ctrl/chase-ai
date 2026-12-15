@echo off
title CHASE Desktop Pet
echo ================================================
echo   CHASE Desktop Pet Launcher
echo ================================================
echo.

set PYTHON=
for %%p in (
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "C:\Users\lenovo\AppData\Local\Programs\Python\Python313\python.exe"
    "C:\Python313\python.exe"
) do (
    if exist %%p (
        set PYTHON=%%p
        goto :found_python
    )
)

where python >nul 2>&1
if %ERRORLEVEL% == 0 (
    set PYTHON=python
    goto :found_python
)

echo [ERROR] Python not found!
pause
exit /b 1

:found_python
echo Using Python: %PYTHON%
echo.
echo Starting CHASE Desktop Pet...
echo - Double-click character to chat
echo - Right-click for context menu
echo - Drag to reposition
echo.

cd /d "%~dp0.."
%PYTHON% desktop_pet\main.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] CHASE exited unexpectedly (code %ERRORLEVEL%)
    pause
)

