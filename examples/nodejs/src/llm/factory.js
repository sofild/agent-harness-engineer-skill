/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: llm.factory
 * 说明: LLM 客户端工厂函数骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

/**
 * 按配置创建 LLM 客户端。
 * @param {object} config - 含 provider 字段（anthropic / openai / azure / local）
 * @returns {import('./client').LLMClient}
 */
function createLLMClient(config) {
  throw new Error("AI: 按 references/02-phase-llm.md 实现 provider 到客户端类的映射（anthropic / openai / azure / local），未知供应商时抛出明确错误；强弱模型路由另见同一文档的 ModelRouter。");
}

module.exports = { createLLMClient };
