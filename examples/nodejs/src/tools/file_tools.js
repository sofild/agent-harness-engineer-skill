/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: tools.file_tools
 * 说明: 文件操作工具骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

class FileTools {
  constructor() {
    this.readFileSchema = {
      type: 'object',
      properties: {
        path: { type: 'string', description: '文件路径' },
        offset: { type: 'integer', description: '起始行号（1-based）', minimum: 1 },
        limit: { type: 'integer', description: '最大读取行数', minimum: 1, maximum: 2000 }
      },
      required: ['path']
    };

    this.writeFileSchema = {
      type: 'object',
      properties: {
        path: { type: 'string', description: '文件路径' },
        content: { type: 'string', description: '文件内容' }
      },
      required: ['path', 'content']
    };

    this.listFilesSchema = {
      type: 'object',
      properties: {
        path: { type: 'string', description: '目录路径' },
        recursive: { type: 'boolean', description: '是否递归' },
        pattern: { type: 'string', description: '文件匹配模式' }
      },
      required: ['path']
    };
  }

  /**
   * 读取文件的指定行范围。
   * @param {{path: string, offset?: number, limit?: number}} inputData
   * @returns {string}
   */
  readFile(inputData) {
    throw new Error("AI: 按 references/03-phase-tools.md 实现带 offset / limit 的文件读取；读取前必须通过路径白名单校验（references/06-phase-permissions.md），大文件做截断。");
  }

  /**
   * 写入文件。
   * @param {{path: string, content: string}} inputData
   * @returns {string}
   */
  writeFile(inputData) {
    throw new Error("AI: 实现写入前的路径白名单校验与写入后审计；优先使用可逆的编辑方式而不是整文件覆盖（references/06-phase-permissions.md）。");
  }

  /**
   * 列出目录内容。
   * @param {{path: string, recursive?: boolean, pattern?: string}} inputData
   * @returns {string[]}
   */
  listFiles(inputData) {
    throw new Error("AI: 实现目录列表与可选的递归遍历；先做路径白名单校验，并限制返回条数，避免把大目录灌进上下文。");
  }
}

module.exports = { FileTools };
