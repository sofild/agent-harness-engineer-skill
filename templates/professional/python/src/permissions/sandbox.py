"""
沙箱执行环境
规模: Professional
预期行数: ~100行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. SandboxConfig dataclass - allowed_dirs, max_file_size, timeout, network_enabled
2. Sandbox 类:
   - execute(tool_call: ToolCall) -> ToolResult - 在受限环境中执行工具调用
   - 文件系统隔离 (只允许在 allowed_dirs 内操作)
   - 超时控制 (asyncio.wait_for)
   - 文件大小限制
   - 命令执行限制 (可选)
3. ToolResult dataclass - success, output, error, duration

⚠ 使用 tempfile 创建临时工作目录
⚠ 所有文件操作必须验证路径在允许范围内
⚠ 设置超时防止无限循环
"""

from dataclasses import dataclass, field
from typing import Any, Awaitable, List, Optional

from llm.client import ToolCall


@dataclass
class SandboxConfig:
    """沙箱配置"""
    allowed_dirs: List[str] = field(default_factory=list)
    max_file_size: int = 10 * 1024 * 1024
    timeout: float = 30.0
    network_enabled: bool = False


@dataclass
class ToolResult:
    """工具执行结果"""
    success: bool = True
    output: str = ""
    error: Optional[str] = None
    duration: float = 0.0


class Sandbox:
    """沙箱执行环境"""

    def __init__(self, config: SandboxConfig) -> None:
        self.config = config

    async def execute(self, tool_call: ToolCall) -> ToolResult:
        raise NotImplementedError("AI: 在受限环境中执行工具调用：所有文件操作先校验真实路径位于 allowed_dirs 内，用 asyncio.wait_for 做超时控制，并限制文件大小（references/12-sandbox-advanced.md）")

    def _validate_path(self, path: str) -> bool:
        raise NotImplementedError("AI: 解析真实路径后判断是否位于 allowed_dirs 之内；不要用字符串前缀判断")

    async def _set_timeout(self, coro: Awaitable[Any]) -> Any:
        raise NotImplementedError("AI: 用 asyncio.wait_for 为一次执行设置超时；超时按失败处理，不得放行")
