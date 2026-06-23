@echo off
chcp 65001 >nul 2>&1
title ToMarkDown
setlocal enabledelayedexpansion

set "SCRIPT_DIR=%~dp0"
set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

set "PYTHON="
for %%p in (
    "%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%ProgramFiles%\Python314\python.exe"
    "%ProgramFiles%\Python313\python.exe"
    python
) do (
    if not defined PYTHON (
        "%%~p" --version >nul 2>&1
        if not errorlevel 1 set "PYTHON=%%~p"
    )
)

if not defined PYTHON (
    echo [错误] 未找到 Python
    pause
    exit /b 1
)

set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
"%PYTHON%" "%SCRIPT_DIR%\ToMarkDown.py"
pause
