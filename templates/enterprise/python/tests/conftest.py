"""
测试配置和共享 Fixtures
规模: Enterprise
预期行数: ~60行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. 共享 fixtures: mock_llm_client, mock_redis, mock_db_session, sample_config
2. 异步测试配置 (pytest-asyncio)
3. 测试数据库初始化/清理
4. 测试 Redis 初始化/清理

⚠ 使用 fixture 作用域管理资源生命周期
⚠ 不要使用真实的数据库/Redis, 使用 fakeredis 和内存数据库
"""

import pytest
from typing import Any, AsyncGenerator, Dict


@pytest.fixture
def sample_config() -> Dict[str, Any]:
    raise NotImplementedError("AI: 返回一份最小的 Agent 配置字典")


@pytest.fixture
async def mock_llm_client() -> AsyncGenerator[Any, None]:
    raise NotImplementedError("AI: 返回 LLMClient 的测试替身，响应序列可脚本化配置，不发起真实 API 调用")


@pytest.fixture
async def mock_redis() -> AsyncGenerator[Any, None]:
    raise NotImplementedError("AI: 用 fakeredis 提供测试用 Redis，并在结束时清理")


@pytest.fixture
async def mock_db_session() -> AsyncGenerator[Any, None]:
    raise NotImplementedError("AI: 用内存数据库提供测试用数据库会话，并在结束时清理")


@pytest.fixture
def mock_tool_registry() -> Any:
    raise NotImplementedError("AI: 返回同时包含只读工具与写入工具的 ToolRegistry 测试替身")
