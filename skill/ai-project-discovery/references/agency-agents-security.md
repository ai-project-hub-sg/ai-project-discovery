# agency-agents 可选工具安全模型

`scripts/agency_agents.py` 是可选补强工具，用来检查或安装第三方 `msitarzewski/agency-agents` 的角色 prompt。它不是项目发现流程的必要前提，也不能证明运行时角色可调用。

## 1. 固定上游

默认 pinned upstream commit：

```text
8ae6164602c95ca78828b148b9052460ee426885
```

该 commit 是 2026-12-03 方案审计时核验的上游 HEAD。固定它是为了复现和供应链审查；不代表该版本已经完整安全审计。

## 2. 允许的来源选择

| 方式 | 参数 | 用途 |
|---|---|---|
| 默认 pinned | 不传 `--source` | 在线获取上游并 checkout pinned commit |
| 显式 commit | `--commit <40-hex>` | 用户批准后评估/使用另一个固定 commit |
| 本地 checkout | `--source <path>` | 用户显式提供已审查本地来源；可配合 `--commit` 要求 HEAD 精确匹配 |
| floating latest | `--allow-floating-upstream` | 只有用户明确接受浮动风险时才允许；不得作为默认 |

`--allow-floating-upstream` 不得与 `--source` 或 `--commit` 混用。

## 3. 不执行上游代码

工具只读取上游仓库的 `divisions.json` 和 Markdown frontmatter/body，生成 Codex role TOML。不得执行上游脚本、安装器、shell pipeline 或任意 hooks。

## 4. 安装边界

- 默认目标：`$CODEX_HOME/agents` 或 `~/.codex/agents`；测试和审阅必须用 `--agents-dir` 指向临时目录。
- `--dry-run` 先展示计划，不写文件。
- 不覆盖本地自定义角色；同名但内容不同、文件名冲突、重复身份、partial/malformed 都停止。
- 新文件采用同目录临时文件 + hard link 原子发布；失败时报告部分安装，不声称跨文件事务。
- 实际安装要求 `--authorization` 记录用户授权证据摘要；不要把秘密或隐私细节写入该字段。

## 5. 安装记录

真实安装会写 `agency-agents-install.json` receipt 到目标 agents 目录，记录：

- upstream URL、commit、dirty/fetched 状态。
- 安装时间、角色清单、干跑/实际安装。
- 用户授权证据摘要。

receipt 是审计线索，不证明运行时角色已加载。

## 6. 常用命令

在 skill 目录或仓库根均可执行；以下示例假设仓库根：

```bash
uv run python skill/ai-project-discovery/scripts/agency_agents.py check --agents-dir /tmp/agents --roles "Product Manager,Software Architect"
uv run python skill/ai-project-discovery/scripts/agency_agents.py install --agents-dir /tmp/agents --roles "Product Manager" --dry-run
uv run python skill/ai-project-discovery/scripts/agency_agents.py install --agents-dir /tmp/agents --roles "Product Manager" --authorization "用户在 2026-12-03 明确批准安装 Product Manager"
```

磁盘检查通过后，仍必须核对当前会话运行时是否真的可调用对应角色。
