# SECURITY

## 报告边界

本仓库是 agent skill 源仓库，不运行网络服务，不存储用户秘密。请不要在 issue、PR、日志或文档中提交 token、私钥、凭据、真实 `.env` 内容或本机敏感路径。

如发现安全问题，请先私下联系仓库维护者；在公开修复前不要公开披露可利用细节。

## 秘密处理原则

- `agency_agents.py` 只解析上游 Markdown，不执行上游脚本。
- 安装脚本和测试不得写真实用户技能库，除非用户显式执行安装命令。
- GitHub API token 只在获授权的本地进程内存中使用，不输出、不提交、不写入 remote URL。
- secrets scan 是本地验证和 CI 质量门禁的一部分。
