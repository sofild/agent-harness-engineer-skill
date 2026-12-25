"""
Agent 核心循环模块 (v4)
规模: Enterprise
预期行数: ~400行

v4 升级: 融合 2026 年 Loop Engineering 九大技术
- 技术1+7: 轻量图 + 声明式配置 (LoopConfig / LoopConfigEngine)
- 技术2: 双层循环 + 动态重规划 (DualLoopAgent / ExecutionPlan)
- 技术3: 流式事件总线 (AsyncEventBus / StreamingLoopEngine)
- 技术5: 耐久执行 (CheckpointManager / LoopRecovery)
- 技术6: DSPy 自优化 (OptimizableNode / LoopOptimizer) 预留接口
- 技术8: 可观测断点 (ObservableLoop / BreakpointManager / HotConfigSource)
- 技术9: 安全护栏子循环 (SafetyGuardLoop / SafetyVerdict)

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. AgentState dataclass - 扩展字段:
   - session_id, user_id, tenant_id (多租户)
   - execution_plan: Optional[ExecutionPlan] (v4: 双层循环状态)
   - loop_config: Optional[LoopConfig] (v4: 声明式配置)
   - checkpoint_id, last_checkpoint_at (v4: 耐久执行)
   - metrics: Dict (追踪指标)
   - span_context (分布式追踪)
2. AgentCore.__init__ - 注入所有企业依赖:
   - LLM 客户端 (支持主/备切换, 来自 Phase 2)
   - ToolRegistry (含 MCP adapter, 来自 Phase 3)
   - ContextManager (四级压缩管道, 来自 Phase 5)
   - SessionManager (Redis 后端)
   - SafetyGuardLoop (v4 新增: 技术9)
   - LoopConfig (v4 新增: 技术7)
   - CheckpointManager (v4 新增: 技术5)
   - BreakpointManager (v4 新增: 技术8)
   - HotConfigSource (v4 新增: 技术8)
   - OptimizableNode 注册表 (v4 新增: 技术6)
3. AgentCore.run() - 增强主循环 (AsyncGenerator[AgentEvent, None]):
   a. 保留 while True + 8 个 Continue 站点
   b. 前置检查: 暂停信号 → 热修改 → 动态断点 → 轮次上限 → 会话超时
   c. 耐久执行检查点 (每 N 步)
   d. 调用 LLM (流式, 双重超时: turn_level + session_level)
   e. 处理 tool_use:
      - 行动前安全检查 (safety_guard.pre_action_check)
      - 工具执行 (分区调度: 只读并发, 写入串行)
      - 行动后审计 (safety_guard.post_action_audit)
   f. 处理纯文本: Stop Hook 检查
   g. 8 个 Continue 站点错误恢复
4. 辅助方法:
   - _save_checkpoint() → 耐久执行检查点
   - _hot_config_changed() / _reload_loop_config() → 热修改
   - _check_breakpoint() / _wait_for_breakpoint_resolution() → 动态断点
   - _run_stop_hooks() → Stop Hook 决策
   - _backoff_delay() → 指数退避
   - _turn_timeout() → 单轮超时
   - _emit_turn_end() → 轮次结束事件

⚠ 与 Professional 版本的差异:
  - 分布式会话 (Redis) vs 本地文件
  - 双重超时 (turn_level + session_level) vs 单级超时
  - 完整五状态机 (含 PAUSED) vs 四状态
  - 流式事件总线 (AsyncEventBus) vs 基础流式
  - 多 Agent 拓扑支持 vs 无
  - 耐久执行 (Temporal.io 模式) vs 基础检查点
  - DSPy 自优化预留接口 vs 无
  - 热修改 + 动态断点 vs 无
  - 完整双层安全护栏 vs 简化版

⚠ 所有操作应有追踪埋点 (OpenTelemetry span)
⚠ 支持优雅中断 (SIGTERM) 和状态恢复 (从检查点)
⚠ 工具调用去重: tool_use_id 去重防止重试时重复执行副作用工具
⚠ 熔断器: 如果 same_error 连续出现 N 次, 主动 expire
⚠ WAL-before-yield: 事件先 fsync 再 yield
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, AsyncGenerator, Callable, Dict, List, Literal, Optional

from llm.client import LLMClient
from permissions.hooks import HookManager
from permissions.models import PermissionManager
from tools.registry import ToolRegistry
from tools.scheduler import ToolScheduler
from observability.metrics import Metrics
from observability.tracer import Tracer
from .context import ContextManager
from .memory import MemoryManager
from .session import RedisSessionManager


# ═══════════════════════════════════════════════════════════
# 状态机定义
# ═══════════════════════════════════════════════════════════

class AgentState(Enum):
    """Agent 状态枚举 (v4: 完整五状态机)"""
    IDLE = "idle"          # 会话尚未启动
    RUNNING = "running"    # 循环正在执行
    PAUSED = "paused"      # 被外部信号暂停 (v4: 企业级暂停/续跑/迁移)
    EXPIRED = "expired"    # 达到轮次上限或会话级超时
    ERROR = "error"        # 不可恢复异常


# ═══════════════════════════════════════════════════════════
# 事件类型 (v4: 扩展)
#
# 子类只用于区分事件类型；字段以 AgentEvent 为准。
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
class UserMessageEvent(AgentEvent):
    """用户消息"""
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
    """最终响应"""
    ...


@dataclass
class CompactionEvent(AgentEvent):
    """上下文压缩"""
    ...


@dataclass
class PlanGeneratedEvent(AgentEvent):
    """计划生成 (技术2)"""
    ...


@dataclass
class SafetyCheckEvent(AgentEvent):
    """安全检查结果 (技术9)"""
    ...


@dataclass
class CheckpointEvent(AgentEvent):
    """检查点保存 (技术5)"""
    ...


@dataclass
class BreakpointEvent(AgentEvent):
    """动态断点触发 (技术8)"""
    ...


@dataclass
class ConfigReloadEvent(AgentEvent):
    """热修改配置 (技术7)"""
    ...


# ═══════════════════════════════════════════════════════════
# v4 新增: 声明式配置 (技术7)
# ═══════════════════════════════════════════════════════════

@dataclass
class LoopNodeConfig:
    """循环节点配置 —— 轻量图拓扑的节点定义"""
    type: Literal["llm", "code", "condition", "parallel"]
    model: Optional[str] = None                     # llm 节点专用
    system_prompt: Optional[str] = None             # llm 节点专用
    temperature: Optional[float] = None
    handler: Optional[str] = None                   # code 节点专用 (import path)
    routes: Optional[Dict[str, str]] = None         # condition 节点专用
    next: Optional[str] = None                      # 默认下一节点
    parallel_nodes: Optional[List[str]] = None      # parallel 节点专用


@dataclass
class LoopConfig:
    """声明式循环配置 —— 完整描述一个循环策略"""
    type: Literal["react", "plan-execute", "maker-checker", "ralph", "debate"] = "react"
    entry: str = ""                                 # 入口节点名
    nodes: Dict[str, LoopNodeConfig] = field(default_factory=dict)
    max_iterations: int = 50
    stop_conditions: List[Dict[str, Any]] = field(default_factory=list)
    models: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    sub_agents: List[Dict[str, Any]] = field(default_factory=list)
    guardrails: Optional[Dict[str, Any]] = None
    persistence: Optional[Dict[str, Any]] = None
    checkpoint_interval: int = 5
    observability: Optional[Dict[str, Any]] = None
    human_in_the_loop: Optional[Dict[str, Any]] = None


class LoopConfigEngine:
    """根据 YAML 配置动态生成 Loop 运行时"""
    STRATEGIES: Dict[str, str] = {
        "react": "ReactLoop",
        "plan-execute": "PlanExecuteLoop",
        "maker-checker": "MakerCheckerLoop",
        "ralph": "RalphLoop",
        "debate": "DebateLoop",
    }

    @classmethod
    def from_yaml(cls, config_path: str) -> "BaseLoop":
        raise NotImplementedError("AI: 读取 YAML 生成 LoopConfig，并按 STRATEGIES 选择循环策略；未知策略名时抛出明确错误")

    @classmethod
    def from_dict(cls, config: Dict[str, Any]) -> "BaseLoop":
        raise NotImplementedError("AI: 校验 config 的节点拓扑（入口节点存在、路由指向的节点存在、无不可达节点），再按 STRATEGIES 生成运行时")


# ═══════════════════════════════════════════════════════════
# v4 新增: 双层循环架构 (技术2)
# ═══════════════════════════════════════════════════════════

@dataclass
class PlanStep:
    """执行计划中的单个步骤"""
    id: str
    description: str
    depends_on: List[str] = field(default_factory=list)
    status: str = "pending"  # pending | running | success | failed


@dataclass
class ExecutionPlan:
    """执行计划 —— 双层循环的 Outer Loop 产物"""
    steps: List[PlanStep] = field(default_factory=list)
    current_step_index: int = 0


class DualLoopAgent:
    """
    双层循环 Agent: Plan-and-Execute + Dynamic Re-plan
    - Outer loop: 生成计划 + 当执行失败时动态重规划
    - Inner loop: 逐步执行 + 将结果反馈给 Outer loop
    """

    def __init__(self) -> None:
        raise NotImplementedError("AI: 注入生成计划所需的 LLM 客户端与单步执行器")

    async def outer_loop(self, task: str) -> AsyncGenerator[AgentEvent, None]:
        raise NotImplementedError("AI: 生成 ExecutionPlan 并逐步入队；某一步失败时调用 _replan 决定是否重新规划")

    async def inner_loop(self, step: PlanStep) -> Dict[str, Any]:
        raise NotImplementedError("AI: 执行单个步骤，只把摘要返回给 Outer Loop，不传递原始工具输出")

    async def _replan(self, failed_step: PlanStep, error: str) -> bool:
        raise NotImplementedError("AI: 根据失败原因生成新计划；无法重规划时返回 False 并交给人工")


# ═══════════════════════════════════════════════════════════
# v4 新增: 安全护栏子循环 (技术9)
#
# ⚠ 权威定义在 references/06-phase-permissions.md，本处只保留接口骨架。
# ═══════════════════════════════════════════════════════════

class SafetyVerdict(Enum):
    """安全检查结果"""
    ALLOW = "allow"
    BLOCK = "block"
    REQUIRE_REPLAN = "require_replan"
    REDACT = "redact"


@dataclass
class SafetyRule:
    """安全规则定义"""
    name: str
    description: str
    severity: str = "high"  # critical | high | medium
    check_fn: Callable[..., Any] = field(default_factory=lambda: None)


class SafetyGuardLoop:
    """
    安全护栏子循环: 每个 Action 前后的双层安全检查
    - 行动前: 权限、预算、合规检查
    - 行动后: 敏感信息、输出审核
    """

    def __init__(self) -> None:
        raise NotImplementedError("AI: 初始化行动前规则列表、行动后规则列表与预算模型（references/06-phase-permissions.md）")

    def add_pre_rule(self, rule: SafetyRule) -> None:
        raise NotImplementedError("AI: 登记行动前规则")

    def add_post_rule(self, rule: SafetyRule) -> None:
        raise NotImplementedError("AI: 登记行动后规则")

    async def pre_action_check(self, action: Dict[str, Any], agent_state: Dict[str, Any]) -> SafetyVerdict:
        raise NotImplementedError("AI: 按 references/06-phase-permissions.md 依次执行行动前规则（权限、预算、合规）；任一规则超时或出错时按 BLOCK 处理")

    async def post_action_audit(self, action: Dict[str, Any], output: str) -> SafetyVerdict:
        raise NotImplementedError("AI: 执行行动后规则（敏感信息、输出审核），命中时按规则返回 BLOCK 或 REDACT")

    async def _alert(self, message: str, severity: str = "high") -> None:
        raise NotImplementedError("AI: 发送告警，不在此处做放行或拒绝的决策")

    async def _redact(self, output: str, rule_name: str) -> str:
        raise NotImplementedError("AI: 按规则脱敏输出中的敏感信息")


# ═══════════════════════════════════════════════════════════
# v4 新增: 耐久执行接口 (技术5)
#
# ⚠ WAL 事件 schema 与落盘策略以 references/13-long-running-session.md 为准。
# ═══════════════════════════════════════════════════════════

@dataclass
class DurableLoopState:
    """持久化的循环状态 —— 每一步都写入持久化存储"""
    task: str = ""
    current_step: int = 0
    max_steps: int = 20
    messages: List[Dict[str, Any]] = field(default_factory=list)
    step_results: List[Dict[str, Any]] = field(default_factory=list)
    checkpoint_id: Optional[str] = None


class CheckpointManager:
    """检查点管理器 —— 管理循环状态的持久化与恢复"""

    def __init__(self, backend: str = "file") -> None:
        raise NotImplementedError("AI: 按 backend 初始化持久化存储；不支持的 backend 抛出明确错误")

    async def save(self, state: DurableLoopState) -> str:
        raise NotImplementedError("AI: 先完成待写入的事件再保存检查点，返回 checkpoint_id")

    async def load(self, checkpoint_id: str) -> DurableLoopState:
        raise NotImplementedError("AI: 读取并反序列化检查点；不存在或损坏时抛出明确错误")

    async def list_checkpoints(self, task_id: str) -> List[str]:
        raise NotImplementedError("AI: 返回指定任务的检查点 ID 列表")

    async def cleanup(self, older_than: float) -> None:
        raise NotImplementedError("AI: 清理早于 older_than 的检查点")


class LoopRecovery:
    """循环崩溃恢复 —— 从检查点恢复执行"""

    @staticmethod
    async def recover(checkpoint_id: str, loop: "AgentCore") -> AsyncGenerator[AgentEvent, None]:
        raise NotImplementedError("AI: 从检查点恢复状态后继续执行 loop；已完成的工具调用不得重复执行")


# ═══════════════════════════════════════════════════════════
# v4 新增: 流式事件总线 (技术3)
# ═══════════════════════════════════════════════════════════

class AsyncEventBus:
    """异步事件总线 —— 解耦事件生产者和消费者"""

    def __init__(self) -> None:
        raise NotImplementedError("AI: 初始化频道到订阅者的映射")

    async def publish(self, channel: str, event: Dict[str, Any]) -> None:
        raise NotImplementedError("AI: 事件先落盘再分发给该频道的订阅者；慢速订阅者不得阻塞主循环")

    async def subscribe(self, channel: str, handler: Callable[[Dict[str, Any]], Any]) -> None:
        raise NotImplementedError("AI: 登记订阅者")


class StreamingLoopEngine:
    """
    流式循环引擎: LLM 流式输出 → 实时解析工具调用片段 → 立即异步执行
    """

    def __init__(self, event_bus: Optional[AsyncEventBus] = None) -> None:
        raise NotImplementedError("AI: 保存事件总线（可为空）并初始化工具调用片段的累积缓冲")

    async def run(self, task: str, max_iterations: int = 20) -> AsyncGenerator[Dict[str, Any], None]:
        raise NotImplementedError("AI: 消费 LLM 流式输出，解析出完整的工具调用后立即调度执行，同时向上游 yield 文本块")

    def _args_complete(self, tool_call: Dict[str, Any]) -> bool:
        raise NotImplementedError("AI: 判断工具调用的参数片段是否已完整")

    async def _dispatch_tool_async(self, tool_call: Dict[str, Any]) -> None:
        raise NotImplementedError("AI: 异步派发工具调用；工具必须先经过权限与安全护栏检查")

    async def _gather_tool_results(self) -> Dict[str, Any]:
        raise NotImplementedError("AI: 收集已完成的工具结果")


# ═══════════════════════════════════════════════════════════
# v4 新增: 可观测断点 (技术8)
# ═══════════════════════════════════════════════════════════

class BreakpointManager:
    """动态断点管理器 —— 运行时注入审批点"""

    async def inject(self, condition: str, action: str, reason: str) -> str:
        raise NotImplementedError("AI: 登记断点并返回 breakpoint_id")

    async def remove(self, breakpoint_id: str) -> None:
        raise NotImplementedError("AI: 移除断点")

    async def list_active(self) -> List[Dict[str, Any]]:
        raise NotImplementedError("AI: 返回当前生效的断点列表")


class HotConfigSource:
    """热修改配置源 —— 从配置中心实时拉取参数"""

    async def get(self) -> LoopConfig:
        raise NotImplementedError("AI: 拉取并校验最新配置；配置无效时返回上一份有效配置")

    async def watch(self, callback: Callable[[LoopConfig], Any]) -> None:
        raise NotImplementedError("AI: 监听配置变更并调用 callback")


class ObservableLoop:
    """
    可观测循环: 每个节点都被 tracing 追踪
    运维人员可以在管理面板看到实时状态并注入断点
    """

    def __init__(self, config: LoopConfig) -> None:
        raise NotImplementedError("AI: 保存循环配置并初始化追踪")

    async def run(self, task: str) -> AsyncGenerator[AgentEvent, None]:
        raise NotImplementedError("AI: 执行循环，每个节点开启一个 span，并在节点之间检查断点")

    async def _check_breakpoint(self, state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        raise NotImplementedError("AI: 判断当前状态是否命中断点，命中时返回断点信息")

    async def _request_human_approval(self, breakpoint: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError("AI: 等待人工审批结果；等待超时按拒绝处理")


# ═══════════════════════════════════════════════════════════
# v4 新增: DSPy 自优化接口 (技术6)
# ═══════════════════════════════════════════════════════════

class OptimizableNode:
    """可优化节点 —— 循环中可以被 DSPy 编译器优化的决策点"""

    def __init__(self, name: str, signature_class: type) -> None:
        raise NotImplementedError("AI: 保存节点名与 DSPy signature，并初始化训练样本列表")

    def record_result(self, input_data: Dict[str, Any], output: str, success: bool) -> None:
        raise NotImplementedError("AI: 记录一次输入输出及其成败")

    def get_training_examples(self) -> List[Any]:
        raise NotImplementedError("AI: 返回可用于编译的训练样本")


class LoopOptimizer:
    """循环优化器 —— 使用 DSPy 编译器优化循环内各节点"""

    def __init__(self) -> None:
        raise NotImplementedError("AI: 初始化待优化节点的注册表")

    def register_node(self, node: OptimizableNode) -> None:
        raise NotImplementedError("AI: 登记可优化节点")

    def optimize(self, metric: Callable[..., Any], trainset: List[Any]) -> "LoopOptimizer":
        raise NotImplementedError("AI: 用 DSPy 编译器按 metric 优化已登记的节点，返回自身")

    def export_optimized_config(self) -> LoopConfig:
        raise NotImplementedError("AI: 把优化结果导出为 LoopConfig")


# ═══════════════════════════════════════════════════════════
# AgentRunState — 企业增强版
# ═══════════════════════════════════════════════════════════

@dataclass
class AgentRunState:
    """Agent 运行时状态 — 企业增强版 (v4)"""
    status: AgentState = AgentState.IDLE

    # 消息历史 (不可变追加语义: 每次 continue 站点应整体替换)
    messages: List[Dict[str, Any]] = field(default_factory=list)

    # 轮次控制
    turn_number: int = 0
    max_turns: int = 50
    session_started_at: float = 0.0       # time.monotonic()
    session_timeout_seconds: float = 600.0

    # 恢复标志
    has_attempted_reactive_compact: bool = False
    pause_requested: bool = False
    resume_callback: Optional[Callable[[], None]] = None
    last_error_type: Optional[str] = None
    consecutive_errors: int = 0
    max_consecutive_errors: int = 3

    # v4 新增: 双层循环状态
    execution_plan: Optional[ExecutionPlan] = None
    loop_config: Optional[LoopConfig] = None

    # v4 新增: 耐久执行状态
    checkpoint_id: Optional[str] = None
    last_checkpoint_at: float = 0.0

    # v4 新增: 企业级字段
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    tenant_id: Optional[str] = None
    metrics: Dict[str, Any] = field(default_factory=dict)


# ═══════════════════════════════════════════════════════════
# AgentCore — 企业增强版主循环
# ═══════════════════════════════════════════════════════════

class AgentCore:
    """
    Agent 核心循环 — 企业版 (v4)

    架构约束:
      - 状态: 单一 AgentRunState 实例, 伪不可变 (continue 站点必须整体重新赋值)
      - 输出: AsyncGenerator[AgentEvent, None] — 每个中间状态作为一个事件 yield
      - 恢复: 8个 continue 站点覆盖所有已知失败模式
      - 日志: SessionEventLog 以 append-only JSONL 持久化, WAL-before-yield
      - 配置: 支持从 LoopConfig 声明式加载循环策略
      - 护栏: SafetyGuardLoop 包裹每个行动
      - 耐久: CheckpointManager 每 N 步存档
      - 可观测: ObservableLoop 支持动态断点和热修改
    """

    def __init__(
        self,
        llm_client: LLMClient,                 # Phase 2: 支持主/备切换
        tool_registry: ToolRegistry,           # Phase 3: 含 MCP adapter
        tool_scheduler: ToolScheduler,         # Phase 3: 分区调度
        context_manager: ContextManager,       # Phase 5: 四级压缩
        session_manager: RedisSessionManager,  # 会话管理 (Redis 后端)
        memory_manager: MemoryManager,         # 记忆管理
        permission_manager: PermissionManager, # 权限检查
        hook_manager: HookManager,             # Hook 系统
        safety_guard: SafetyGuardLoop,         # v4: 安全护栏
        loop_config: LoopConfig,               # v4: 声明式配置
        checkpoint_manager: CheckpointManager, # v4: 耐久执行
        breakpoint_manager: BreakpointManager, # v4: 动态断点
        hot_config: HotConfigSource,           # v4: 热修改
        event_bus: Optional[AsyncEventBus] = None,  # v4: 事件总线
        tracer: Optional[Tracer] = None,       # 可观测性
        metrics: Optional[Metrics] = None,     # 可观测性
    ) -> None:
        raise NotImplementedError("AI: 保存注入的依赖，初始化 AgentRunState，并登记 OptimizableNode")

    async def run(self, user_input: str) -> AsyncGenerator[AgentEvent, None]:
        """
        永不退出的 Agent 主循环 (v4 增强版)

        前置检查 (每轮):
          1. 暂停信号 → PAUSED 状态等待
          2. 热修改检查 → _reload_loop_config()
          3. 动态断点检查 → _check_breakpoint()
          4. 轮次上限检查 → EXPIRED
          5. 会话级超时检查 → EXPIRED

        主循环体:
          1. 轮次开始 → TurnStartEvent
          2. 耐久执行检查点 → _save_checkpoint() (每 N 步)
          3. 压缩管道 → ContextManager.compact()
          4. LLM 调用 (流式, 双重超时)
          5. 处理 tool_use:
             a. pre_action_check → SafetyGuardLoop
             b. 工具执行 (分区调度)
             c. post_action_audit → SafetyGuardLoop
             d. CONTINUE-SITE-7: 正常工具执行完成
          6. 处理纯文本: Stop Hook 检查

        错误恢复 (8 个 Continue 站点):
          - CONTINUE-SITE-1: ContextTooLong → emergency_snip
          - CONTINUE-SITE-2: PromptTooLong → reactive_compact / aggressive_snip
          - CONTINUE-SITE-3: MaxOutputTokens → 追加 continue prompt
          - CONTINUE-SITE-4: ModelUnavailable → fallback model / backoff
          - CONTINUE-SITE-5: StopHook → EXTRA_TURN
          - CONTINUE-SITE-6: ImageTooLarge → 移除问题媒体
          - CONTINUE-SITE-7: ToolExecution → 正常循环 (重置 consecutive_errors)
          - CONTINUE-SITE-8: VerificationFailure → 注入 Verifier 反馈重试 (连续 3 次失败升级 replan / human_required)
        """
        raise NotImplementedError("AI: 按本方法的文档字符串与 references/04-phase-agent-loop.md 实现永不退出的主循环；事件先落盘再 yield，工具调用按 tool_use_id 去重")

    def _emit_turn_end(self, turn_start: float) -> None:
        raise NotImplementedError("AI: 发出 TurnEndEvent 并记录本轮耗时指标")

    async def _wait_for_resume(self) -> None:
        raise NotImplementedError("AI: 状态置为 PAUSED 并等待恢复信号；支持 SIGTERM 优雅中断")

    async def _run_stop_hooks(self, response_text: str) -> "StopDecision":
        raise NotImplementedError("AI: 执行 Stop Hook 得到 StopDecision；Hook 只做逻辑判断，不做网络调用或文件 I/O，超时按未通过处理")

    def _backoff_delay(self) -> float:
        raise NotImplementedError("AI: 计算带 jitter 的指数退避延迟")

    def _turn_timeout(self) -> float:
        raise NotImplementedError("AI: 计算单轮超时，不得超过会话级超时的剩余时间")

    async def _save_checkpoint(self) -> None:
        raise NotImplementedError("AI: 按 references/13-long-running-session.md 保存检查点；落盘前先完成待写入的事件")

    def _hot_config_changed(self) -> bool:
        raise NotImplementedError("AI: 比较当前配置与热配置源的版本，判断是否发生变化")

    def _reload_loop_config(self) -> None:
        raise NotImplementedError("AI: 重新加载 LoopConfig 并发出 ConfigReloadEvent；新配置无效时沿用旧配置")

    async def _check_breakpoint(self) -> Optional[Dict[str, Any]]:
        raise NotImplementedError("AI: 判断当前状态是否命中动态断点，命中时发出 BreakpointEvent")

    async def _wait_for_breakpoint_resolution(self, breakpoint: Dict[str, Any]) -> None:
        raise NotImplementedError("AI: 等待人工审批；等待超时按拒绝处理")


# ═══════════════════════════════════════════════════════════
# AI 构建指引: 关键陷阱
# ═══════════════════════════════════════════════════════════

"""
⚠ 实现时必须注意的陷阱:

1. has_attempted_reactive_compact 不重置:
   该标志是跨轮次的持久保护, 仅在 aggressive_snip 成功后重置。
   不要在 while 循环顶部重置它。

2. Stop Hook 不执行重量操作:
   Hook 只做逻辑判断, 副作用留给下一轮。
   不能在 Hook 中执行网络调用、文件 I/O。

3. 流式块累积:
   同时累积和 yield, 避免丢失中间文本块。

4. 状态整体替换:
   使用 self.state.messages = [*self.state.messages, new_msg]
   而非 self.state.messages.append(new_msg)

5. 暂停信号检查:
   在长耗时操作之前/之后主动检查 self.state.pause_requested

6. 双层循环上下文污染:
   Inner Loop 只返回摘要给 Outer Loop, 不传递原始工具输出。

7. 安全护栏阻塞后重规划:
   pre_action_check 返回 BLOCK 后, 注入拒绝原因让 Agent 尝试替代方案,
   而非直接终止。

8. 声明式配置与代码逻辑一致:
   使用 LoopConfigEngine 生成策略对应的运行时,
   不要硬编码循环策略。
"""
