/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: permissions.sandbox
 * 说明: 沙箱管理骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

class SandboxManager {
  /**
   * @param {object} config - enabled / allowedDirectories / deniedPatterns
   */
  constructor(config = {}) {
    this.enabled = config.enabled !== false;
    this.allowedDirectories = config.allowedDirectories || ['workspace/'];
    this.deniedPatterns = config.deniedPatterns || [];
  }

  /**
   * 校验路径是否在允许范围内。
   * @param {string} filePath
   * @returns {boolean}
   */
  validatePath(filePath) {
    throw new Error("AI: 按 references/06-phase-permissions.md 与 references/12-sandbox-advanced.md 实现路径白名单：先解析真实路径（含符号链接），再判断是否位于允许目录之内；不要用字符串前缀判断，同前缀的兄弟目录会绕过。");
  }

  /**
   * 校验命令是否包含危险模式。
   * @param {string} command
   * @returns {boolean}
   */
  validateCommand(command) {
    throw new Error("AI: 按 references/06-phase-permissions.md 的硬编码拒绝清单实现；沙箱未启用时的行为须与该文档的保守默认一致。");
  }
}

module.exports = { SandboxManager };
