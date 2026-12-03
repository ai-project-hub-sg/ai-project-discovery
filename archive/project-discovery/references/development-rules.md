# 将通行开发规则落到项目事实

用于生成根 AGENTS 的代码和 Git 部分。短规则留在根入口，具体命令和解释放 DEVELOPMENT；不把本文整段复制到每个项目。

## 逐项继承与 fallback

用户未指定的决策视为 `auto`；每一项（格式、命名、分支、提交语言等）分别按此顺序选择：**本轮用户指示 > 项目明确约定或生效配置 > 邻近同类代码的一致实现 > 下表/下节 fallback**。上一级只覆盖相同事项，不抹掉其他项目规则。查看 `.editorconfig`、工具配置、包脚本/Makefile、CI、CONTRIBUTING 和邻近实现；记录规则来源与实际命令，区分“存在”“本轮验证通过”“推荐新增”，不编造命令或通过结果。

新项目可把适用 fallback 直接写入初始 AGENTS/开发文档，无需逐项停下确认；既有项目局部修改沿用最近的生效配置与邻近代码。格式化器负责布局，linter 负责诊断代码问题，类型检查器负责类型约束；不能把其中一类的通过结果代替另一类。工具版本按项目锁文件、工具链或 CI 锁定；版本敏感的默认值以实际版本为准。表中“宽度”是 formatter 的排版偏好，除明确规范另有要求外，不当作每行硬限制。

| 语言 | 无项目约定时的初始选择 | 依据与边界 |
|---|---|---|
| JS/TS | [Prettier](https://prettier.io/docs/options) 格式化 + [ESLint](https://eslint.org/docs/latest/use/core-concepts/) 检查；Prettier 默认 2 空格、`printWidth: 80`、分号、双引号。TS 类型由项目类型检查命令承担。 | [Biome](https://biomejs.dev/formatter/) 可同时承担格式化和 lint，但它的默认缩进为 tab；选择 Biome 是明确的工具选择，不能无声替换已有组合。[Airbnb](https://github.com/airbnb/javascript)、[Google](https://google.github.io/styleguide/jsguide.html)、[Standard](https://standardjs.com/) 是风格规范/规则集或工具组合，不等同于 Prettier formatter；Google JS 指南自述不再更新。 |
| Python | [PEP 8](https://peps.python.org/pep-0008/) 命名：函数/变量 `lower_case_with_underscores`、类 `CapWords`；[Ruff](https://docs.astral.sh/ruff/formatter/) `format` + `check`，默认 4 空格、88 列。 | PEP 8 的传统行长建议是 79，不是 Ruff 默认 88。已有 [Black](https://black.readthedocs.io/en/stable/the_black_code_style/current_style.html) 就保留其格式化配置，可用 Ruff lint；Ruff 与 Black 有[已知差异](https://docs.astral.sh/ruff/formatter/)，不宣称完全互换。Ruff lint 规则以锁定版本和实际 `select` 配置为准。 |
| Go | 官方 [gofmt](https://pkg.go.dev/cmd/gofmt)；tab 缩进。 | [Effective Go](https://go.dev/doc/effective_go) 明确没有固定行长限制。`gofmt` 不是 lint/类型检查。 |
| Rust | [rustfmt](https://rust-lang.github.io/rustfmt/)（常用入口 `cargo fmt`）；默认 4 空格、`max_width: 100`；[Clippy](https://doc.rust-lang.org/clippy/) 做 lint。 | rustfmt 配置随版本变化；按项目工具链核对，不能把 Clippy 当 formatter。 |
| Java | 明确选择 [Google Java Style](https://google.github.io/styleguide/javaguide.html) + [google-java-format](https://github.com/google/google-java-format)，该风格 2 空格、100 列。 | 这是新项目 fallback，不是 Java 官方唯一规范；既有项目的 formatter/IDE profile 优先。 |
| C# | [微软 C# conventions](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions) 的 4 空格、Allman 花括号作为起点；`.editorconfig` + [dotnet format](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-format)。 | 不设统一行宽；微软页面的 65 列针对文档中移动屏幕代码示例，不是通用项目默认。 |
| C/C++ | [clang-format](https://clang.llvm.org/docs/ClangFormatStyleOptions.html) 的 LLVM 预设作为起点，项目选择后写入 `.clang-format`。 | clang-format 还支持 Google 等预设，没有唯一官方 C/C++ 风格；项目现有 `.clang-format` 优先。 |

此表是明确的**决策 fallback**。用户任务包含新项目开发工具初始化/配置时，可按既定包管理器与锁文件流程写配置并安装选定工具，无需为同一授权重复确认。普通局部修复不因此迁移已有工具、引入无关依赖或全仓格式化；工具缺失且不在授权范围内时记录安装步骤和未运行状态，不把未执行写成通过。

## 日常代码约束

- 保持当前语言、框架、模块边界、命名和测试组织；复用适合的现有抽象。
- 只改任务涉及的逻辑，不夹带全库格式化、依赖升级或大规模重构。
- 错误按现有边界返回/抛出并附有用上下文，不吞异常；对输入、权限、状态转换和失败路径做针对性验证。
- 按项目约定配置日志、超时、资源关闭；不记录密钥或敏感原始内容。
- 新增依赖需说明用途，使用已有包管理器与锁文件流程；不因角色模板引入另一套前端/测试框架。
- 注释解释非显然原因，公共行为变化同步 API/运行文档。
- 数据变更遵循现有 migration、备份和恢复流程，不手改生产结构。
- 修 bug 增加能触发原缺陷的回归验证；测试按风险选择，不以大量同构测试或随意覆盖率数字替代业务证据。

## Git 协作

先检查工作区和当前分支；区分自己的任务改动与用户已有改动。

- 不覆盖、回滚或清理不属于本任务的文件；不执行未经授权的 reset --hard、clean、强推或历史改写。
- 分支命名、commit message、签名、PR 模板先继承 CONTRIBUTING、现有提交和 CI。未规定的事项逐项用 fallback 补齐：新仓库默认分支 `main`，已有仓库不改其默认分支；协作流程用 [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)，从当前默认分支拉短期 `feat/<short-kebab>`、`fix/<short-kebab>`、`chore/<short-kebab>` 分支，一个独立可审阅目标对应一个 PR，合并方式默认 squash；提交格式采用 [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)。既有提交语言一致就沿用，否则默认英文。这些是缺失项的默认，不冒充既有事实。
- 按一个可评审目标组织改动，避免把应用改动、无关清理和环境文件混合。
- 用户要求提交时只暂存相关文件，先查看 staged diff；不将密钥、临时测试数据、个人配置或不应跟踪的生成文件提交。
- 完成任务不自动授予 commit/push/merge/deploy 权限；依据当前用户授权和仓库流程执行，已有明确授权不反复询问。
- PR 写清问题、行为变化、验证结果、未完成项；有持久化变更时说明兼容性、迁移和回滚。
- 合并冲突按目标语义解决，不为通过测试删除对方逻辑；不能确定需求取舍时指出具体冲突再提问。

## 交付与测试证据

根 AGENTS 应给出最常用启动、格式化、静态检查、单元/集成、构建命令，长套件指向 TEST_PLAN。
检查失败要区分本次引入、既存失败、环境缺失；未运行不能写通过。
Definition of Done 应包含验收达成、相关检查通过或明确阻塞、无未解释的高优先级缺陷、文档与基线一致、变更范围可审阅。
这些是当前任务结束条件，不授权跳过产品人工门或自动发布。
