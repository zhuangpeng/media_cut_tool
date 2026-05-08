@echo off
REM ========================================
REM 音视频截取工具 - Windows 打包脚本
REM 要求: Python 3.10+ 已安装
REM ========================================

set PROJECT_ROOT=%~dp0..
cd /d %PROJECT_ROOT%

echo ========================================
echo Step 1: 创建虚拟环境
echo ========================================
python -m venv .venv --clear
call .venv\Scripts\activate.bat

echo ========================================
echo Step 2: 安装依赖
echo ========================================
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

echo ========================================
echo Step 3: 清理旧构建
echo ========================================
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

echo ========================================
echo Step 4: PyInstaller 打包
echo ========================================
pyinstaller ^
    --name "音视频截取工具" ^
    --onedir ^
    --windowed ^
    --noconfirm ^
    --clean ^
    --add-data "services;services" ^
    --add-data "ui;ui" ^
    --add-data "utils;utils" ^
    --hidden-import PySide6.QtMultimedia ^
    --hidden-import PySide6.QtMultimediaWidgets ^
    --collect-all PySide6.QtMultimedia ^
    --collect-all PySide6.QtMultimediaWidgets ^
    main.py

if errorlevel 1 (
    echo [ERROR] PyInstaller 打包失败!
    pause
    exit /b 1
)

echo ========================================
echo Step 5: 复制 Qt 插件
echo ========================================
python copy_qt_plugins.py "dist\音视频截取工具"

if errorlevel 1 (
    echo [ERROR] 复制 Qt 插件失败!
    pause
    exit /b 1
)

echo ========================================
echo Step 6: 创建安装包 (需要 Inno Setup)
echo ========================================
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" build_scripts\installer.iss
    if errorlevel 1 (
        echo [WARN] Inno Setup 打包失败，请检查 installer.iss
    ) else (
        echo [SUCCESS] 安装包已生成: output\音视频截取工具_Setup.exe
    )
) else (
    echo [INFO] 未找到 Inno Setup，跳过安装包生成。
    echo [INFO] 便携版在: dist\音视频截取工具\
    echo [INFO] 安装 Inno Setup 6 后可自动生成安装包:
    echo [INFO] https://jrsoftware.org/isdl.php
)

echo ========================================
echo 打包完成!
echo ========================================
pause
