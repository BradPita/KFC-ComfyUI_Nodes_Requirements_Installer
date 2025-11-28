@echo off
chcp 65001 >nul
cd /d %~dp0

echo ╦╔═╔═╗╔═╗  ComfyUI Nodes Requirements Installer
echo ╠╩╗╠╣ ║    Kentucky Fried ComfyUI
echo ╩ ╩╚  ╚═╝  The Colonel's Secret Recipe
echo Author: BradPita ^| Version: 1.1.1
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 系统中未找到 Python
    echo.
    echo 请确保 Python 已安装并添加到 PATH，或者在程序中手动选择 python.exe
    echo.
    pause
    exit /b 1
)

echo ✅ 检测到系统 Python
python --version
echo.

REM 运行安装器
python KFC_ComfyUI_Nodes_Requirements_Installer.py

echo.
echo ================================================================================
pause
