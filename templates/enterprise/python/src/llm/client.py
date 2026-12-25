"""
LLM 客户端抽象接口 - 企业版
规模: Enterprise
预期行数: ~80行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. Message, ToolCall, LLMResponse dataclass (同 Professional)
2. LLMClient 抽象类 - 扩展接口:
   - chat() - 基础调用
   - chat_stream() - 流式调用 (async generator)
   - count_tokens() - Token 计数
   - health_check() - 供应商健康检查
3. LLMUsage dataclass - prompt_tokens, completion_tokens, cost
4. LLMError 自定义异常类

⚠ 流式接口是 Enterprise 的关键要求
⚠ 包括成本追踪 (Usage 中的 cost 字段)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Dict, List, Optional


@dataclass
class Message:
    """标准化消息格式"""
    role: str
    content: Optional[str] = None
    tool_calls: Optional[List["ToolCall"]] = None
    tool_call_id: Optional[str] = None


@dataclass
class ToolCall:
    """标准化工具调用格式"""
    id: str
    name: str
    arguments: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LLMUsage:
    """Token 使用量和成本"""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost: float = 0.0


@dataclass
class LLMResponse:
    """标准化 LLM 响应格式"""
    content: Optional[str] = None
    tool_calls: List[ToolCall] = field(default_factory=list)
    usage: LLMUsage = field(default_factory=LLMUsage)
    finish_reason: Optional[str] = None
    model: Optional[str] = None
    latency_ms: float = 0.0


class LLMError(Exception):
    """LLM 调用错误"""

    def __init__(
        self,
        error_type: str,
        message: str,
        retryable: bool = False,
        status_code: Optional[int] = None,
    ) -> None:
        super().__init__(message)
        self.error_type = error_type
        self.retryable = retryable
        self.status_code = status_code


class LLMClient(ABC):
    """LLM 客户端抽象接口 - 企业版"""

    @abstractmethod
    async def chat(
        self, messages: List[Message], tools: Optional[List[Dict[str, Any]]] = None
    ) -> LLMResponse:
        """发送消息并获取响应"""
        raise NotImplementedError("AI: 按用户选择的供应商实现此接口，把响应转换为统一的 LLMResponse 并填充 usage（含成本，references/02-phase-llm.md）")

    @abstractmethod
    async def chat_stream(
        self, messages: List[Message], tools: Optional[List[Dict[str, Any]]] = None
    ) -> AsyncIterator[str]:
        """流式发送消息并逐块返回响应"""
        raise NotImplementedError("AI: 按供应商的流式接口实现为 async generator，逐块 yield 文本；工具调用片段的解析交给 StreamingLoopEngine")

    @abstractmethod
    async def count_tokens(self, messages: List[Message]) -> int:
        """计算消息的 Token 数量"""
        raise NotImplementedError("AI: 优先使用供应商的 token 计数接口，其次使用对应的 tokenizer 精确计算")

    @abstractmethod
    async def health_check(self) -> bool:
        """检查 LLM 服务是否可用"""
        raise NotImplementedError("AI: 发起轻量探测并在超时内返回结果；超时或异常一律返回 False")
