#!/bin/bash

# 卸载LaunchAgent服务

# 检查服务文件是否存在
SERVICE_FILE=~/Library/LaunchAgents/com.user.screenshot.plist
if [ -f "$SERVICE_FILE" ]; then
    echo "正在停止截图服务..."
    launchctl unload $SERVICE_FILE
    
    echo "正在删除服务文件..."
    rm $SERVICE_FILE
    
    echo "截图后台服务已成功移除"
else
    echo "截图服务文件不存在，无需移除"
fi

# 检查是否还有运行中的进程
PID=$(ps aux | grep "screenshot_share.screenshot_sender" | grep -v grep | awk '{print $2}')
if [ ! -z "$PID" ]; then
    echo "发现正在运行的截图程序进程 (PID: $PID)"
    read -p "是否要结束该进程？(y/n): " answer
    if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
        echo "正在结束进程..."
        kill $PID
        echo "进程已结束"
    else
        echo "进程未结束，您可以稍后手动结束它"
    fi
else
    echo "未发现正在运行的截图程序进程"
fi

echo "如需再次使用后台启动，请运行 ./install_service.sh" 
