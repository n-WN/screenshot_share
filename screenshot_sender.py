#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import logging
import schedule
from datetime import datetime
from PIL import ImageGrab
import requests
import config

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

def take_screenshot():
    """
    捕获屏幕截图并保存到临时文件
    """
    try:
        # 生成带时间戳的文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        
        # 确保存储截图的目录存在
        os.makedirs('screenshots', exist_ok=True)
        filepath = os.path.join('screenshots', filename)
        
        # 捕获屏幕截图
        screenshot = ImageGrab.grab()
        screenshot.save(filepath)
        logger.info(f"截图已保存: {filepath}")
        
        return filepath
    except Exception as e:
        logger.error(f"截图失败: {str(e)}")
        return None

def send_to_telegram(filepath):
    """
    通过Telegram API发送截图
    """
    if not filepath or not os.path.exists(filepath):
        logger.error("文件路径无效或文件不存在")
        return False
    
    try:
        url = f"https://api.telegram.org/bot{config.BOT_TOKEN}/sendPhoto"
        
        with open(filepath, 'rb') as photo:
            files = {'photo': photo}
            data = {'chat_id': config.CHAT_ID}
            response = requests.post(url, files=files, data=data)
        
        if response.status_code == 200:
            logger.info(f"截图已成功发送到Telegram")
            # 可选：发送成功后删除本地文件
            if config.DELETE_AFTER_SEND:
                os.remove(filepath)
                logger.info(f"已删除本地文件: {filepath}")
            return True
        else:
            logger.error(f"发送到Telegram失败: {response.text}")
            return False
    
    except Exception as e:
        logger.error(f"发送到Telegram时出错: {str(e)}")
        return False

def screenshot_and_send():
    """
    捕获屏幕截图并发送到Telegram
    """
    filepath = take_screenshot()
    if filepath:
        send_to_telegram(filepath)

def start_scheduler():
    """
    启动定时任务
    """
    # 设置定时任务
    schedule.every(config.INTERVAL_MINUTES).minutes.do(screenshot_and_send)
    
    logger.info(f"定时截图服务已启动，每{config.INTERVAL_MINUTES}分钟截图一次")
    
    # 立即执行一次
    if config.SCREENSHOT_ON_START:
        logger.info("启动时执行一次截图")
        screenshot_and_send()
    
    # 持续运行定时任务
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    logger.info("启动截图发送程序")
    try:
        start_scheduler()
    except KeyboardInterrupt:
        logger.info("程序已手动停止")
    except Exception as e:
        logger.error(f"程序异常退出: {str(e)}") 