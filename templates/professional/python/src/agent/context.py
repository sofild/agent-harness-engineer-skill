"""
上下文管理模块
规模: Professional
预期行数: ~80行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. ContextManager 类
2. build_context() - 构建发送给 LLM 的完整上下文:
   - 系统提示词 (来自 config)
   - 历史消息 (最近 N 条, 按 token 预算截断)
   - 当前用户输入
3. estimate_tokens() - 简单 token 估算 (字符数/4)
4. truncate_history() - 按 token 预算截断历史

⚠ 不导入 tiktoken, 使用字符估算
⚠ 需要管理 token 预算避免超出上下文窗口
"""

from typing import Any, Dict, List


class ContextManager:
    """上下文管理器（Professional 简化版）"""

    def __init__(self, system_prompt: str, max_context_tokens: int = 100000) -> None:
        raise NotImplementedError("AI: 保存系统提示词与 token 预算；完整的压缩管道见 references/05-phase-context.md")

    def build_context(self, messages: List[Dict[str, Any]], user_input: str) -> List[Dict[str, Any]]:
        raise NotImplementedError("AI: 依次拼接系统提示词、按预算截断后的历史消息和当前用户输入")

    def estimate_tokens(self, text: str) -> int:
        raise NotImplementedError("AI: 用字符数 / 4 估算 token，不引入 tiktoken")

    def truncate_history(self, messages: List[Dict[str, Any]], max_tokens: int) -> List[Dict[str, Any]]:
        raise NotImplementedError("AI: 从最新消息向前累加 token 估算值，超出预算时截断")
