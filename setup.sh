#!/bin/bash

# 检测是否安装了uv
if ! command -v uv &> /dev/null; then
    echo "正在安装uv..."
    pip install uv
fi

# 设置虚拟环境路径
VENV_DIR=".venv"
VENV_PATH="$(pwd)/${VENV_DIR}"
PYTHON_PATH="${VENV_PATH}/bin/python"

# 创建虚拟环境
echo "正在设置虚拟环境..."
uv venv ${VENV_DIR}

# 使用uv安装依赖
echo "正在安装依赖..."
uv pip install -r requirements.txt

echo "虚拟环境路径: $VENV_PATH"
echo "Python路径: $PYTHON_PATH"

# 提示配置
echo "请确保在运行程序前已经在config.py中配置了Telegram Bot Token和Chat ID"
echo "可以使用以下命令运行程序："
echo "${PYTHON_PATH} screenshot_sender.py"

# 询问是否立即启动
read -p "是否立即启动程序？(y/n): " answer
if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
    echo "启动程序..."
    ${PYTHON_PATH} screenshot_sender.py
else
    echo "您可以稍后通过运行 '${PYTHON_PATH} screenshot_sender.py' 启动程序"
fi 