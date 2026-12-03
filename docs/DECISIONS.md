# DECISIONS

本文件记录决策、批准证据和替代方案。状态建议值：`proposed`、`approved`、`rejected`、`superseded`。

## D-0001：采用 ai-project-discovery 名称与 companion 边界

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“名称与边界同意”。
- 决策：仓库/技能名为 `ai-project-discovery`；采用“发现/编排层 + `agents-md-authoring` 治理层”的 companion 架构。
- 替代方案：全量自包含合并；直接并入 `agents-md-authoring`。
- 影响：本 skill 不复制治理层模板和规则全文；缺少 companion 时不得静默生成过时治理文件。

## D-0002：agency-agents 保留为可选补强

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“保留为可选项，可以选择从agency-agents拉取觉得的prompt来作为一种补强”。
- 决策：保留 `agency_agents.py` 作为可选工具；角色/子代理不是流程正确性的前提；职责映射优先于第三方角色名。
- 替代方案：彻底移除；维持强依赖。
- 影响：工具需要 pinned commit/显式 floating 例外和安装来源记录。

## D-0003：许可证采用 LGPL-2.1-only

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户先写“开源仓库LGUNP 2.1 only”，随后澄清“授权名称我可能拼错了 就是那个允许动态库链接使用的那个 固定当前版本 不要选那个自动授权未来版本”。
- 决策：许可证为 SPDX `LGPL-2.1-only`，固定 GNU Lesser General Public License 2.1，不采用 `or-later`。
- 替代方案：MIT、GPL-2.0-only、LGPL-2.1-or-later、暂不决。
- 影响：`LICENSE`、README 和未来 package metadata 必须一致。

## D-0004：开发环境使用 uv

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“本项目开发时使用uv管理虚拟环境，避免干扰真正的生成环境Python依赖”。
- 决策：本仓库开发命令通过 uv 环境执行；开发依赖不安装到全局 Python。
- 影响：需要 `pyproject.toml`、锁文件和文档化命令。

## D-0005：Git 身份、SSH transport 与 HTTPS API 凭据边界

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“与其他ai-系列技能一样的git设置”，随后明确“github push使用ssh ，pr main保护设置使用https，token已经设置在windows凭据管理的github-ai”。
- 决策：本地提交作者为 `notebook <ai-project-hub@outlook.com>`；Git push/fetch/pull 用 `git@github-ai` SSH；PR/分支保护 API 用 HTTPS，token 来源为 Windows Credential Manager target `github-ai`；token 不输出、不入库、不写入 remote URL。
- 替代方案：HTTP(S) Git remote；全局继承身份。
- 影响：提交必须逐次显式传入身份；API 脚本必须避免泄漏 token。

## D-0006：纯 docs main 与分支保护流程

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“先提交一份纯docs做mian，然后设置对mian的保护，开分支完成开发、完成后由我审核后经过ci开pr合并入main”。
- 决策：首个 main 提交只放文档/许可证/仓库基础文件；随后配置 main 保护；开发在分支完成；开发完成后先输出 Review Packet 等用户审核，再进入 CI/PR/合并流程。
- 影响：当前阶段不得在用户审核前自行合并 main。

## D-0007：旧 project-discovery 归档边界

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“归档旧 project-discovery到本项目中，再agent中强调已归档，除回溯外，无需阅读，但是不要删除”。
- 决策：旧技能复制到本仓库 `archive/project-discovery/` 作为冻结快照；正常任务不读取，除追溯旧行为外不引用；用户机器上的原目录不删除。
- 影响：AGENTS 和 skill 文档都必须明确归档边界。
