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

| 用途 | 工作目录与命令 | 说明 |
|---|---|---|
| 创建/同步环境 | 仓库根：`uv sync` | 使用 `pyproject.toml`/`uv.lock` |
| 统一验证 | 仓库根：`uv run python tools/verify.py` | Python 编译、链接、模板、秘密、契约、workflow、版本、安装脚本语法和 lock 检查 |
| 单元/契约测试 | 仓库根：`uv run python -m unittest discover -s tests -v` | 使用临时目录，不触碰真实技能库 |
| 版本检查 | 仓库根：`uv run python tools/check_version.py --pyproject pyproject.toml` | 校验 SemVer、`VERSION` 与 pyproject 镜像版本一致 |
| governance consumer 测试 | 仓库根：`uv run python -m unittest tests.test_governance_contract -v` | 使用临时 fixture companion；不依赖、不修改真实技能库 |
| commit message 检查 | 仓库根：`uv run python tools/check_commit_messages.py --git-range HEAD --repo .` | 按 [COMMIT_MESSAGES](COMMIT_MESSAGES.md) 验证 |
| PowerShell 语法 | 仓库根：`powershell -NoProfile -Command "$null = [ScriptBlock]::Create((Get-Content -Raw ./install.ps1))"` | 只检查解析，不执行安装 |
| Bash 语法 | 仓库根：`bash -n install.sh` | 只检查解析，不执行安装 |

`tools/verify.py` 已聚合编译和脚本语法检查；需要单独调试时仍可运行表中单项命令。

## 3. 开发顺序

1. 完成纯 docs main 基线和远端保护。
2. 在开发分支建立 `pyproject.toml`、uv lock、Python 包/脚本骨架。
3. 迁移/重写 skill 与模板/references。
4. 加固可选 `agency_agents.py` 并迁移/扩展测试。
5. 编写安装脚本和 `tools/verify.py`。
6. 配置 GitHub Actions quality workflow。
7. 本地验证、推送分支、输出 Review Packet，停等用户审核。
8. 用户审核后再开 PR/合并；验收后才考虑真实技能库链接安装和旧目录退休方式。

## 4. runtime 安装源约束

本项目自身真实 runtime link 必须锚定主 `main` 工作树。feature 开发在独立 worktree 中进行；合并进远端 main 后，先同步主工作树，runtime link 才自然消费最新 main。默认运行 `install.sh`/`install.ps1` 且未指定自定义 target root 时，如果当前 checkout 不是 `main`，安装脚本必须 fail closed。`AI_PROJECT_DISCOVERY_ALLOW_NON_MAIN_SOURCE=1` 只用于显式测试或用户明确批准的例外；固定版本需求应使用 copy 安装并手动管理更新/回滚。

## 5. 代码风格

- Python：标准库优先；类型注解清晰；函数/变量 `lower_case_with_underscores`，类 `CapWords`。
- Markdown：中文为主，文件内链接使用相对路径。
- commit：中文摘要和正文，英文 type，正文说明为什么/改了什么/边界影响/验证，详见 [COMMIT_MESSAGES](COMMIT_MESSAGES.md)。

## 6. 秘密与本地路径

- 不读取或复制 `.env`、token、私钥、凭据值。
- 文档可以记录凭据位置的高层事实，例如“Windows Credential Manager target `github-ai` 被授权用于 GitHub API”；不得记录 token 值。
- 测试必须使用临时 HOME/target root，不得写真实 `~/.agents`、`%APPDATA%/devin`、`~/.codex` 或 `~/.claude`。
