# 本地上架审核模拟报告

> 执行时间：2026-12-26 08:23 (GMT+8) · 对象：`/workspace/skill-forge` 4 个技能
> 结果：**21 / 21 PASS，0 FAIL**（仓库自带 `preflight.py` 另为 0 ERROR / 0 WARN）

## 一、检查项明细

| 类别 | 检查项 | 结果 | 关键数据 |
|---|---|---|---|
| 规范 | 4 个 `SKILL.md` frontmatter | PASS | `name` 与目录名一致；`description` 156–196 字符且含触发语；`license: MIT` |
| 安全 | 技能包内 4 个脚本 AST 级扫描 | PASS | 零网络导入、零写文件、零 `eval/exec`、零子进程、零外部依赖 |
| 语法 | 全部 9 个 Python 文件编译 | PASS | `ast.parse` + `py_compile` 全通过 |
| 包结构 | `dist/*.zip`（包根 SKILL.md） | PASS | 4/4 合规，无绝对路径与 `..` 穿越 |
| 包结构 | `fullpkg/*.zip`（单顶层目录，已提交版） | PASS | 4/4 合规，形如 `<slug>/SKILL.md` |
| 审核信号 | before/after worked examples | PASS | 4 组完整；`with/without` 信息量 3.5×–6.2×，含行号/代码/判据/验证用例 |
| 回执 | `submission-receipts.json` | PASS | 完整包 4 条 + quick 4 条，状态均为 `new`，全部 HTTP 201 |
| 清单 | `.claude-plugin/marketplace.json` | PASS | 1 个插件覆盖全部 4 个 `skills/` 路径 |
| 许可 | MIT `LICENSE` | PASS | 存在且含版权声明 |
| 功能 | `scan_api.py` 实测 | PASS | 检出 BOLA / SQL 注入 / 硬编码密钥，带行号与门禁结论 |
| 功能 | `test_lint.py` 实测 | PASS | 检出 `NO-ASSERT` / `SLEEP-IN-TEST` / `WIDE-FIXTURE-SCOPE` |
| 功能 | `parse_commits.py` 实测 | PASS | 从提交日志生成 1.3.0 发布说明 |
| 功能 | `analyze_sql.py` 实测 | PASS | 检出索引失效、缺 WHERE 的 UPDATE、大 OFFSET |

## 二、审核通过率判断

**技术层面已达到可过审标准**：skillbay 官方说明审核权重依次为 worked examples > 细分专业背景 > 包本身。本轮完整提交已补齐此前缺失的 worked examples 与完整 zip 包，且脚本安全与功能均已实测。

**但不能承诺人工审核 100% 通过**，仍有 2 个客观风险点：

1. **`marketplace.json` 的 `owner.url` 是占位地址** `https://github.com/skill-forge/skill-forge`。推到公开 GitHub 后应改为真实仓库地址。
2. **`proofLinks` 指向官方规范/标准文档**（OWASP、pytest、Conventional Commits、agentskills.io），而非个人仓库或作品链接。审核方若要求补充能够证明专业背景的公开作品，把 GitHub 仓库 URL 发到审核邮件即可。

以上两点都不影响当前已提交的 8 条回执，也不影响审核排队；只是决定"能否一次通过"的最后拼图。

## 三、复现命令

```bash
python3 scripts/preflight.py                       # 0 ERROR / 0 WARN
python3 scripts/build_package.py                   # 重建 dist/*.zip
python3 scripts/publish_full.py --name "..." --email "..." --confirm   # 完整包 + 实证提交
```
