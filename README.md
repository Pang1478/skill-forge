# Skill Forge · 四个可直接上架的 Agent Skills

基于 [全网技能需求调研](./RESEARCH.md) 制作的 4 个专精技能包，遵循 [Agent Skills 规范](https://agentskills.io/specification)（SKILL.md + scripts/ + references/），零第三方依赖、不联网、只读分析。

## 技能清单

| 技能 | 做什么 | 附带脚本 | 目标需求 |
|---|---|---|---|
| `owasp-api-security-review` | 按 OWASP API Top 10 做分级安全审查，输出带修复代码与门禁结论的报告 | `scripts/scan_api.py` | 安全分析 +180% |
| `pytest-contract-tests` | 按契约矩阵生成 pytest 用例，并体检"假通过"测试 | `scripts/test_lint.py` | 测试类付费榜第 1 |
| `release-notes-from-diff` | 从 Conventional Commits 生成 CHANGELOG 与 PR 描述，置顶破坏性变更 | `scripts/parse_commits.py` | 文档生成 +150% |
| `sql-query-guard` | SQL 静态风险审查：索引失效、NULL 陷阱、危险 DML 阻断 | `scripts/analyze_sql.py` | 数据分析 +120% |

## 目录布局（按主流索引器要求）

```text
skill-forge/
├── LICENSE                          # MIT
├── .claude-plugin/marketplace.json  # Claude Code 插件市场清单
├── RESEARCH.md                      # 全网需求调研与选品依据
├── README.md
├── skills/
│   └── <name>/SKILL.md              # 自动索引器识别的标准路径
├── scripts/
│   ├── preflight.py                 # 上架体检
│   ├── build_package.py             # 打包 zip（SKILL.md 在包根）
│   ├── publish.py                   # 提交到 skillbay quick 接口
│   ├── publish_full.py              # 提交完整包 + before/after 实证（审核主路径）
│   ├── publish_indexers.py          # 公开仓库后一键提交索引型渠道
│   └── publish_clawhub.sh           # ClawHub 一键发布（已钉死注册地址）
├── evidence/examples.json           # 审核用 before/after 证据
├── evidence/submission-receipts.json# 全部提交回执
└── dist/*.zip                       # 打包产物
```

## 本地校验与打包

```bash
python3 scripts/preflight.py                 # 规范 / 安全 / 语法体检
python3 scripts/build_package.py             # 生成 dist/<name>.zip
```

体检结果：**4 个技能，0 ERROR，0 WARN**；4 个附带脚本均已用样例输入实测通过。

## 安装单个技能

```bash
# 从本仓库本地安装
npx skills add ./skills/owasp-api-security-review
# 或手动复制到 Agent 的技能目录
cp -r skills/owasp-api-security-review ~/.claude/skills/
```

## 上架步骤

1. **公开仓库后（自动索引型）**：把本目录推到 GitHub，设置 topics：`agent-skills`、`claude-skills`、`skill-md`、`owasp`、`pytest`、`sql`。skills.sh / SkillsMP / claude-plugins.dev 会自动收录。
2. **无需账号提交（skillbay.sh）**：完整包 + before/after 实证是审核主路径，先 dry-run 再 `--confirm`
   ```bash
   python3 scripts/publish_full.py --name "你的署名" --email "you@example.com" --confirm
   ```
   付费技能需先通过审核并获得卖家邀请、绑定 Stripe 后设置价格。
3. **公开仓库后一键提交索引型渠道**：
   ```bash
   python3 scripts/publish_indexers.py --repo https://github.com/<owner>/<repo> --confirm
   ```
4. **ClawHub（需本人设备码授权）**：
   ```bash
   npm i -g clawhub && clawhub login
   bash scripts/publish_clawhub.sh
   ```
   注意：ClawHub 采用 MIT-0，**不支持付费技能**。
4. **付费市场**：Agensi（70/30，$5–25）、AISkillDB（20% 佣金）需注册卖家账户后提交。

> 上架前请把 `LICENSE` 中的版权人、`marketplace.json` 中的 owner 替换为你的真实署名与仓库地址。
