/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: llm.providers.anthropic
 * 说明: Anthropic 客户端骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

const { LLMClient } = require('../client');

class AnthropicClient extends LLMClient {
  /**
   * @param {object} config - apiKey / baseUrl / model / maxTokens / temperature
   */
  constructor(config) {
    super(config);
    this.client = null; // AI: 在此创建 SDK 客户端，apiKey 只来自环境变量
  }

  /**
   * @param {import('../client').Message[]} messages
   * @param {object[]} tools
   * @returns {Promise<import('../client').LLMResponse>}
   */
  async chat(messages, tools) {
    throw new Error("AI: 按 references/02-phase-llm.md 调用 Anthropic Messages API，把文本块与 tool_use 块转换为统一的 LLMResponse（含 usage）。");
  }

  /**
   * @returns {boolean}
   */
  validateConfig() {
    throw new Error("AI: 校验 apiKey 与 model 是否齐全。");
  }
}

module.exports = { AnthropicClient };
