"""
会话管理模块
规模: Professional
预期行数: ~100行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. Session dataclass - session_id, created_at, messages, metadata
2. SessionManager 类
3. create_session() - 生成 UUID, 初始化会话
4. add_message() - 添加消息到会话
5. get_history() - 获取格式化历史
6. save() / load() - JSON 序列化到磁盘 (可选)
7. list_sessions() - 列出所有会话

⚠ 会话文件存储在用户目录下 (如 ~/.agent/sessions/)
⚠ 使用 uuid4 生成 session_id
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List


@dataclass
class Session:
    """会话"""
    session_id: str
    created_at: datetime
    messages: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class SessionManager:
    """会话管理器"""

    def create_session(self) -> Session:
        raise NotImplementedError("AI: 用 uuid4 生成 session_id 并初始化会话")

    def add_message(self, session: Session, role: str, content: str) -> None:
        raise NotImplementedError("AI: 把消息追加到 session.messages；需要落盘时，事件 schema 以 references/13-long-running-session.md 为准")

    def get_history(self, session: Session, limit: int = 50) -> List[Dict[str, Any]]:
        raise NotImplementedError("AI: 返回最近 limit 条格式化历史")

    def save(self, session: Session) -> None:
        raise NotImplementedError("AI: 把会话 JSON 序列化到用户目录下的会话文件（如 ~/.agent/sessions/）")

    def load(self, session_id: str) -> Session:
        raise NotImplementedError("AI: 按 session_id 读取并反序列化会话")

    def list_sessions(self) -> List[Dict[str, Any]]:
        raise NotImplementedError("AI: 列出所有已保存会话的摘要")
