# 版本管理与发布控制

本文定义本仓库的版本号、开发目标版本、release tag 和发布授权边界。它只建立版本控制基础；**不自动批准或实现自动发布/CD**。

## 1. 事实来源分工

| 事实 | 权威位置 | 其他位置规则 |
|---|---|---|
| 当前开发目标版本 | 根目录 `VERSION` | 表示 main 正在迈向的目标版本，不代表已经发布 |
| Python/package 元数据版本 | `pyproject.toml` | 必须镜像 `VERSION`；机器检查防失步 |
| release notes / 变更说明 | [CHANGELOG.md](../CHANGELOG.md) | `Unreleased` 不代表已发布 |
| 正式发布事件 | Git annotated tag `vX.Y.Z` | tag 去掉 `v` 后必须与 `VERSION` 完全一致；创建 tag 需当次明确授权 |
| 版本管理原则与操作流程 | 本文 | 不复制当前验证状态 |
| 当前验证/发布状态 | [PROJECT_STATUS](PROJECT_STATUS.md) | 不在本文维护易漂移快照 |
| 实际 CI/tag 检查 | `.github/workflows/quality.yml` | 写了政策不等于已配置；以 workflow 与远端运行结果为准 |

`skill/ai-project-discovery/SKILL.md` 的 frontmatter 当前不声明版本：宿主 skill frontmatter 对版本字段的支持尚未核验。未来如增加 skill 级版本字段，必须先确认宿主契约，并决定它与根 `VERSION` 的单一权威关系。

## 2. 版本号规则

1. 使用 Semantic Versioning 2.0.0：`MAJOR.MINOR.PATCH`。
2. 当前处于 pre-1.0 阶段；不承诺稳定兼容，破坏性变化也必须在 CHANGELOG 和 Review Packet 中显式说明。
3. 开发中的目标版本使用 `-dev`，例如 `0.1.0-dev`；具体当前值只读根目录 `VERSION`。
4. 可选预发布使用 `-alpha.N`、`-beta.N`、`-rc.N`；`dev` 不得作为正式发布 tag。
5. release tag 使用 `v` 前缀，例如 `v0.1.0`；tag 去前缀后必须与根目录 `VERSION` 完全一致。
6. build metadata 只作为构建元数据注入，不写入 `VERSION`。

## 3. 开发/发布流程

### 日常开发

1. `VERSION` 记录当前开发目标版本。
2. 普通 feature/fix/chore/docs PR 不随意修改 `VERSION`。
3. 只有 release preparation 或用户明确要求的版本节奏调整可以修改 `VERSION`。
4. CI 必须校验 `VERSION` 是合法 SemVer，并校验 `pyproject.toml` 版本与 `VERSION` 一致。
5. tag 上下文 CI 还必须校验 tag 与 `VERSION` 一致，且禁止 `-dev` release tag。

### Release preparation

1. 从最新 `main` 创建短生命周期 release prep 分支。
2. 将 `VERSION` 和 `pyproject.toml` 从 `X.Y.Z-dev` 改成目标 release 版本 `X.Y.Z`，并补充 `CHANGELOG.md`。
3. PR CI 通过后，经用户审核批准合并进 `main`。
4. `main` CI 通过后，是否创建 annotated tag `vX.Y.Z` 必须再次获得用户当次明确授权。
5. tag CI 验证版本一致性；只有在这之后才允许进入任何打包/发布流程。
6. 发布后下一个开发周期再把 `VERSION` 和 `pyproject.toml` 调整为下一目标开发版本。

### 不自动授权的内容

- 不启用自动 release、自动 tag、自动上传 artifact 或自动发布 release notes。
- 不引入自动 bump 工具；如需引入必须单独评审供应链和权限边界。
- 不把签名、SBOM、校验和、依赖扫描或 CD 视为已配置。
- 不因为 `VERSION` 或 tag 政策存在而默示授权创建 release/tag。

## 4. 检查

```bash
uv run python tools/check_version.py --pyproject pyproject.toml
```

tag 上下文可显式检查：

```bash
uv run python tools/check_version.py --pyproject pyproject.toml --tag v0.1.0 --require-release
```
