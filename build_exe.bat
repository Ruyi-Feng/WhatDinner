@echo off
chcp 65001 >nul
echo ========================================
echo   打包「美食决策助手」为 Windows 单文件 exe
echo ========================================
echo.

cd /d "%~dp0"

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 并加入 PATH。
    pause
    exit /b 1
)

REM 安装 PyInstaller（若未安装）
echo [1/2] 检查 PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo 正在安装 pyinstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo [错误] 安装 PyInstaller 失败。
        pause
        exit /b 1
    )
) else (
    echo PyInstaller 已安装。
)

REM 打包：单文件、无黑框窗口、exe 名称
echo.
echo [2/2] 正在打包（约 1～2 分钟）...
pyinstaller --onefile --noconsole --name "WhatDinner" --clean main.py

if errorlevel 1 (
    echo [错误] 打包失败。
    pause
    exit /b 1
)

echo.
echo ========================================
echo   完成！
echo   生成的 exe 位置: dist\WhatDinner.exe
echo   可把 WhatDinner.exe 复制到任意位置，双击运行。
echo   数据文件 cache.json 会保存在 exe 所在目录。
echo ========================================
explorer dist
pause
