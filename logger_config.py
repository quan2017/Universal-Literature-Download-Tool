"""
日志系统配置模块
"""
import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime
import config


def setup_logger(name='literature_downloader', log_level=logging.DEBUG):
    """
    设置日志记录器
    
    Args:
        name: 日志记录器名称
        log_level: 日志级别
        
    Returns:
        配置好的logger对象
    """
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    
    # 避免重复添加handler
    if logger.handlers:
        return logger
    
    # 创建日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台处理器（彩色输出）
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 调试日志文件处理器
    debug_log_file = os.path.join(
        config.LOG_DIR, 
        f'debug_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
    )
    debug_handler = RotatingFileHandler(
        debug_log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    debug_handler.setLevel(logging.DEBUG)
    debug_handler.setFormatter(formatter)
    logger.addHandler(debug_handler)
    
    # 错误日志文件处理器
    error_log_file = os.path.join(
        config.LOG_DIR, 
        f'error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
    )
    error_handler = RotatingFileHandler(
        error_log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=10,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    logger.addHandler(error_handler)
    
    return logger


# 创建全局logger实例
logger = setup_logger()
