#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import base64
import logging
from openai import OpenAI
from typing import Optional, Dict, Any
from dotenv import load_dotenv

from baml_client.sync_client import b
from baml_client.types import ScreenshotAnysis, DecisionNote

load_dotenv()

# 配置日志
logger = logging.getLogger(__name__)

class LLMAnalyzer:
    """
    LLM图片分析器，使用OpenAI API分析截图内容
    """
    
    def __init__(self):
        """
        初始化LLM分析器，从环境变量读取配置
        """
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.base_url = os.getenv('OPENAI_BASE_URL')
        self.model = 'gemini-2.5-flash-lite'
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY环境变量未设置")
        
        if not self.base_url:
            raise ValueError("OPENAI_BASE_URL环境变量未设置")
        
        # 初始化OpenAI客户端
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        
        logger.info(f"LLM分析器已初始化，使用模型: {self.model}")
    
    def encode_image(self, image_path: str) -> str:
        """
        将图片文件编码为base64字符串
        
        Args:
            image_path: 图片文件路径
            
        Returns:
            base64编码的图片字符串
        """
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            logger.error(f"图片编码失败: {str(e)}")
            raise
        
    def analyze_img(self, image_path: str) -> ScreenshotAnysis:
        from baml_py import Image
        r = b.Anysis(Image.from_base64('image/png', self.encode_image(image_path)))
        return r
    
    def decision(self, image_path: str) -> DecisionNote:
        a = self.analyze_img(image_path)
        r = b.Decision(str(a.model_dump()), target="编写一个全栈应用")
        return r
    
    def analyze_screenshot(self, image_path: str) -> Optional[Dict[str, Any]]:
        """
        分析截图内容
        
        Args:
            image_path: 截图文件路径
            
        Returns:
            分析结果字典，包含图片路径和分析内容
        """
        try:
            # 检查文件是否存在
            if not os.path.exists(image_path):
                logger.error(f"图片文件不存在: {image_path}")
                return None
            
            # 编码图片
            base64_image = self.encode_image(image_path)
            
            # 构建消息
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "请详细描述这张截图的内容，包括界面元素、文本内容、应用程序类型等信息。请用中文回答。"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
            
            # 调用API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages, # type: ignore
                max_tokens=1000
            )
            
            # 提取分析结果
            analysis = response.choices[0].message.content
            
            result = {
                "image_path": image_path,
                "analysis": analysis,
                "timestamp": os.path.getctime(image_path)
            }
            
            logger.info(f"图片分析完成: {image_path}")
            return result
            
        except Exception as e:
            logger.error(f"LLM分析失败: {str(e)}")
            return None

# 创建全局分析器实例
_analyzer = None

def get_analyzer() -> LLMAnalyzer:
    """
    获取LLM分析器实例（单例模式）
    
    Returns:
        LLMAnalyzer实例
    """
    global _analyzer
    if _analyzer is None:
        _analyzer = LLMAnalyzer()
    return _analyzer

def analyze_image(image_path: str) -> DecisionNote | None:
    """
    分析图片的便捷函数
    
    Args:
        image_path: 图片文件路径
        
    Returns:
        分析结果字典
    """
    try:
        analyzer = get_analyzer()
        return analyzer.decision(image_path)
    except Exception as e:
        logger.error(f"获取分析器失败: {str(e)}")
        return None