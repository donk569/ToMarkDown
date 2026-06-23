@echo off
chcp 65001 >nul 2>&1
title ToMarkDown - 文档转 Markdown
setlocal enabledelayedexpansion

set "SCRIPT_DIR=%~dp0"
set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

echo.
echo   ============================================
echo     ToMarkDown — 文档转 Markdown 可视化工具
echo   ============================================
echo.

:: 找有 markitdown 的 Python
set "PYTHON="
for %%p in (
    "%SCRIPT_DIR%\venv\Scripts\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "%ProgramFiles%\Python314\python.exe"
    "%ProgramFiles%\Python313\python.exe"
    "%ProgramFiles%\Python312\python.exe"
    "%ProgramFiles%\Python311\python.exe"
    "%ProgramFiles%\Python310\python.exe"
) do (
    if not defined PYTHON (
        if exist "%%~p" (
            "%%~p" -c "import markitdown" >nul 2>&1
            if not errorlevel 1 set "PYTHON=%%~p"
        )
    )
)

:: 退而求其次
if not defined PYTHON (
    for %%p in (
        "%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
        "python"
        "python3"
    ) do (
        if not defined PYTHON (
            "%%~p" --version >nul 2>&1
            if not errorlevel 1 set "PYTHON=%%~p"
        )
    )
)

if not defined PYTHON (
    echo   [错误] 未找到 Python
    echo   请安装 Python 3.10+: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo   Python: %PYTHON%

:: 杀掉占用端口的旧进程
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8765.*LISTENING" 2^>nul') do (
    echo   关闭旧服务 PID=%%a
    taskkill /PID %%a /F >nul 2>&1
)

:: 检查 markitdown
"%PYTHON%" -c "import markitdown" >nul 2>&1
if errorlevel 1 (
    echo   MarkItDown 未安装，正在安装...
    "%PYTHON%" -m pip install "markitdown[all]" -q
    if errorlevel 1 (
        echo   [错误] 安装失败
        pause
        exit /b 1
    )
)

echo   启动浏览器界面...
echo.
echo   ★ 拖文件到网页 → 点转换 → .md 自动保存到 output\
echo   ★ 转换完成后自动弹出文件!
echo   ★ 关闭此窗口即停止服务。
echo.

:: 打开 output 文件夹
explorer "%SCRIPT_DIR%\output"

set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
"%PYTHON%" "%SCRIPT_DIR%\ToMarkDown.py"

pause
