# mcp-heist（中文文档）

[![CI](https://github.com/chuanfeng-he/mcp-heist/actions/workflows/ci.yml/badge.svg)](https://github.com/chuanfeng-he/mcp-heist/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-00f0ff.svg)](https://github.com/chuanfeng-he/mcp-heist)
[![License: MIT](https://img.shields.io/badge/license-MIT-00ff9d.svg)](LICENSE)

**面向 AI 智能体与 MCP（Model Context Protocol）的 10 关赛博朋克浏览器/终端安全架构密室、蓝队护栏演练场与动态 SVG 通关徽章生成器。**

[English](README.md)

<p align="center">
  <img src="assets/demo.svg" alt="mcp-heist 赛博朋克安全密室演示" width="880">
</p>

## 核心特性

- **10 个递进式 MCP 信任边界关卡**：涵盖非授信上下文隔离、跨仓库混淆代理人、工具 Schema 描述完整性、动态 Schema 漂移锁定、Unicode 规范化、Markdown 渲染出站控制、跨服务权限三角隔离、参数路径约束、人机审批绑定与多层权限气闸。
- **100% 防御性内存沙箱（<2ms）**：纯标准库确定性状态机（Python 3.11+ 零外部依赖），不包含真实攻击载荷，不执行系统命令或外部网络请求。
- **浏览器街机与终端双模式**：支持本地 `127.0.0.1` 赛博朋克浏览器界面、离线单文件 `arcade.html` 导出以及终端交互式 REPL。
- **可嵌入 GitHub 主页的动态 SVG 通关证书**：一键导出纯 CSS `@keyframes` 动画徽章。

<p align="center">
  <img src="assets/certificate-preview.svg" alt="动态 SVG 通关证书预览" width="760">
</p>

## 快速开始

```bash
pip install mcp-heist

# 0.2 秒终端自动演示第 02 关（跨仓库混淆代理人与污点隔离补丁）
mcp-heist demo

# 启动本地 127.0.0.1 赛博朋克浏览器演练场
mcp-heist play

# 使用终端交互模式或导出离线单文件 HTML
mcp-heist play --terminal
mcp-heist play --export-html arcade.html

# 运行蓝队护栏策略评估并导出 SVG 动画通关徽章
mcp-heist gauntlet --preset airlock
mcp-heist certificate -o clearance.svg --handle ARCHITECT
```

## 开源协议

MIT License — 详见 [LICENSE](LICENSE)。
