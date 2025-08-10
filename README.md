# 定时截图发送程序

这是一个在macOS上定时截图并将截图通过Telegram发送给指定用户的Python程序。

## 功能

- 按设定的时间间隔自动截取全屏截图
- 将截图通过Telegram机器人API发送给指定用户或群组
- 可选择发送后自动删除本地截图文件
- 程序启动时可选择立即执行一次截图

## 安装步骤

### 1. 克隆或下载此仓库

```bash
git clone <仓库URL>
cd <仓库目录>
```

### 2. 使用uv安装依赖

首先安装uv（如果尚未安装）:

```bash
pip install uv
```

然后使用uv安装项目依赖:

```bash
uv pip install -r requirements.txt
```

### 3. 创建Telegram机器人

1. 在Telegram中搜索 `@BotFather` 并开始对话
2. 发送 `/newbot` 命令并按照提示创建新机器人
3. 记下BotFather提供的API令牌 (BOT_TOKEN)

### 4. 获取目标用户或群组的Chat ID

- 对于个人用户: 在Telegram中搜索 `@userinfobot`，发送任意消息，机器人将返回你的Chat ID
- 对于群组: 将机器人添加到群组，访问 `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates` 查找群组ID

### 5. 配置程序

编辑 `config.py` 文件，设置以下参数:

```python
# Telegram机器人设置
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"  # 替换为你的机器人Token
CHAT_ID = "YOUR_CHAT_ID"  # 替换为目标用户或群组的Chat ID

# 截图设置
INTERVAL_MINUTES = 10  # 截图间隔时间（分钟）
SCREENSHOT_ON_START = True  # 程序启动时是否立即截图
DELETE_AFTER_SEND = True  # 发送后是否删除本地截图文件
```

## 使用方法

运行以下命令启动程序:

```bash
python screenshot_sender.py
```

程序将在后台运行，按照设定的间隔时间定期截图并发送到Telegram。

按 `Ctrl+C` 可停止程序。

## 设置开机自启

### 使用 launchd (macOS推荐方式)

1. 创建一个名为 `com.user.screenshot.plist` 的文件到 `~/Library/LaunchAgents/` 目录:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.user.screenshot</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/完整路径/screenshot_sender.py</string>
    </array>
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
```

2. 替换 `/完整路径/` 为程序实际路径。

3. 加载服务:

```bash
launchctl load ~/Library/LaunchAgents/com.user.screenshot.plist
```

## 注意事项

- 此程序需要获取屏幕截图权限，首次运行时macOS可能会请求授权
- 确保你的电脑在截图期间处于开机状态
- 考虑隐私问题，仅将截图发送到你信任的Telegram账号 