"""
Agent 核心循环模块 (v4)
规模: Professional
预期行数: ~300行

v4 升级: 融入 2026 年 Loop Engineering 技术
- 技术1+7: 轻量图配置引擎 (简化版, 支持 ReAct / Plan-Execute 切换)
- 技术2: 双层循环 (简化版, 固定计划执行, 无动态重规划)
- 技术7: 声明式配置 (YAML 文件 → LoopConfigEngine.from_yaml())
- 技术9: 安全护栏子循环 (简化版: pre-action 权限检查 + post-action 敏感信息扫描)
- 技术5: 基础检查点 (每 5 轮文件存档)

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. AgentState dataclass - 字段:
   - messages: List[Dict] — 完整消息历史
   - turn_count: int — 当前轮次
   - max_turns: int — 最大轮次限制
   - stopped: bool — 是否已停止
   - stop_reason: AgentStopReason — 停止原因
   - error_history: List[Dict] — 错误历史
   - v4 新增: loop_config: Optional[LoopConfig] — 声明式配置
   - v4 新增: execution_plan: Optional[ExecutionPlan] — 简化版双层循环状态
2. AgentCore.__init__ - 注入 Professional 依赖:
   - LLM 客户端 (通过工厂创建, 来自 Phase 2)
   - ToolRegistry (含 Schema 验证, 来自 Phase 3)
   - ContextManager (四级压缩, 来自 Phase 5)
   - PermissionManager (权限检查)
   - v4 新增: SafetyGuardLoop (简化版)
   - v4 新增: LoopConfig (声明式配置)
3. AgentCore.run() - while True 主循环:
   a. 检查停止条件 (max_turns, stopped flag, 会话超时)
   b. 压缩管道 (ContextManager.compact)
   c. 构建上下文 → 调用 LLM (流式) → 解析响应
   d. 如果是工具调用:
      - v4: 行动前安全检查 (safety_guard.pre_action_check)
      - 权限检查 → 工具执行 (分区: 只读并发, 写入串行) → 结果回传
      - v4: 行动后审计 (safety_guard.post_action_audit)
   e. 如果是文本响应: yield 给调用者, Stop Hook 检查
   f. 错误恢复: 8个Continue站点
4. _execute_tools() - 工具分区执行 (只读工具并发, 写入工具串行)
5. _handle_error() - 8种错误恢复策略:
   - RateLimit → 指数退避重试
   - TokenLimit → 截断历史消息
   - ToolError → 注入错误信息继续
   - AuthError → 停止
   - Timeout → 重试
   - ConnectionError → 重试
   - UnknownError → 记录日志, 尝试继续
   - VerificationFailure → CONTINUE-SITE-8: 注入 Verifier 反馈重试, 连续 3 次失败升级 replan / human_required

⚠ 与 Enterprise 版本的差异:
  - 四状态机 (idle/running/expired/error, 无 PAUSED)
  - 单级超时 (仅 session_level, 无 turn_level)
  - 基础流式 (yield 文本块, 无事件总线)
  - 无多 Agent / 无 DSPy / 无热修改 / 无动态断点
  - 简化版安全护栏 (仅基础权限检查 + 敏感信息扫描)
  - 基础检查点 (文件存档, 无 Temporal.io 模式)

⚠ 不要硬编码供应商名称, 通过工厂函数创建LLM客户端
⚠ 确保实现了真正的事件循环 (while True), 不要在一次工具调用后返回
⚠ 工具分区执行: 只读工具 (并发) vs 写入工具 (串行)
⚠ 声明式配置: 循环策略可通过 YAML 配置切换 (react ↔ plan-execute)
"""

from typing import List, Dict, Any, Optional, Iterator, AsyncIterator, Literal
from dataclasses import dataclass, field
from enum import Enum, auto

from llm.client import LLMClient
from tools.registry import ToolRegistry
from permissions.models import PermissionManager
from .context import ContextManager


# ═══════════════════════════════════════════════════════════
# 状态机与停止原因
# ═══════════════════════════════════════════════════════════

class AgentState(Enum):
    """Agent 状态枚举 (Professional: 四状态机)"""
    IDLE = "idle"          # 会话尚未启动
    RUNNING = "running"    # 循环正在执行
    EXPIRED = "expired"    # 达到轮次上限或超时
    ERROR = "error"        # 不可恢复异常


class AgentStopReason(Enum):
    """Agent 停止原因"""
    COMPLETED = "completed"        # 正常完成
    MAX_TURNS = "max_turns"        # 达到轮次上限
    MANUAL_STOP = "manual_stop"    # 手动停止
    ERROR = "error"                # 异常错误
    TIMEOUT = "timeout"            # 超时


# ═══════════════════════════════════════════════════════════
# v4 新增: 声明式配置 (技术7 - 简化版)
# ═══════════════════════════════════════════════════════════

@dataclass
class LoopConfig:
    """声明式循环配置 (Professional 简化版)"""
    type: Literal["react", "plan-execute"] = "react"
    max_iterations: int = 50
    stop_conditions: List[Dict[str, Any]] = field(default_factory=list)
    models: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    checkpoint_interval: int = 5
    guardrails: Optional[Dict[str, Any]] = None


class LoopConfigEngine:
    """根据 YAML 配置生成 Loop 运行时"""
    STRATEGIES: Dict[str, str] = {
        "react": "ReactLoop",
        "plan-execute": "PlanExecuteLoop",
    }

    @classmethod
    def from_yaml(cls, config_path: str) -> "BaseLoop":
        raise NotImplementedError("AI: 读取 YAML 生成 LoopConfig，并按 STRATEGIES 选择循环策略；未知策略名时抛出明确错误")


# ═══════════════════════════════════════════════════════════
# v4 新增: 双层循环 (技术2 - 简化版)
# ═══════════════════════════════════════════════════════════

@dataclass
class PlanStep:
    """执行计划中的单个步骤"""
    id: str
    description: str
    status: str = "pending"  # pending | running | success | failed


@dataclass
class ExecutionPlan:
    """执行计划 (简化版, 无动态重规划)"""
    steps: List[PlanStep] = field(default_factory=list)
    current_step_index: int = 0


# ═══════════════════════════════════════════════════════════
# v4 新增: 安全护栏子循环 (技术9 - 简化版)
#
# ⚠ 权威定义在 references/06-phase-permissions.md，本处只保留接口骨架。
# ═══════════════════════════════════════════════════════════

class SafetyVerdict(Enum):
    """安全检查结果"""
    ALLOW = "allow"
    BLOCK = "block"


class SafetyGuardLoop:
    """
    安全护栏子循环 (Professional 简化版)
    - 行动前: 基础权限检查
    - 行动后: 敏感信息扫描
    """

    def __init__(self) -> None:
        self.blocked_tools: List[str] = ["rm", "drop", "delete"]
        self.secret_patterns: List[str] = []  # AI: 在此填入敏感信息正则

    async def pre_action_check(self, action: Dict[str, Any], agent_state: Dict[str, Any]) -> SafetyVerdict:
        """行动前检查: 工具名是否在黑名单中"""
        raise NotImplementedError("AI: 按 references/06-phase-permissions.md 实现：命中黑名单或权限拒绝时返回 BLOCK，并给出可注入给 Agent 的拒绝原因")

    async def post_action_audit(self, action: Dict[str, Any], output: str) -> SafetyVerdict:
        """行动后审计: 扫描输出中的敏感信息"""
        raise NotImplementedError("AI: 按 references/06-phase-permissions.md 实现：用 secret_patterns 扫描输出，命中时返回 BLOCK")


# ═══════════════════════════════════════════════════════════
# AgentRunState
# ═══════════════════════════════════════════════════════════

@dataclass
class AgentRunState:
    """Agent 运行时状态 — Professional 版 (v4)"""
    status: AgentState = AgentState.IDLE
    messages: List[Dict[str, Any]] = field(default_factory=list)
    turn_count: int = 0
    max_turns: int = 50
    stopped: bool = False
    stop_reason: Optional[AgentStopReason] = None
    error_history: List[Dict[str, Any]] = field(default_factory=list)

    # 恢复标志
    has_attempted_reactive_compact: bool = False
    consecutive_errors: int = 0
    max_consecutive_errors: int = 3

    # 超时
    session_started_at: float = 0.0
    session_timeout_seconds: float = 600.0

    # v4 新增
    loop_config: Optional[LoopConfig] = None
    execution_plan: Optional[ExecutionPlan] = None


# ═══════════════════════════════════════════════════════════
# AgentCore — Professional 版主循环
# ═══════════════════════════════════════════════════════════

class AgentCore:
    """
    Agent 核心循环 — Professional 版 (v4)

    架构约束:
      - 状态: 单一 AgentRunState 实例
      - 输出: AsyncGenerator 流式 yield 事件
      - 恢复: 8个 continue 站点
      - 配置: 支持从 LoopConfig 声明式加载
      - 护栏: 简化版 SafetyGuardLoop
    """

    def __init__(
        self,
        llm_client: LLMClient,
        tool_registry: ToolRegistry,
        context_manager: ContextManager,
        permission_manager: PermissionManager,
        safety_guard: SafetyGuardLoop,
        loop_config: LoopConfig,
    ) -> None:
        raise NotImplementedError("AI: 保存注入的依赖，并初始化 AgentRunState")

    async def run(self, user_input: str) -> AsyncIterator[str]:
        """
        Agent 主循环 (Professional v4)

        前置检查:
          - 轮次上限 → EXPIRED
          - 会话超时 → EXPIRED

        主循环体:
          1. 轮次开始
          2. 基础检查点 (每 5 轮文件存档)
          3. 压缩管道
          4. LLM 调用 (流式)
          5. 处理 tool_use:
             a. 声明式配置路由 (根据 loop_config.type 选择 react/plan-execute)
             b. pre_action_check (安全护栏)
             c. 工具分区执行 (只读并发, 写入串行)
             d. post_action_audit (安全护栏)
             e. CONTINUE-SITE-7: 正常工具执行完成
          6. 处理纯文本: yield 给调用者, Stop Hook 检查

        错误恢复 (8 个 Continue 站点):
          - RateLimit → 指数退避重试
          - TokenLimit → 截断历史消息
          - ToolError → 注入错误信息继续
          - AuthError → 停止
          - Timeout → 重试
          - ConnectionError → 重试
          - UnknownError → 记录日志, 尝试继续
          - VerificationFailure → CONTINUE-SITE-8: 注入 Verifier 反馈重试, 连续 3 次失败升级 replan / human_required
        """
        raise NotImplementedError("AI: 按本方法的文档字符串与 references/04-phase-agent-loop.md 实现永不退出的主循环")

    def _execute_tools(self, tool_calls: List[Any]) -> List[Dict[str, Any]]:
        """工具分区执行: 只读工具 (并发) vs 写入工具 (串行)"""
        raise NotImplementedError("AI: 按 references/03-phase-tools.md 实现：只读工具并发、写入工具串行，执行前后分别调用安全护栏")

    def _handle_error(self, error: Exception, turn: int) -> AgentStopReason:
        """8种错误恢复策略"""
        raise NotImplementedError("AI: 按 references/08-core-concepts.md 的 ErrorKind 与 references/04-phase-agent-loop.md 的 8 个 Continue 站点实现恢复策略")

    def _save_checkpoint(self) -> None:
        """基础检查点: 每 5 轮文件存档"""
        raise NotImplementedError("AI: 按 references/13-long-running-session.md 把当前状态存档；落盘前先完成待写入的事件")

    def reset(self) -> None:
        """重置状态"""
        raise NotImplementedError("AI: 重置 AgentRunState；has_attempted_reactive_compact 的重置规则以 references/04-phase-agent-loop.md 为准")


# ═══════════════════════════════════════════════════════════
# AI 构建指引: 关键陷阱
# ═══════════════════════════════════════════════════════════

"""
⚠ 实现时必须注意的陷阱:

1. 真正的事件循环:
   使用 while True, 不要在一次工具调用后直接返回。
   只有达到终止条件才 break。

2. 工具分区执行:
   只读工具 (如 read_file, grep) 可并发执行,
   写入工具 (如 write_file, bash) 必须串行执行。

3. has_attempted_reactive_compact 不重置:
   该标志是跨轮次的持久保护, 不要在 while 循环顶部重置。

4. 状态整体替换:
   使用 self.state.messages = [*self.state.messages, new_msg]
   而非 self.state.messages.append(new_msg)

5. 声明式配置:
   循环策略通过 YAML 配置切换 (react ↔ plan-execute),
   不要在代码中硬编码循环逻辑。

6. 安全护栏:
   pre_action_check 返回 BLOCK 后, 注入拒绝原因让 Agent 尝试替代方案,
   而非直接终止。
"""
