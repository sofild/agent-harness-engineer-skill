/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: llm.client
 * 说明: LLM 客户端抽象接口骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

class LLMClient {
  /**
   * @param {object} config - provider / model / maxTokens / temperature
   */
  constructor(config) {
    this.config = config;
    this.model = config.model;
    this.maxTokens = config.maxTokens || 4096;
    this.temperature = config.temperature || 0.7;
  }

  /**
   * 发送一次对话请求。
   * @param {Message[]} messages
   * @param {object[]} tools - 工具定义（JSON Schema）
   * @returns {Promise<LLMResponse>}
   */
  async chat(messages, tools) {
    throw new Error("AI: 按 references/02-phase-llm.md 实现供应商无关的对话调用，返回统一的 LLMResponse；流式输出另用 Async Generator。");
  }

  /**
   * 校验配置是否完整。
   * @returns {boolean}
   */
  validateConfig() {
    throw new Error("AI: 校验必填项（如 apiKey、model）；密钥只从环境变量读取，不写入日志。");
  }
}

class Message {
  /**
   * @param {'system'|'user'|'assistant'|'tool'} role
   * @param {string} content
   */
  constructor(role, content) {
    this.role = role;
    this.content = content;
  }
}

class ToolCall {
  /**
   * @param {string} id
   * @param {string} name
   * @param {object} args - 工具参数（属性名保留为 arguments）
   */
  constructor(id, name, args) {
    this.id = id;
    this.name = name;
    this.arguments = args;
  }
}

class LLMResponse {
  /**
   * @param {string} content
   * @param {ToolCall[]} toolCalls
   * @param {{promptTokens: number, completionTokens: number}} usage
   * @param {string} model
   */
  constructor(content, toolCalls = [], usage = {}, model = '') {
    this.content = content;
    this.toolCalls = toolCalls;
    this.usage = usage;
    this.model = model;
  }
}

module.exports = { LLMClient, Message, ToolCall, LLMResponse };
