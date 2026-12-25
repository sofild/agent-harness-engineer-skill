"""
工具注册表模块 (抽象接口)
规模: Professional
预期行数: ~80行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. ToolDefinition dataclass - name, description, parameters (JSON Schema), handler, category
2. ToolCategory enum - READ_ONLY, WRITE, NETWORK, SYSTEM
3. ToolRegistry 类:
   - register(tool: ToolDefinition) - 注册工具
   - get(name: str) -> ToolDefinition - 按名称获取
   - list_by_category(category: ToolCategory) -> List - 按类别列出
   - get_schemas() -> List[Dict] - 获取所有工具的 OpenAI function calling 格式
   - get_read_only() / get_write() - 获取只读/写入工具分组

⚠ 工具分区执行依赖于 get_read_only() 和 get_write() 方法
⚠ 工具参数使用 JSON Schema 格式定义
⚠ 工具执行器由调用方提供, 注册表只管理元数据
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Callable, Dict, List, Optional


class ToolCategory(Enum):
    """工具类别"""
    READ_ONLY = auto()
    WRITE = auto()
    NETWORK = auto()
    SYSTEM = auto()


@dataclass
class ToolDefinition:
    """工具定义"""
    name: str
    description: str
    parameters: Dict[str, Any] = field(default_factory=dict)  # JSON Schema
    handler: Optional[Callable[..., Any]] = None
    category: ToolCategory = ToolCategory.READ_ONLY


class ToolRegistry:
    """工具注册表"""

    def __init__(self) -> None:
        self._tools: Dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        raise NotImplementedError("AI: 按 references/03-phase-tools.md 登记；校验 parameters 是合法的 JSON Schema，名称重复时抛出明确错误")

    def get(self, name: str) -> ToolDefinition:
        raise NotImplementedError("AI: 按名称返回工具定义；未知工具抛出明确错误")

    def list_by_category(self, category: ToolCategory) -> List[ToolDefinition]:
        raise NotImplementedError("AI: 返回指定类别的工具定义列表")

    def get_schemas(self) -> List[Dict[str, Any]]:
        raise NotImplementedError("AI: 转换为 OpenAI function calling 格式，顺序与注册顺序一致")

    def get_read_only(self) -> List[ToolDefinition]:
        raise NotImplementedError("AI: 返回 READ_ONLY 类别的工具")

    def get_write(self) -> List[ToolDefinition]:
        raise NotImplementedError("AI: 返回 WRITE 类别的工具")
