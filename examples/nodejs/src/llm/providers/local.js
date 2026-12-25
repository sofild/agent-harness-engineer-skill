/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: llm.providers.local
 * 说明: 本地模型客户端骨架，兼容 OpenAI 接口（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

const { LLMClient } = require('../client');

class LocalClient extends LLMClient {
  /**
   * @param {object} config - baseUrl / model / maxTokens / temperature（OpenAI 兼容的本地服务）
   */
  constructor(config) {
    super(config);
    this.baseUrl = config.baseUrl || 'http://localhost:11434';
  }

  /**
   * @param {import('../client').Message[]} messages
   * @param {object[]} tools
   * @returns {Promise<import('../client').LLMResponse>}
   */
  async chat(messages, tools) {
    throw new Error("AI: 按 references/02-phase-llm.md 调用本地服务的 /v1/chat/completions，转换为统一的 LLMResponse；设置超时并处理连接失败。");
  }

  /**
   * @returns {boolean}
   */
  validateConfig() {
    throw new Error("AI: 校验 baseUrl 是否可用。");
  }
}

module.exports = { LocalClient };
