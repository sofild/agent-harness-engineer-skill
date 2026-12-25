/**
 * 测试 Agent 核心功能（骨架：用例体为 AI 构建提示）
 */

const { AgentCore } = require('../src/agent/core');

describe('AgentCore', () => {
  let agent;

  beforeEach(() => {
    throw new Error("AI: 构造 AgentCore，并把 llmClient 替换为不发起真实请求的 mock 客户端。");
  });

  test('should run agent', async () => {
    throw new Error("AI: 用 mock LLM 客户端驱动 agent.run()，断言流式输出与工具调用结果；断言思路参考 references/15-evaluation.md 的轨迹断言。");
  });

  test('should reset agent state', () => {
    throw new Error("AI: 断言 reset() 之后 messages 为空、turnCount 归零。");
  });
});
