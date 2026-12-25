/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: permissions.models
 * 说明: 权限模型骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

class PermissionManager {
  /**
   * @param {object} config - mode 与初始规则列表
   */
  constructor(config = {}) {
    this.mode = config.mode || 'ask';
    this.rules = config.rules || [];
  }

  /**
   * 检查一次工具调用是否允许。
   * @param {string} toolName
   * @param {object} toolInput
   * @returns {{decision: 'allow'|'deny'|'ask_user', reason: string}}
   */
  checkPermission(toolName, toolInput) {
    throw new Error("AI: 按 references/06-phase-permissions.md 实现：规则层级 1-7 逐级匹配且不短路，返回 allow / deny / ask_user 及原因；默认对可能改动系统的操作请求确认。");
  }

  /**
   * 追加一条规则。
   * @param {string} pattern
   * @param {'allow'|'deny'|'ask'} action
   * @param {string} level
   * @returns {void}
   */
  addRule(pattern, action, level = 'read') {
    throw new Error("AI: 以追加方式登记规则并写审计日志；运行时不得放宽已有的 deny 规则（references/06-phase-permissions.md）。");
  }
}

module.exports = { PermissionManager };
