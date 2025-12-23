#!/bin/bash
set -euo pipefail

VENV_DIR=".venv"
PYTHON_BIN="${VENV_DIR}/bin/python"

echo "正在创建虚拟环境: ${VENV_DIR}"
python3 -m venv "${VENV_DIR}"

echo "升级 pip"
"${PYTHON_BIN}" -m pip install --upgrade pip

if [ -s requirements.txt ]; then
  echo "安装依赖"
  "${PYTHON_BIN}" -m pip install -r requirements.txt
fi

echo "运行示例："
echo "  cd .. && screenshot_share/.venv/bin/python -m screenshot_share.screenshot_sender --host 127.0.0.1 --port 8765 --token \"\\$TOKEN\" --interval 2"
