# CI/CD

## 1. 政策

- 本仓库需要 GitHub Actions quality workflow。
- CI 至少检查：Python 编译、Markdown 链接、模板、secrets、skill contract、版本/tag 一致性、单元测试、安装脚本语法、commit message 和 diff whitespace。
- 初始纯 docs main 提交时 workflow 尚未存在；不得宣称 CI 已配置或通过。
- CI 实际结果以 GitHub Actions 平台为准；本文和 workflow 不复制运行结果，时间点快照只可写 [PROJECT_STATUS](PROJECT_STATUS.md)。

## 2. 触发边界

目标 workflow：

| 触发 | 用途 |
|---|---|
| push 到 `main` | 主干质量核验 |
| push 到 `feat/**` | 开发分支推送后的早期质量反馈 |
| push 到 `v*` tag | release tag 与 `VERSION` 一致性验证；不代表自动发布 |
| pull_request 目标 `main` | 合并前质量门禁 |
| workflow_dispatch | 人工重跑/诊断 |

push 与 PR 可能同时触发同一分支检查；这是为了兼顾早期反馈和合并门禁，concurrency 仅按同一 ref 取消重复中的旧运行。

## 3. checkout 例外

GitHub Actions `actions/checkout` 本质上是 Git fetch。用户要求本项目按 ai- 系列仓库的 CI/PR 设置执行，因此批准范围记录为：**仅限 GitHub-hosted runner 内使用平台 token 进行只读 checkout/fetch**。该例外不改变本地/agent 的 SSH-first Git transport，也不授权 HTTP(S) push/pull。

## 4. 分支保护

main 保护政策：

1. 禁止直接 push。
2. 要求 PR。
3. 要求 quality workflow 相关检查通过（在 workflow 存在且 check name 确认后配置/核验）。
4. 禁止 force push 和删除 main（如平台规则支持）。

远端实际配置不是仓库内容能证明的事实；配置后必须将核验时间、方式和结果写入 [PROJECT_STATUS](PROJECT_STATUS.md)。

## 5. CD/发布

本仓库有版本/tag 一致性检查，但没有自动发布、自动 release、自动 tag、部署或分发流水线。`v*` tag 触发仅用于验证 tag 与 `VERSION` 一致；创建 tag/release 仍需用户当次明确授权。版本规则见 [VERSIONING](VERSIONING.md)。
