# Commit Message 规范

本文件是本仓库 commit message 的唯一权威规范。检查脚本和本文件必须同步演进。

## 格式

```text
<type>(<scope>): <中文摘要>

<中文正文：为什么改、改了什么、边界/影响>

验证：<验证命令与结果；未验证则说明原因>
Refs: <CR/issue/decision；没有可省略>
```

- type 英文小写：`feat|fix|docs|style|refactor|test|chore|ci|perf|revert`。
- scope 可选，英文短名词。
- 摘要中文，具体说明对象和变化，不超过 72 字符。
- 正文中文，不能为空；重要变更应分点说明。
- `验证：` 必填。

## 摘要质量标准

禁止低信息量摘要：`更新文档`、`修复问题`、`优化结构`、`misc`、`wip`。

## 正文质量标准

正文至少回答：

1. 为什么改。
2. 改了什么关键行为/契约/文档归属。
3. 不改什么、兼容影响、风险或后续事项。

## AI 署名

约定见 [GIT_GOVERNANCE](GIT_GOVERNANCE.md)：每次单独询问。未获用户当次明确同意，不得加入 `Co-Authored-By`、`Generated with`、AI 工具链接或 bot 邮箱。

## 机器检查

后续开发分支应提供项目化检查脚本，并在 CI 中检查 diff 范围内 commit message。检查结果不得写死到 `AGENTS.md`。
