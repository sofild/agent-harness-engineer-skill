"""
Hook 系统模块
规模: Enterprise
预期行数: ~150行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. HookPoint enum - PRE_LLM, POST_LLM, PRE_TOOL, POST_TOOL, ON_ERROR, ON_STOP
2. Hook dataclass - name, hook_point, priority, handler
3. HookManager 类:
   - register(hook: Hook) - 注册 Hook
   - execute(hook_point: HookPoint, context: Dict) -> Dict - 执行 Hook 链
   - 优先级排序
   - 短路机制 (Hook 返回特定值可中断后续执行)
4. 内置 Hook 示例:
   - 敏感词过滤 (PRE_LLM)
   - 响应长度限制 (POST_LLM)
   - 工具调用日志 (PRE_TOOL + POST_TOOL)
   - 错误告警 (ON_ERROR)

⚠ Hook 按优先级排序执行
⚠ Hook 执行错误不中断主流程；但约束型 Hook（如 PRE_TOOL 权限 Hook）超时或出错时按拒绝处理，以 references/06-phase-permissions.md 为准
"""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Any, Callable, Dict


class HookPoint(Enum):
    """Hook 触发点"""
    PRE_LLM = auto()
    POST_LLM = auto()
    PRE_TOOL = auto()
    POST_TOOL = auto()
    ON_ERROR = auto()
    ON_STOP = auto()


@dataclass
class Hook:
    """Hook 定义"""
    name: str
    hook_point: HookPoint
    handler: Callable[[Dict[str, Any]], Any]
    priority: int = 0


class HookManager:
    """Hook 管理器"""

    def register(self, hook: Hook) -> None:
        raise NotImplementedError("AI: 按 hook_point 登记 Hook，并按 priority 排序；名称重复时抛出明确错误")

    async def execute(self, point: HookPoint, context: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("AI: 依次执行同一触发点的 Hook 链并传递 context；能力型 Hook 出错只记录日志，约束型 Hook 超时或出错时按拒绝处理（references/06-phase-permissions.md）")
