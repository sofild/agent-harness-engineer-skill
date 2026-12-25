/**
 * Pre-tool-use Hook示例
 * 
 * 在工具执行前运行，可用于：
 * - 权限检查
 * - 参数验证
 * - 审计日志
 * - 动态审批
 */

function preToolUse(toolName, toolInput) {
    throw new Error("AI: 实现工具执行前 Hook。按 references/06-phase-permissions.md 做权限检查与参数校验，并写审计日志；Hook 超时或异常一律按拒绝处理。");
}

module.exports = { preToolUse };
