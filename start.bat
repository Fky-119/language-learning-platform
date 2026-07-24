@echo off
chcp 65001 >nul
echo ============================================
echo   多语种在线教育平台 - Windows 启动脚本
echo ============================================
echo.

if not exist "venv" (
    echo [1/3] 正在创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo 创建虚拟环境失败，请检查 Python 是否已安装。
        pause
        exit /b 1
    )
)

echo [2/3] 正在安装依赖...
call venv\Scripts\pip install -r requirements.txt
if errorlevel 1 (
    echo 依赖安装失败，请检查网络连接。
    pause
    exit /b 1
)

if not exist "language_platform.db" (
    echo [3/3] 正在初始化数据库...
    call venv\Scripts\python init_db.py
    if errorlevel 1 (
        echo 数据库初始化失败。
        pause
        exit /b 1
    )
) else (
    echo [3/3] 数据库已存在，跳过初始化。
)

echo.
echo ============================================
echo   启动成功！请在浏览器中访问：
echo   http://127.0.0.1:5000
echo   演示账号: demo_user / password
echo   按 Ctrl+C 可停止服务
echo ============================================
echo.

call venv\Scripts\python app.py
pause
