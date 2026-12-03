# DEVELOPMENT

## 1. 环境原则

本仓库开发必须使用 `uv` 管理虚拟环境，避免把开发依赖安装到真实生成环境的全局 Python。

推荐入口：

```powershell
uv venv
uv sync
uv run python tools/verify.py
```

如果只需要运行标准库脚本，仍优先使用：

```powershell
uv run python <script>
```

## 2. 常用命令

初始纯文档基线尚未包含 Python 实现；以下命令是开发分支的目标命令，实际可用性以文件存在和 PROJECT_STATUS 验证快照为准。

| 用途 | 工作目录与命令 | 说明 |
|---|---|---|
| 创建/同步环境 | 仓库根：`uv sync` | 使用 `pyproject.toml`/`uv.lock` |
| 编译检查 | 仓库根：`uv run python -m py_compile skill/ai-project-discovery/scripts/*.py tools/*.py tests/*.py` | Windows shell 不支持 glob 时由 verify 入口替代 |
| 统一验证 | 仓库根：`uv run python tools/verify.py` | 链接、模板、秘密、脚本、契约检查 |
| 单元测试 | 仓库根：`uv run python -m unittest discover -s tests -v` | 不触碰真实技能库 |
| PowerShell 语法 | 仓库根：`powershell -NoProfile -Command "[ScriptBlock]::Create((Get-Content -Raw ./install.ps1)) > $null"` | 只检查解析，不执行安装 |
| Bash 语法 | 仓库根：`bash -n install.sh` | 只检查解析，不执行安装 |

## 3. 开发顺序

1. 完成纯 docs main 基线和远端保护。
2. 在开发分支建立 `pyproject.toml`、uv lock、Python 包/脚本骨架。
3. 迁移/重写 skill 与模板/references。
4. 加固可选 `agency_agents.py` 并迁移/扩展测试。
5. 编写安装脚本和 `tools/verify.py`。
6. 配置 GitHub Actions quality workflow。
7. 本地验证、推送分支、输出 Review Packet，停等用户审核。
8. 用户审核后再开 PR/合并；验收后才考虑真实技能库链接安装和旧目录退休方式。

## 4. 代码风格

- Python：标准库优先；类型注解清晰；函数/变量 `lower_case_with_underscores`，类 `CapWords`。
- Markdown：中文为主，文件内链接使用相对路径。
- commit：中文摘要和正文，英文 type，正文说明为什么/改了什么/边界影响/验证，详见 [COMMIT_MESSAGES](COMMIT_MESSAGES.md)。

## 5. 秘密与本地路径

- 不读取或复制 `.env`、token、私钥、凭据值。
- 文档可以记录凭据位置的高层事实，例如“Windows Credential Manager target `github-ai` 被授权用于 GitHub API”；不得记录 token 值。
- 测试必须使用临时 HOME/target root，不得写真实 `~/.agents`、`%APPDATA%/devin`、`~/.codex` 或 `~/.claude`。
