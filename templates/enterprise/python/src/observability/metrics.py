"""
指标收集模块
规模: Enterprise
预期行数: ~100行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. 使用 prometheus-client 库
2. Metrics 类暴露以下指标:
   - agent_requests_total (Counter) - 请求总数
   - agent_turn_duration_seconds (Histogram) - 每轮耗时
   - agent_tool_calls_total (Counter) - 工具调用总数
   - agent_errors_total (Counter) - 错误总数
   - agent_active_sessions (Gauge) - 活跃会话数
   - llm_tokens_total (Counter) - Token 消耗
   - llm_latency_seconds (Histogram) - LLM 延迟
3. 自定义标签: agent_name, provider, model, tool_name
4. setup_metrics(port) - 启动 Prometheus metrics HTTP server

⚠ 指标命名遵循 Prometheus 最佳实践
⚠ 使用合适的 Buckets 配置 Histogram
"""

from typing import Optional


class Metrics:
    """Prometheus 指标集合"""

    def __init__(self, app_name: str) -> None:
        raise NotImplementedError("AI: 按 references/14-observability.md 用 prometheus-client 创建文档字符串中列出的 Counter、Histogram、Gauge，标签包含 agent_name、provider、model、tool_name")

    def record_request(self, agent_name: str) -> None:
        raise NotImplementedError("AI: agent_requests_total 加 1，并更新 agent_active_sessions")

    def record_turn(self, duration: float) -> None:
        raise NotImplementedError("AI: 记录 agent_turn_duration_seconds")

    def record_tool_call(self, tool_name: str, success: bool) -> None:
        raise NotImplementedError("AI: 记录 agent_tool_calls_total，按 tool_name 与 success 打标签")

    def record_error(self, error_type: str, provider: Optional[str] = None) -> None:
        raise NotImplementedError("AI: 记录 agent_errors_total，按 error_type 打标签")

    def record_llm_usage(self, tokens: int, latency: float, model: str) -> None:
        raise NotImplementedError("AI: 记录 llm_tokens_total 与 llm_latency_seconds，按 model 打标签")


def setup_metrics(app_name: str, port: int) -> None:
    """启动 Prometheus metrics HTTP server"""
    raise NotImplementedError("AI: 在指定端口启动 prometheus_client 的 HTTP server")
