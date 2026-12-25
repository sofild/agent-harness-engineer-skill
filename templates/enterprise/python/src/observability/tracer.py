"""
分布式追踪模块
规模: Enterprise
预期行数: ~100行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. 使用 OpenTelemetry 进行分布式追踪
2. Tracer 类:
   - start_span(name, attributes) - 创建 span
   - 自动传播 span context (跨服务)
   - 与 HTTP 请求集成 (FastAPI middleware)
3. setup_tracing() - 初始化 OTLP exporter
4. 关键 trace points:
   - Agent 整个运行周期
   - LLM 调用
   - 工具执行
   - 数据库查询

⚠ 支持多种 exporter: Jaeger, Zipkin, OTLP
⚠ 生产环境可以使用采样策略减少开销
"""

from contextlib import contextmanager
from typing import Any, Dict, Iterator, Optional


class Tracer:
    """分布式追踪器"""

    def __init__(self, service_name: str) -> None:
        raise NotImplementedError("AI: 按 references/14-observability.md 用 OpenTelemetry 初始化 TracerProvider，并记录 service_name")

    @contextmanager
    def span(self, name: str, attributes: Optional[Dict[str, Any]] = None) -> Iterator[Any]:
        raise NotImplementedError("AI: 实现为生成器：创建 span、写入 attributes、自动传播 span context，退出时结束 span，异常时记录到 span")


def setup_tracing(service_name: str, endpoint: str) -> None:
    """初始化追踪"""
    raise NotImplementedError("AI: 配置 OTLP exporter（也支持 Jaeger、Zipkin），生产环境启用采样策略")
