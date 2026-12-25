/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: tools.registry
 * 说明: 工具注册表骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

class ToolRegistry {
  constructor() {
    this.tools = new Map();
  }

  /**
   * 注册一个工具。
   * @param {string} name
   * @param {string} description
   * @param {object} inputSchema - JSON Schema
   * @param {(input: object) => any} handler
   * @param {boolean} isConcurrencySafe - 只读工具可并发执行
   * @returns {void}
   */
  register(name, description, inputSchema, handler, isConcurrencySafe = false) {
    throw new Error("AI: 按 references/03-phase-tools.md 登记工具并校验 JSON Schema；注册顺序保持稳定，以维持提示缓存前缀。");
  }

  /**
   * 返回提供给模型的工具定义列表。
   * @returns {object[]}
   */
  getDefinitions() {
    throw new Error("AI: 把已注册工具转换为模型可用的定义（名称、描述、input_schema），顺序与注册顺序一致。");
  }

  /**
   * 执行工具。
   * @param {string} name
   * @param {object} inputData
   * @returns {any}
   */
  execute(name, inputData) {
    throw new Error("AI: 未知工具返回明确错误；执行前按 Schema 校验参数；失败按 references/08-core-concepts.md 的 ErrorKind 分类后抛出。");
  }

  /**
   * 列出已注册工具的名称。
   * @returns {string[]}
   */
  listTools() {
    throw new Error("AI: 返回已注册工具的名称列表。");
  }

  /**
   * 返回工具元信息。
   * @param {string} name
   * @returns {{name: string, description: string, isConcurrencySafe: boolean}}
   */
  getToolInfo(name) {
    throw new Error("AI: 返回工具元信息；未知工具抛出明确错误。");
  }
}

module.exports = { ToolRegistry };
