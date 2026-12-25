"""
入口文件
规模: Professional
预期行数: ~80行

## ⚠ AI构建提示
根据用户需求实现以下内容:
1. 参数解析 (argparse: --config, --agent, --interactive)
2. 从 YAML 加载配置 (读取 config/settings.yaml)
3. 加载环境变量
4. 创建 AgentCore 实例并注入依赖 (LLM客户端、工具注册表、权限管理器)
5. 交互模式 vs 单次模式

⚠ 使用 argparse 处理命令行参数
⚠ 不要硬编码供应商, 使用工厂函数
"""

import argparse


def parse_args() -> argparse.Namespace:
    """解析命令行参数"""
    raise NotImplementedError("AI: 用 argparse 定义 --config, --agent, --interactive 三个参数")


def main() -> None:
    """主入口"""
    raise NotImplementedError("AI: 依次完成：解析参数 → 读取 config/settings.yaml → 加载环境变量 → 用工厂创建 LLM 客户端并注入依赖创建 AgentCore → 按参数进入交互模式或单次模式")


if __name__ == "__main__":
    main()
