"""
性能优化工具模块
"""
import time
from functools import wraps
from logger_config import logger
from typing import Callable, Any


def timer_decorator(func: Callable) -> Callable:
    """
    计时装饰器 - 用于测量函数执行时间
    
    Args:
        func: 被装饰的函数
        
    Returns:
        包装后的函数
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        logger.debug(f"开始执行函数: {func.__name__}")
        
        try:
            result = func(*args, **kwargs)
            elapsed_time = time.time() - start_time
            logger.debug(f"函数 {func.__name__} 执行完成，耗时: {elapsed_time:.2f}秒")
            return result
        except Exception as e:
            elapsed_time = time.time() - start_time
            logger.error(f"函数 {func.__name__} 执行失败，耗时: {elapsed_time:.2f}秒, 错误: {str(e)}")
            raise
    
    return wrapper


class PerformanceMonitor:
    """性能监控类"""
    
    def __init__(self):
        self.timings = {}
    
    def start_timer(self, name: str):
        """
        开始计时
        
        Args:
            name: 计时器名称
        """
        self.timings[name] = time.time()
        logger.debug(f"计时器 '{name}' 启动")
    
    def stop_timer(self, name: str) -> float:
        """
        停止计时并返回耗时
        
        Args:
            name: 计时器名称
            
        Returns:
            耗时（秒）
        """
        if name not in self.timings:
            logger.warning(f"计时器 '{name}' 未启动")
            return 0.0
        
        elapsed = time.time() - self.timings[name]
        logger.info(f"计时器 '{name}' 耗时: {elapsed:.2f}秒")
        del self.timings[name]
        return elapsed
    
    def get_stats(self) -> dict:
        """
        获取性能统计
        
        Returns:
            性能统计数据
        """
        return {
            'active_timers': list(self.timings.keys()),
            'total_active': len(self.timings)
        }


# 全局性能监控实例
perf_monitor = PerformanceMonitor()
