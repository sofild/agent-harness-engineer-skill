/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: tools.network_tools
 * 说明: 网络请求工具骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

class NetworkTools {
  constructor() {
    this.webFetchSchema = {
      type: 'object',
      properties: {
        url: { type: 'string', description: '网页URL' },
        selector: { type: 'string', description: 'CSS选择器（可选）' }
      },
      required: ['url']
    };

    this.httpRequestSchema = {
      type: 'object',
      properties: {
        url: { type: 'string', description: '请求URL' },
        method: { type: 'string', description: 'HTTP方法', enum: ['GET', 'POST', 'PUT', 'DELETE'] },
        headers: { type: 'object', description: '请求头' },
        body: { type: 'string', description: '请求体' }
      },
      required: ['url', 'method']
    };
  }

  /**
   * 抓取网页内容。
   * @param {{url: string, selector?: string}} inputData
   * @returns {Promise<string>}
   */
  async webFetch(inputData) {
    throw new Error("AI: 按 references/03-phase-tools.md 与 references/12-sandbox-advanced.md 实现网页抓取：只允许访问白名单域名，设置超时与响应大小上限，并对返回内容做截断。");
  }

  /**
   * 发送 HTTP 请求。
   * @param {{url: string, method: 'GET'|'POST'|'PUT'|'DELETE', headers?: object, body?: string}} inputData
   * @returns {Promise<{status: number, headers: object, body: any}>}
   */
  async httpRequest(inputData) {
    throw new Error("AI: 实现带域名白名单、超时与大小限制的 HTTP 请求；失败时按 references/08-core-concepts.md 的 ErrorKind 分类返回。");
  }
}

module.exports = { NetworkTools };
