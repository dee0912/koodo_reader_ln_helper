#!/bin/bash
# Koodo Reader Link Tool 打包脚本

echo "🚀 正在打包 Koodo Reader Link Tool..."

# 激活虚拟环境
if [ -d ".venv" ]; then
    source .venv/bin/activate
    echo "✅ 虚拟环境已激活"
else
    echo "❌ 未找到虚拟环境，请先运行："
    echo "   python -m venv .venv"
    echo "   source .venv/bin/activate"
    echo "   pip install -r requirements.txt"
    exit 1
fi

# 检查依赖
if ! pip show pyinstaller > /dev/null 2>&1; then
    echo "📦 安装 PyInstaller..."
    pip install -r requirements-dev.txt
fi

# 运行打包脚本
python build.py

echo "🎉 打包完成！"
