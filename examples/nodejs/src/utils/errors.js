/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: utils.errors
 * 说明: 错误类型定义（仅类型声明，不含处理逻辑）
 * 注意: 各错误与 ErrorKind 五类的对应关系及重试语义，
 *       以 references/08-core-concepts.md 为唯一事实源
 * ============================================
 */

class AgentError extends Error {
  constructor(message) {
    super(message);
    this.name = 'AgentError';
  }
}

class LLMError extends AgentError {
  constructor(message) {
    super(message);
    this.name = 'LLMError';
  }
}

class ToolError extends AgentError {
  constructor(message) {
    super(message);
    this.name = 'ToolError';
  }
}

class PermissionDeniedError extends AgentError {
  constructor(message) {
    super(message);
    this.name = 'PermissionDeniedError';
  }
}

class ContextOverflowError extends AgentError {
  constructor(message) {
    super(message);
    this.name = 'ContextOverflowError';
  }
}

class SessionNotFoundError extends AgentError {
  constructor(message) {
    super(message);
    this.name = 'SessionNotFoundError';
  }
}

module.exports = {
  AgentError,
  LLMError,
  ToolError,
  PermissionDeniedError,
  ContextOverflowError,
  SessionNotFoundError
};
