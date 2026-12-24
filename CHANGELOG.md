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
- contract v2 双栈消费（CR-0002）：governance contract consumer 支持 protocol MAJOR 1/2 双栈分派、v2 三态求值/capability-mapping/分维度 completion 协议原语与 test-vectors 自检、profile 消费、draft 期成对显式输入、coverage schema 2.x 生成/校验/渲染与 `update-completion` 机械重算；v1 路径行为不变。
- 可选多分支并行治理能力（CR-0003）：下游项目显式 opt-in 后可实例化 `BRANCHING`、branch ownership registry 与 integration queue；本仓同步补齐对应 artifact，v2 coverage 以 project-specific extension 记录该选择。
