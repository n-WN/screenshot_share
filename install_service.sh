#!/bin/bash

# 获取当前目录的绝对路径
CURRENT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "${CURRENT_DIR}/.." && pwd)

# 设置虚拟环境路径
VENV_DIR="${CURRENT_DIR}/.venv"
PYTHON_PATH="${VENV_DIR}/bin/python"

# 检查虚拟环境是否存在
if [ -f "${PYTHON_PATH}" ]; then
    echo "使用虚拟环境中的Python: ${PYTHON_PATH}"
else
    # 如果虚拟环境不存在，使用系统Python
    PYTHON_PATH="/usr/bin/python3"
    echo "虚拟环境不存在，使用系统Python: ${PYTHON_PATH}"
    echo "建议先运行 ./setup.sh 创建虚拟环境"
fi

# 创建LaunchAgent文件
echo "正在创建LaunchAgent服务..."
cat > ~/Library/LaunchAgents/com.user.screenshot.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.user.screenshot</string>
    <key>ProgramArguments</key>
    <array>
        <string>${PYTHON_PATH}</string>
        <string>-m</string>
        <string>screenshot_share.screenshot_sender</string>
    </array>
    <key>WorkingDirectory</key>
    <string>${REPO_ROOT}</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardErrorPath</key>
    <string>/tmp/screenshot.err</string>
    <key>StandardOutPath</key>
    <string>/tmp/screenshot.out</string>
</dict>
</plist>
EOF

# 设置权限
chmod 644 ~/Library/LaunchAgents/com.user.screenshot.plist

# 加载服务
echo "正在加载服务..."
launchctl load ~/Library/LaunchAgents/com.user.screenshot.plist

echo "服务安装完成！程序将在系统启动时自动运行"
echo "你可以使用以下命令来管理服务："
echo "  停止服务: launchctl unload ~/Library/LaunchAgents/com.user.screenshot.plist"
echo "  启动服务: launchctl load ~/Library/LaunchAgents/com.user.screenshot.plist"
echo "  查看日志: cat /tmp/screenshot.out 或 cat /tmp/screenshot.err" 
