"""
权限管理模块
规模: Professional
预期行数: ~120行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. PermissionRule dataclass - path_pattern, allowed_operations, deny_operations, reason
2. PermissionRequest dataclass - operation, path, tool_name
3. PermissionResult enum - ALLOWED, DENIED, ASK_USER
4. PermissionManager 类:
   - add_rule(rule: PermissionRule) - 添加规则
   - check(request: PermissionRequest) -> PermissionResult - 检查权限
   - 支持通配符路径匹配 (* 和 **)
   - 规则优先级: 具体路径 > 通配符路径, deny > allow

⚠ 路径匹配需要支持 glob 模式
⚠ 默认拒绝 (deny by default), 显式允许
⚠ 规则按优先级排序；逐级匹配且不短路，以 references/06-phase-permissions.md 为准
"""

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List


class PermissionResult(Enum):
    """权限检查结果"""
    ALLOWED = auto()
    DENIED = auto()
    ASK_USER = auto()


@dataclass
class PermissionRule:
    """权限规则"""
    path_pattern: str
    allowed_operations: List[str] = field(default_factory=list)
    deny_operations: List[str] = field(default_factory=list)
    reason: str = ""


@dataclass
class PermissionRequest:
    """权限检查请求"""
    operation: str
    path: str
    tool_name: str


class PermissionManager:
    """权限管理器"""

    def __init__(self) -> None:
        self.rules: List[PermissionRule] = []

    def add_rule(self, rule: PermissionRule) -> None:
        raise NotImplementedError("AI: 以追加方式登记规则；运行时不得放宽已有的 deny 规则（references/06-phase-permissions.md）")

    def check(self, request: PermissionRequest) -> PermissionResult:
        raise NotImplementedError("AI: 按 references/06-phase-permissions.md 实现：默认拒绝、显式允许；规则按优先级排序（具体路径 > 通配符路径，deny > allow），逐级匹配且不短路")

    def _match_path(self, path: str, pattern: str) -> bool:
        raise NotImplementedError("AI: 先解析真实路径再做 glob 匹配；不要用字符串前缀判断")
