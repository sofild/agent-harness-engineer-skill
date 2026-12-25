"""
LLM 重试模块
规模: Enterprise
预期行数: ~100行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. RetryConfig dataclass - max_retries, base_delay, max_delay, backoff_factor, retryable_errors
2. RetryPolicy 类:
   - 指数退避 (exponential backoff with jitter)
   - 针对不同错误类型的策略:
     - RateLimit (429): 使用 Retry-After header
     - ServerError (5xx): 指数退避
     - Timeout: 快速重试
     - AuthError (401): 不重试
3. with_retry 装饰器或上下文管理器
4. 熔断器状态: CLOSED, OPEN, HALF_OPEN

⚠ 支持异步重试
⚠ 每次重试记录日志
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Callable, Set


class CircuitState(Enum):
    """熔断器状态"""
    CLOSED = auto()
    OPEN = auto()
    HALF_OPEN = auto()


@dataclass
class RetryConfig:
    """重试配置"""
    max_retries: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    backoff_factor: float = 2.0
    retryable_errors: Set[type] = field(default_factory=set)


class RetryPolicy:
    """重试策略与熔断器"""

    def __init__(self, config: RetryConfig) -> None:
        self.config = config

    async def execute(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        raise NotImplementedError("AI: 按 references/08-core-concepts.md 的 ErrorKind 重试语义实现带 jitter 的指数退避：RateLimit 使用 Retry-After，ServerError 指数退避，Timeout 快速重试，AuthError 不重试；每次重试记录日志")

    def record_success(self) -> None:
        raise NotImplementedError("AI: 记录成功；熔断器处于 HALF_OPEN 且成功达到阈值时回到 CLOSED")

    def record_failure(self) -> None:
        raise NotImplementedError("AI: 记录失败；连续失败达到阈值时把熔断器置为 OPEN")
