/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: agent.core
 * 说明: Agent 核心循环骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

const { createLLMClient } = require('../llm/factory');
const { ToolRegistry } = require('../tools/registry');

class AgentCore {
  /**
   * @param {object} llmConfig - provider / model / maxTokens / temperature
   */
  constructor(llmConfig) {
    this.llmClient = createLLMClient(llmConfig);
    this.model = llmConfig.model || 'default';
    this.tools = new ToolRegistry();
    this.state = {
      messages: [],
      turnCount: 0,
      maxTurns: 50,
      stopped: false
    };
  }

  /**
   * 注册默认工具。
   * @returns {void}
   */
  _registerDefaultTools() {
    throw new Error("AI: 按 references/03-phase-tools.md 注册少而精的工具（文件读写、目录列表、网络），每个工具带 JSON Schema 与只读/写入标记；不要照搬任何现成的工具清单。");
  }

  /**
   * Agent 主循环，逐事件流式输出。
   * @param {string} userInput
   * @returns {AsyncGenerator<object>}
   */
  async *run(userInput) {
    throw new Error("AI: 按 references/04-phase-agent-loop.md 实现永不退出的主循环：8 个 Continue 站点、轮次上限与会话超时检查、工具执行前后的安全护栏（references/06-phase-permissions.md）。");
  }

  /**
   * 重置运行状态。
   * @returns {void}
   */
  reset() {
    throw new Error("AI: 重置 messages / turnCount / stopped；如已接入会话持久化，按 references/13-long-running-session.md 处理。");
  }
}

module.exports = { AgentCore };
