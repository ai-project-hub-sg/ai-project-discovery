# Changelog

本文件记录面向使用者的显著变化。版本号规则见 [docs/VERSIONING.md](docs/VERSIONING.md)；`Unreleased` 不代表已经发布。

## [Unreleased]

### Added

- 初始 `ai-project-discovery` skill、模板、references、可选 agency-agents 工具和安装脚本。
- 仓库自我治理、CI quality workflow、统一验证和提交检查。
- 旧版 `project-discovery` 冻结归档。
- 版本管理与发布控制基础：`VERSION`、`docs/VERSIONING.md`、`tools/check_version.py`。
- governance contract consumer helper：动态定位 `agents-md-authoring`、生成 facts/coverage 骨架、调用 reference evaluator/validator 并渲染审核摘要，不再维护硬编码治理清单。
- runtime link 安装源治理：真实 runtime link 锚定主 `main` 工作树，默认安装脚本在非 main checkout 上 fail closed；固定版本需求改用 copy 安装语义。
