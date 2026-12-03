# GOVERNANCE_COVERAGE

> 使用说明：本表是 `ai-project-discovery` 交给 `agents-md-authoring` 或人工审核者的治理覆盖核对，不复制 companion 的规则全文。每项只能标记 `covered`、`not applicable`、`missing`、`companion unavailable`；`not applicable` 必须写理由和何时重新启用。生成后删除本说明。

- 项目：`{{PROJECT_NAME}}`
- 日期：`{{DATE}}`
- companion 状态：`{{COMPANION_STATUS}}`（available / unavailable / version unknown）
- companion 来源/版本：`{{COMPANION_SOURCE_OR_VERSION}}`

## 覆盖矩阵

| 治理项 | 状态 | 证据路径/来源 | 不适用理由与何时重新启用 | 后续动作 |
|---|---|---|---|---|
| AGENTS 与文档权威 | `{{AGENTS_AUTHORITY_STATUS}}` | `{{AGENTS_AUTHORITY_EVIDENCE}}` | `{{AGENTS_AUTHORITY_NA_REASON}}` | `{{AGENTS_AUTHORITY_ACTION}}` |
| Git 身份/署名/远端传输 | `{{GIT_IDENTITY_STATUS}}` | `{{GIT_IDENTITY_EVIDENCE}}` | `{{GIT_IDENTITY_NA_REASON}}` | `{{GIT_IDENTITY_ACTION}}` |
| commit 规范 | `{{COMMIT_POLICY_STATUS}}` | `{{COMMIT_POLICY_EVIDENCE}}` | `{{COMMIT_POLICY_NA_REASON}}` | `{{COMMIT_POLICY_ACTION}}` |
| 分支/PR/CI | `{{BRANCH_PR_CI_STATUS}}` | `{{BRANCH_PR_CI_EVIDENCE}}` | `{{BRANCH_PR_CI_NA_REASON}}` | `{{BRANCH_PR_CI_ACTION}}` |
| 信息权威/registry | `{{INFO_AUTHORITY_STATUS}}` | `{{INFO_AUTHORITY_EVIDENCE}}` | `{{INFO_AUTHORITY_NA_REASON}}` | `{{INFO_AUTHORITY_ACTION}}` |
| secrets/安全 | `{{SECRETS_SECURITY_STATUS}}` | `{{SECRETS_SECURITY_EVIDENCE}}` | `{{SECRETS_SECURITY_NA_REASON}}` | `{{SECRETS_SECURITY_ACTION}}` |
| 许可证/分发合规 | `{{LICENSE_DISTRIBUTION_STATUS}}` | `{{LICENSE_DISTRIBUTION_EVIDENCE}}` | `{{LICENSE_DISTRIBUTION_NA_REASON}}` | `{{LICENSE_DISTRIBUTION_ACTION}}` |
| 版本/tag/release/CHANGELOG | `{{VERSIONING_STATUS}}` | `{{VERSIONING_EVIDENCE}}` | `{{VERSIONING_NA_REASON}}` | `{{VERSIONING_ACTION}}` |
| 安装/部署边界 | `{{INSTALL_DEPLOY_STATUS}}` | `{{INSTALL_DEPLOY_EVIDENCE}}` | `{{INSTALL_DEPLOY_NA_REASON}}` | `{{INSTALL_DEPLOY_ACTION}}` |

## 缺口与人工决定

| 缺口/问题 | 影响 | 需要用户决定 | 状态 |
|---|---|---|---|
| `{{GOVERNANCE_GAP_1}}` | `{{GOVERNANCE_GAP_1_IMPACT}}` | `{{GOVERNANCE_GAP_1_QUESTION}}` | open/closed |

## 版本治理裁剪警戒

公开、分发、安装、库/CLI/skill 或预期长期维护的项目，版本/tag/release/CHANGELOG 默认不得省略。只有一次性、不公开、不分发、不安装且无下游消费者的项目，才可能标记 `not applicable`；必须写明理由并由用户批准。
