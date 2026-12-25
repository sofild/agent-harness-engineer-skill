#!/usr/bin/env python3
"""
Agent 核心循环骨架 (v4)
模块: agent.core
说明: 生产级 Agent 核心循环的参考骨架（方法体为 AI 构建提示，禁止直接复制）

v4 升级: 从简单 ReAct 升级为融合 2026 Loop Engineering 技术的完整结构
- 技术1+7: 轻量图 + 声明式配置 (LoopConfig)
- 技术2: 双层循环 + 动态重规划
- 技术3: 流式事件输出 (AsyncGenerator)
- 技术9: 安全护栏子循环 (SafetyGuardLoop)

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. 升级为 while True 永不退出循环
2. 实现 8 个 Continue 站点错误恢复
3. 使用状态机 (AgentState 枚举: IDLE/RUNNING/EXPIRED/ERROR)
4. 集成轻量图配置引擎 (LoopConfig — 支持 React/Plan-Execute 切换)
5. 集成双层循环 (DualLoopAgent — 含动态重规划)
6. 集成安全护栏子循环 (SafetyGuardLoop — pre_action + post_action)
7. 流式事件输出 (AsyncGenerator[AgentEvent, None])

⚠ 遵循代码生成禁止复制策略: 生成骨架 + TODO + AI 构建提示
⚠ 不要硬编码供应商名称, 通过工厂函数创建 LLM 客户端
⚠ 确保实现了真正的事件循环 (while True), 不要在一次工具调用后返回
"""

from typing import List, Dict, Any, Optional, AsyncIterator, Literal
from dataclasses import dataclass, field
from enum import Enum

from llm.factory import create_llm_client
from llm.client import Message, LLMResponse, BaseLLMClient
from tools.registry import ToolRegistry
from utils.logging import get_logger

logger = get_logger(__name__)


# ═══════════════════════════════════════════════════════════
# 状态机定义 (v4: 新增)
# ═══════════════════════════════════════════════════════════

class AgentState(Enum):
    """Agent 状态枚举"""
    IDLE = "idle"
    RUNNING = "running"
    EXPIRED = "expired"
    ERROR = "error"


# ═══════════════════════════════════════════════════════════
# 事件类型 (v4: 新增)
# ═══════════════════════════════════════════════════════════

@dataclass
class AgentEvent:
    """事件基类"""
    turn: int = 0


@dataclass
class TurnStartEvent(AgentEvent):
    """轮次开始"""
    ...


@dataclass
class TurnEndEvent(AgentEvent):
    """轮次结束"""
    ...


@dataclass
class AssistantTextEvent(AgentEvent):
    """助手文本片段"""
    ...


@dataclass
class ToolUseEvent(AgentEvent):
    """工具调用"""
    ...


@dataclass
class ToolResultEvent(AgentEvent):
    """工具结果"""
    ...


@dataclass
class StateChangeEvent(AgentEvent):
    """状态变更"""
    ...


@dataclass
class ErrorEvent(AgentEvent):
    """错误"""
    ...


@dataclass
class FinalResponseEvent(AgentEvent):
    """最终回复"""
    ...


@dataclass
class PlanGeneratedEvent(AgentEvent):
    """计划生成 (v4)"""
    ...


@dataclass
class SafetyCheckEvent(AgentEvent):
    """安全检查 (v4)"""
    ...


# ═══════════════════════════════════════════════════════════
# v4 新增: 声明式配置 (技术7)
# ═══════════════════════════════════════════════════════════

@dataclass
class LoopConfig:
    """声明式循环配置"""
    type: Literal["react", "plan-execute"] = "react"
    max_iterations: int = 50
    stop_conditions: List[Dict[str, Any]] = field(default_factory=list)
    checkpoint_interval: int = 5


# ═══════════════════════════════════════════════════════════
# v4 新增: 双层循环 (技术2)
# ═══════════════════════════════════════════════════════════

@dataclass
class PlanStep:
    """执行计划步骤"""
    id: str
    description: str
    depends_on: List[str] = field(default_factory=list)
    status: str = "pending"


@dataclass
class ExecutionPlan:
    """执行计划"""
    steps: List[PlanStep] = field(default_factory=list)
    current_step_index: int = 0


# ═══════════════════════════════════════════════════════════
# v4: 安全护栏子循环 (技术9)
#
# ⚠ 单一事实源：SafetyGuardLoop 的**权威定义**在 references/06-phase-permissions.md，
#    另有两处引用在 references/14-observability.md 与 templates/enterprise/python/src/agent/core.py。
#    本处只保留接口骨架，不重复契约，避免四处漂移。
# ═══════════════════════════════════════════════════════════

class SafetyVerdict(Enum):
    """安全检查结果"""
    ALLOW = "allow"
    BLOCK = "block"
    REQUIRE_REPLAN = "require_replan"


class SafetyGuardLoop:
    """安全护栏子循环 — 每个 Action 前后的安全检查（接口骨架）。

    权威定义见 references/06-phase-permissions.md。
    """

    def __init__(self, permission_model: Any, budget: Optional[Any] = None) -> None:
        raise NotImplementedError("AI: 按 references/06-phase-permissions.md 的 SafetyGuardLoop 契约保存权限模型与 Budget")

    async def pre_action_check(self, action: Dict[str, Any], agent_state: Dict[str, Any]) -> SafetyVerdict:
        raise NotImplementedError("AI: 按 references/06-phase-permissions.md 实现：返回 BLOCK 后不得自动重试同一动作，应要求换路径 (REQUIRE_REPLAN) 或升级人工；Hook 超时或异常一律按拒绝处理")

    async def post_action_audit(self, action: Dict[str, Any], output: str) -> SafetyVerdict:
        raise NotImplementedError("AI: 按 references/06-phase-permissions.md 实现：扫描敏感信息，并在每次行动后更新 Budget 消耗")


# ═══════════════════════════════════════════════════════════
# AgentRunState (v4: 增强)
# ═══════════════════════════════════════════════════════════

@dataclass
class AgentRunState:
    """Agent 运行时状态 (v4 增强版)"""
    status: AgentState = AgentState.IDLE
    messages: List[Message] = field(default_factory=list)
    turn_number: int = 0
    max_turns: int = 50
    stopped: bool = False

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
# AgentCore (v4: 完整升级)
# ═══════════════════════════════════════════════════════════

class AgentCore:
    """
    Agent 核心实现 (v4)

    主循环: while True 永不退出
    输出: AsyncGenerator[AgentEvent, None] 流式事件
    恢复: 8 个 Continue 站点（含 v4 新增的 Verification Failure）
    配置: LoopConfig 声明式加载
    护栏: SafetyGuardLoop 包裹每个行动
    预算: 每轮前置检查 Budget，与轮次上限、会话超时三者谁先到谁停
    """

    def __init__(self, llm_config: Dict[str, Any]) -> None:
        raise NotImplementedError("AI: 通过 create_llm_client(llm_config) 创建客户端，初始化 ToolRegistry、AgentRunState、SafetyGuardLoop 与 LoopConfig，并注册默认工具")

    def _register_default_tools(self) -> None:
        raise NotImplementedError("AI: 按 references/03-phase-tools.md 注册少而精的默认工具")

    async def run(self, user_input: str) -> AsyncIterator[AgentEvent]:
        """
        永不退出的 Agent 主循环 (v4)

        前置检查 (每轮):
          1. 轮次上限 → EXPIRED
          2. 会话超时 → EXPIRED
          3. 预算上限 → 触发 BudgetPolicy 降级链 (references/06-phase-permissions.md)
         三者谁先到谁停

        主循环体:
          1. 轮次开始
          2. 压缩管道 (ContextManager)
          3. LLM 调用 (流式)
          4. 处理 tool_use:
             a. pre_action_check (SafetyGuardLoop)
             b. 工具执行
             c. post_action_audit (SafetyGuardLoop)
             d. CONTINUE-SITE-7: 正常工具执行完成
          5. 处理纯文本: Stop Hook 检查
          6. 双层循环: 根据 loop_config.type 选择 react/plan-execute

        错误恢复 (8 个 Continue 站点，分类见 references/08-core-concepts.md 的 ErrorKind):
          - PromptTooLong → reactive_compact / aggressive_snip          [retryable]
          - MaxOutputTokens → 追加 continue prompt                      [retryable]
          - ModelUnavailable → fallback / backoff                       [degrade]
          - ContextTooLong → emergency_snip                             [degrade]
          - ImageTooLarge → 移除问题媒体                                 [degrade]
          - RetriableAPIError → 指数退避重试（有上限！）                  [retryable]
          - IrrecoverableError → ERROR 状态终止                          [fatal]
          - VerificationFailure (v4 新增) → 把结构化失败输出（文件路径 +
            行号 + 错误码）作为 sensor 注入下一轮，**不要**用自然语言说"失败了";
            连续 3 次同一错误 → 升级为 replan 或人工介入

        每个错误路径都必须声明：ErrorKind + 最大重试次数 + 是否幂等。
        """
        raise NotImplementedError("AI: 按本方法的文档字符串与 references/04-phase-agent-loop.md 实现永不退出的主循环")

    async def _execute_tools(self, tool_calls: List[Any]) -> List[Dict[str, Any]]:
        """工具分区执行: 只读并发, 写入串行"""
        raise NotImplementedError("AI: 按 references/03-phase-tools.md 实现：只读工具并发、写入工具串行，执行前后分别调用 SafetyGuardLoop")

    def _handle_error(self, error: Exception, turn: int) -> str:
        """8种错误恢复策略"""
        raise NotImplementedError("AI: 按 references/08-core-concepts.md 的 ErrorKind 与 references/04-phase-agent-loop.md 的 8 个 Continue 站点实现恢复策略，返回停止原因")

    def _backoff_delay(self) -> float:
        """指数退避: min(2^consecutive_errors, 60.0) 秒"""
        raise NotImplementedError("AI: 实现 min(2 ** consecutive_errors, 60.0) 秒的指数退避，并保证重试次数有上限")

    def _emit_turn_end(self, turn_start: float) -> AgentEvent:
        """发出轮次结束事件"""
        raise NotImplementedError("AI: 构造并返回 TurnEndEvent（含本轮耗时）")

    def reset(self) -> None:
        """重置 Agent 状态"""
        raise NotImplementedError("AI: 重置 AgentRunState；has_attempted_reactive_compact 的重置规则以 references/04-phase-agent-loop.md 为准")


# ═══════════════════════════════════════════════════════════
# AI 构建指引: 关键陷阱
# ═══════════════════════════════════════════════════════════

"""
⚠ 实现时必须注意的陷阱:

1. 真正的事件循环:
   使用 while True, 不要在一次工具调用后直接返回。
   处理 tool_use 后应把结果追加到 messages 并 continue 循环。

2. 工具分区执行:
   只读工具 (如 read_file, grep) 可并发执行,
   写入工具 (如 write_file, bash) 必须串行执行。

3. has_attempted_reactive_compact 不重置:
   该标志是跨轮次的持久保护, 不要在 while 循环顶部重置。

4. 状态整体替换:
   使用 self.state.messages = [*self.state.messages, new_msg]
   而非 self.state.messages.append(new_msg)

5. 安全护栏:
   pre_action_check 返回 BLOCK 后, 注入拒绝原因让 Agent 尝试替代方案,
   而非直接终止。

6. 声明式配置:
   根据 loop_config.type 选择循环策略 (react / plan-execute),
   不要在代码中硬编码。
"""
