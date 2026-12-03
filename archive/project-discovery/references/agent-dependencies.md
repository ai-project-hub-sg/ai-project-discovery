# agency-agents 角色依赖

本 skill 选择的 `Product Manager` 等角色来自第三方 [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents)，不是 Codex 自带角色，也不会因 skill 文件存在就自动注册。角色的 `name`、`description`、`developer_instructions` 来自该仓库的 Markdown frontmatter 与完整正文。`---` 只在开头两次用于划定 frontmatter；正文里的 Markdown 分隔线仍属于角色指令。此依赖会随上游版本变化，安装时应记录脚本打印的来源、commit 和本地改动状态。

Codex 的 [custom subagents 配置](https://learn.chatgpt.com/docs/agent-configuration/subagents)支持用户级 `$CODEX_HOME/agents`（未设置时 `~/.codex/agents`）与项目级 `.codex/agents` 的 TOML 文件，角色身份按 `name` 精确匹配，必需字段是 `name`、`description`、`developer_instructions`。本 skill 脚本只写这三个字段；角色选择与模型选择是两件事，脚本不设置 `model` 或 `model_reasoning_effort`，也不覆盖本机已有的自定义角色。实际模型受当前显式委派参数、角色文件以及 Codex 配置的优先级影响；报告时以本次调用的真实参数和返回为准。

## 按阶段检查与恢复

先看**当前会话可调用的角色列表**，它决定是否可以委派。磁盘检查只协助排查依赖文件。在 `skills/project-discovery` 目录执行：

```powershell
python scripts/agency_agents.py check --roles "Product Manager,Software Architect"
```

`--roles` 使用逗号分隔的完整 `name`，只检查当前阶段实际必需项；省略时检查八个常用核心角色。`--agents-dir PATH` 可检查指定项目 `.codex/agents`，或其他 Codex 角色目录。`check` 返回 0 表示所选磁盘文件字段完整，返回 2 表示至少一个所选角色缺失/不完整/冲突，返回 1 表示操作错误。可能出现的状态：

| 状态 | 含义与下一步 |
|---|---|
| `missing` | 指定目录没有该身份；可以安装缺失项。其他角色已安装不受影响。 |
| `partial` / `malformed` | 有同身份或同名文件，但字段缺失或 TOML 无法解析；先修复或移走冲突文件。脚本不会覆盖。 |
| `conflict-filename` / `conflict-duplicate-name` | 文件名被别的身份占用，或身份重复；先人工决定保留哪个。 |
| `installed-needs-runtime-check` | 磁盘存在格式完整的角色文件；仍须核对当前会话是否已加载。 |

磁盘文件不带可信安装来源元数据，所以单纯 `check` 输出 `provider=unknown`；它不能判定安装来自哪个版本，也不能证明运行时已加载。如果磁盘齐全但当前角色列表缺失，按 Codex 当前会话的加载机制重载或新建会话后再核对；如果当前环境没有委派工具，即使磁盘齐全也不能委派。只有当前阶段必需角色真的不可调用时，暂停该委派并报告角色名、磁盘状态、运行时状态和可恢复路径。用户可选择安装、重载，或明确使用通用代理；不可静默降级。

## 一条命令安装入口

运行要求 Python 3.11+（使用标准库 `tomllib`）；默认在线获取来源还需要 Git 与网络。用户选择“安装并继续”或已有明确安装授权后，在本 skill 目录执行以下命令。先用 `--dry-run` 审阅计划：

```powershell
python scripts/agency_agents.py install --roles "Product Manager,Software Architect" --dry-run
python scripts/agency_agents.py install --roles "Product Manager,Software Architect"
```

默认来源是固定的上游 HTTPS 地址 `https://github.com/msitarzewski/agency-agents.git`，脚本用 Git 克隆到临时目录，输出实际 commit，直接从 Markdown 源生成并 TOML 回读验证角色文件；不执行上游脚本，也不使用 `curl | sh`。两次默认在线运行可能取得不同的上游 commit；需要严格复现审阅计划时，请先取得并审查固定的本地 checkout，再让 `--dry-run` 与真实安装都传同一个 `--source "C:\path with spaces\agency-agents"`。本地来源会报告 origin、commit 和 `dirty=yes/no`。`--agents-dir` 指定目标目录，省略则用 `$CODEX_HOME/agents` 或 `~/.codex/agents`。`--all` 只有显式指定才安装来源清单中的全部角色；日常应只安装当前阶段所需身份。

安装前逐一预检来源格式、目标同名身份、文件名冲突和全部待写 TOML。内容相同则跳过，内容不同或自定义角色占位则整体停止，不覆盖或自动升级。新文件逐个原子发布；系统中途失败可能留下已安装的一部分，脚本会报告失败与部分结果，不声称跨文件事务。安装后再次 `check`，并核对**当前会话角色列表**。命令入口是 CLI，不是已实现的 UI 按钮；单纯调用 skill 不授予写入用户全局目录的权限。
