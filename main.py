#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import logging
import schedule
import asyncio
from datetime import datetime
from PIL import ImageGrab
from typing import List, Dict, Any
from baml_client.types import DecisionNote
from call_llm import analyze_image
from desktop_notifier import DesktopNotifier, Urgency

# 配置参数
INTERVAL_MINUTES = 1  # 截图间隔（分钟）
SCREENSHOT_ON_START = True  # 启动时是否立即截图
MAX_CONTEXT_SIZE = 100  # 最大上下文保存数量

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# 初始化桌面通知器
notifier = DesktopNotifier(
    app_name="Screenshot Analyzer",
    app_icon=None  # 可以设置应用图标路径
)

# 内存中的上下文存储
screenshot_context: List[Dict[str, Any]] = []

def take_screenshot() -> str:
    """
    捕获屏幕截图并保存到本地文件
    
    Returns:
        截图文件路径，失败时返回空字符串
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
        return ""

def add_to_context(analysis_result: DecisionNote) -> None:
    """
    将分析结果添加到内存上下文中
    
    Args:
        analysis_result: LLM分析结果
    """
    global screenshot_context
    
    # 如果超过最大数量，删除最旧的记录
    if len(screenshot_context) > MAX_CONTEXT_SIZE:
        removed = screenshot_context.pop(0)
        logger.info(f"上下文已满，移除最旧记录: {removed['image_path']}")
    
    logger.info(f"上下文已更新，当前记录数: {len(screenshot_context)}")

def get_context_summary() -> Dict[str, Any]:
    """
    获取上下文摘要信息
    
    Returns:
        上下文摘要字典
    """
    return {
        "total_screenshots": len(screenshot_context),
        "latest_screenshot": screenshot_context[-1] if screenshot_context else None,
        "context_size_limit": MAX_CONTEXT_SIZE
    }

async def send_notification_async(analysis_text: str) -> None:
    """
    发送桌面通知（异步）
    
    Args:
        analysis_text: LLM分析结果文本
    """
    try:
        # 截取分析文本的前200个字符作为通知内容
        notification_text = analysis_text[:200]
        if len(analysis_text) > 200:
            notification_text += "..."
        
        # 发送通知
        await notifier.send(
            title="重回正轨！",
            message=notification_text,
            urgency=Urgency.Normal
        )
        
        logger.info("桌面通知已发送")
        
    except Exception as e:
        logger.error(f"发送桌面通知失败: {str(e)}")

def send_notification(analysis_text: DecisionNote) -> None:
    """
    发送桌面通知（同步包装器）
    
    Args:
        analysis_text: LLM分析结果文本
    """
    try:
        # 检查是否已有运行中的事件循环
        try:
            loop = asyncio.get_running_loop()
            # 如果有运行中的循环，使用线程来运行异步函数
            import threading
            import concurrent.futures
            
            def run_in_thread():
                # 在新线程中创建新的事件循环
                new_loop = asyncio.new_event_loop()
                asyncio.set_event_loop(new_loop)
                try:
                    if analysis_text.need_notification:
                        new_loop.run_until_complete(send_notification_async(analysis_text.content))
                finally:
                    new_loop.close()
            
            thread = threading.Thread(target=run_in_thread)
            thread.start()
            thread.join(timeout=5)  # 最多等待5秒
            
        except RuntimeError:
            # 没有运行中的事件循环，可以直接使用asyncio.run
            if analysis_text.need_notification:
                asyncio.run(send_notification_async(analysis_text.content))
            
    except Exception as e:
        logger.error(f"发送桌面通知失败: {str(e)}")

def screenshot_and_analyze():
    """
    执行截图并进行LLM分析的完整流程
    """
    # 1. 截图
    filepath = take_screenshot()
    if not filepath:
        logger.error("截图失败，跳过分析")
        return
    
    # 2. LLM分析
    logger.info("开始LLM分析...")
    analysis_result = analyze_image(filepath)
    
    if analysis_result:
        # 3. 添加到上下文
        add_to_context(analysis_result)
        
        # 4. 发送桌面通知
        send_notification(analysis_result)
        
        # 5. 打印上下文摘要
        summary = get_context_summary()
        logger.info(f"上下文摘要: {summary['total_screenshots']}张截图已分析")
    else:
        logger.error("LLM分析失败")

def start_scheduler():
    """
    启动定时任务
    """
    # 检查环境变量
    if not os.getenv('OPENAI_API_KEY'):
        logger.error("OPENAI_API_KEY环境变量未设置，请设置后重新运行")
        return
    
    if not os.getenv('OPENAI_BASE_URL'):
        logger.error("OPENAI_BASE_URL环境变量未设置，请设置后重新运行")
        return
    
    # 设置定时任务
    schedule.every(INTERVAL_MINUTES).minutes.do(screenshot_and_analyze)
    
    logger.info(f"定时截图分析服务已启动，每{INTERVAL_MINUTES}分钟执行一次")
    logger.info(f"上下文最大保存数量: {MAX_CONTEXT_SIZE}")
    
    # 立即执行一次
    if SCREENSHOT_ON_START:
        logger.info("启动时执行一次截图分析")
        screenshot_and_analyze()
    
    # 持续运行定时任务
    while True:
        schedule.run_pending()
        time.sleep(1)

def print_context_info():
    """
    打印当前上下文信息（调试用）
    """
    logger.info(f"=== 上下文信息 ===")
    logger.info(f"总截图数: {len(screenshot_context)}")
    
    for i, item in enumerate(screenshot_context[-5:]):  # 显示最近5条
        logger.info(f"[{i+1}] {item['image_path']} - {item['analysis'][:50]}...")

if __name__ == "__main__":
    logger.info("启动截图分析程序")
    logger.info("需要设置以下环境变量:")
    logger.info("- OPENAI_API_KEY: OpenAI API密钥")
    logger.info("- OPENAI_BASE_URL: OpenAI API基础URL")
    
    try:
        start_scheduler()
    except KeyboardInterrupt:
        logger.info("程序已手动停止")
        logger.info("最终上下文统计:")
        summary = get_context_summary()
        logger.info(f"共分析了 {summary['total_screenshots']} 张截图")
    except Exception as e:
        logger.error(f"程序异常退出: {str(e)}")