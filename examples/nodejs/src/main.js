/**
 * ============================================
 * 类型: 教学参考（骨架）
 * 模块: main
 * 说明: Agent 入口文件骨架（方法体为 AI 构建提示，禁止直接复制）
 * ============================================
 */

/**
 * 加载配置。
 * @returns {object}
 */
function loadConfig() {
    throw new Error("AI: 从环境变量和 config/settings.yaml 加载配置；API 密钥只从环境变量读取。");
}

/**
 * 入口：解析参数 → 加载配置 → 创建 Agent → 进入交互循环。
 * @returns {Promise<void>}
 */
async function main() {
    throw new Error("AI: 用 loadConfig() 的结果创建 AgentCore 并启动交互循环；结构参考 examples/python/src/main.py。");
}

if (require.main === module) {
    main().catch(console.error);
}
