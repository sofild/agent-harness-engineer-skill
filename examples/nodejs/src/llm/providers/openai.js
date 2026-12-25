/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: llm.providers.openai
 * 说明: OpenAI 客户端骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

const { LLMClient } = require('../client');

class OpenAIClient extends LLMClient {
  /**
   * @param {object} config - apiKey / baseUrl / model / maxTokens / temperature（Azure 也使用此客户端）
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
    throw new Error("AI: 按 references/02-phase-llm.md 调用 Chat Completions 接口，把 message.content 与 tool_calls（arguments 需 JSON 解析）转换为统一的 LLMResponse（含 usage）。");
  }

  /**
   * @returns {boolean}
   */
  validateConfig() {
    throw new Error("AI: 校验 apiKey 与 model 是否齐全。");
  }
}

module.exports = { OpenAIClient };
