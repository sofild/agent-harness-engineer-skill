/**
 * Post-tool-use Hook示例
 * 
 * 在工具执行后运行，可用于：
 * - 结果审计
 * - 数据收集
 * - 副作用处理
 * - 通知发送
 */

function postToolUse(toolName, toolInput, toolOutput) {
    throw new Error("AI: 实现工具执行后 Hook。按 references/06-phase-permissions.md 做结果审计（敏感信息扫描、预算更新），并处理副作用与通知；Hook 超时或异常一律按拒绝处理。");
}

module.exports = { postToolUse };
