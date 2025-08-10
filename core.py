#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import logging
import schedule
from datetime import datetime
from PIL import ImageGrab

# 配置参数
INTERVAL_MINUTES = 1  # 截图间隔（分钟）
SCREENSHOT_ON_START = True  # 启动时是否立即截图

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

def take_screenshot():
    """
    捕获屏幕截图并保存到本地文件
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

def screenshot_task():
    """
    执行截图任务
    """
    filepath = take_screenshot()
    if filepath:
        logger.info(f"截图任务完成: {filepath}")
    else:
        logger.error("截图任务失败")

def start_scheduler():
    """
    启动定时任务
    """
    # 设置定时任务
    schedule.every(INTERVAL_MINUTES).minutes.do(screenshot_task)
    
    logger.info(f"定时截图服务已启动，每{INTERVAL_MINUTES}分钟截图一次")
    
    # 立即执行一次
    if SCREENSHOT_ON_START:
        logger.info("启动时执行一次截图")
        screenshot_task()
    
    # 持续运行定时任务
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    logger.info("启动定时截图程序")
    try:
        start_scheduler()
    except KeyboardInterrupt:
        logger.info("程序已手动停止")
    except Exception as e:
        logger.error(f"程序异常退出: {str(e)}")