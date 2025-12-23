#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
示例配置文件：可选。

脚本默认无需 `config.py` 也可运行；如需固定参数，可复制为 `config.py`。
"""

# 对端平台（av_platform/server.py）地址
AV_PLATFORM_HOST = "127.0.0.1"
AV_PLATFORM_PORT = 8765
AV_TOKEN = "CHANGE_ME"  # 与 server.py --token 一致
AV_SESSION_ID = ""  # 可选：固定会话 id（留空则自动生成）

# 截图设置
INTERVAL_SECONDS = 10
SCREENSHOT_ON_START = True
DELETE_AFTER_SEND = True

# 本地保存目录（发送成功后可删除）
SAVE_DIR = "screenshots"
