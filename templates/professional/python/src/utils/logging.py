"""
日志模块
规模: Professional
预期行数: ~50行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. 使用 Python logging 标准库
2. 提供 get_logger(name) 工厂函数
3. 支持从配置文件中读取日志级别和输出目标
4. 格式: "[时间] [级别] [模块名] 消息"

⚠ 仅使用标准库 logging, 不引入第三方日志库
⚠ 默认输出到 stderr, 可选输出到文件
⚠ 支持 LOG_LEVEL 环境变量覆盖
"""

import logging
from typing import Optional


def setup_logging(level: str = "INFO", log_file: Optional[str] = None) -> None:
    """配置日志"""
    raise NotImplementedError("AI: 用标准库 logging 配置格式「[时间] [级别] [模块名] 消息」，默认输出到 stderr，可选写入文件，并支持 LOG_LEVEL 环境变量覆盖")


def get_logger(name: str) -> logging.Logger:
    """获取指定名称的 logger"""
    raise NotImplementedError("AI: 返回带统一配置的命名 logger")
