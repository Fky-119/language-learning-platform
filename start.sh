#!/bin/bash
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
cd "$SCRIPT_DIR"

echo "============================================"
echo "  多语种在线教育平台 - Linux/Mac 启动脚本"
echo "============================================"
echo ""

if [ ! -f "requirements.txt" ]; then
    echo "错误：未找到 requirements.txt 文件"
    echo "请确保在项目根目录运行此脚本"
    exit 1
fi

if [ ! -d "venv" ]; then
    echo "[1/3] 正在创建虚拟环境..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "创建虚拟环境失败，请检查 Python3 是否已安装。"
        exit 1
    fi
fi

echo "[2/3] 正在安装依赖..."
./venv/bin/pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "依赖安装失败，请检查网络连接。"
    exit 1
fi

if [ ! -f "language_platform.db" ]; then
    echo "[3/3] 正在初始化数据库..."
    ./venv/bin/python init_db.py
    if [ $? -ne 0 ]; then
        echo "数据库初始化失败。"
        exit 1
    fi
else
    echo "[3/3] 数据库已存在，跳过初始化。"
fi

echo ""
echo "============================================"
echo "  启动成功！请在浏览器中访问："
echo "  http://127.0.0.1:5000"
echo "  演示账号: demo_user / password"
echo "  按 Ctrl+C 可停止服务"
echo "============================================"
echo ""

./venv/bin/python app.py
