# 全网技能需求调研与选品依据

> 调研时间：2026-12-26 · 面向「AI Agent 技能包（SKILL.md / Agent Skills）」市场，兼顾招聘侧技能需求

## 一、市场大盘：仍在高速扩张，但头部效应极强

| 指标 | 数据 | 来源 |
|---|---|---|
| 全平台技能总量 | 2026 年 1 月约 14,000 → 7 月 25,000+ | [The State of AI Skills: Mid-2026](https://aiskill.market/blog/the-state-of-ai-skills-mid-2026) |
| ClawHub | 13,700 → 18,500（+35%） | 同上 |
| Claude Code Skills | 2,100 → 4,200（+100%） | 同上 |
| Cursor Extensions | 1,800 → 3,100（+72%） | 同上 |
| 企业采用 | 40% 的 Fortune 500 已内部部署自定义技能 | 同上 |
| 安装分布 | 中位数 47 次，均值 2,300 次；Top 100（0.4%）占约 60% 安装量 | 同上 |
| skills.sh 目录 | 87,000+ 技能包、91,000+ 安装（2026-01 Vercel 推出 skills CLI 后） | [How to Sell AI Agent Skills](https://speka.info/blog/how-to-sell-a-skill-md-on-agensi-earn-real-money) |
| AI Skill Market | 4,600+ 技能、58 个认证发布者（2026-12） | [AI Skill Market](https://aiskill.market/) |

**结论**：不是"技能太多没机会"，而是**泛泛的通用技能已饱和，细分、有明确观点、可验证的技能仍有缺口**。中位数 47 次安装意味着绝大多数上架技能无人问津，选品比数量重要。

## 二、需求热点：哪些技能在被真金白银地找

### 技能市场品类（2026 年中）

- 存量最大：代码质量与审查 **28%**、开发工作流 **22%**
- 增速最快（同比）：**安全分析 +180%**、**文档生成 +150%**、**数据分析 +120%**
- 企业集成 TOP5 中出现了「AI 打电话」类技能（PollyReach、Agent Phone Call），邮件与 SaaS 集成稳定高频
- 出现 **Skill Stack** 趋势：可组合的技能组（审查 + 安全 + 文档）比单技能更有企业价值

### 真正卖得动的五类（付费市场实证）

来自 [Agensi 创作者指南](https://www.agensi.io/learn/sell-ai-agent-skills-creator-guide) 与 [AI Skills Monetization 知识库](https://github.com/moonlight-lupin/agent-skills/blob/main/research/deep-research/references/skills-monetization.md)：

1. **测试技能**（框架专属：pytest fixtures、Jest 异步）
2. **代码审查技能**（OWASP 安全、团队规范）
3. **框架脚手架**（Next.js、Django、FastAPI 带明确默认配置）
4. **DevOps 技能**（Dockerfile、GitHub Actions、K8s manifest）
5. **文档技能**（PR 描述、changelog、团队文风）

> 核心规律：**"卖的是判断力，不是 prompt 包装"**。编码具体观点、需要多轮提示才能提取出来的经验才卖得掉；简单 prompt wrapper、与官方能力重叠、带不明外部依赖的技能卖不动。

### 招聘侧技能需求（交叉验证）

[Agentic AI Jobs Index](https://www.getreadyforagents.com/jobs/skills)（截至 2026-12-21，1,590 个开放岗位）：Python 40%、Cloud 27%、MCP 23%、TypeScript 19%、Kubernetes 14%、RAG 13%、Evals 11%、Multi-agent 11%。

[Second Talent / Stack Overflow 2025 数据](https://www.secondtalent.com/resources/most-in-demand-ai-engineering-skills-and-salary-ranges)：AI 技能岗位薪酬溢价 **62%**（PwC 2026，27 国超 10 亿条招聘广告）；Agent 编排（LangGraph）中位年薪 **$209,500**，对比全美开发者 $154,765。[ForgeCoach Index](https://forgecoach.ai/forge-index)（2026-12-14）显示 **AI Output Quality Control** 与 **AI Ethics & Governance** 为快速上升项，而 Vibe Coding、Rapid Prototyping 在贬值——**质量与治理方向更抗跌**。

## 三、选品：从"高需求 × 高增速 × 可验证交付"里挑了 4 个

| 技能 | 对应需求信号 | 差异化（为什么不撞车） |
|---|---|---|
| `owasp-api-security-review` | 安全分析 +180%、代码审查占 28%、AI 治理上升 | 聚焦 API 层 OWASP Top 10，带 BOLA/BFLA 判断规则 + 只读扫描脚本 + 门禁结论，不是泛泛"检查漏洞" |
| `pytest-contract-tests` | 测试技能付费榜第 1 | 契约矩阵 + fixture 作用域规则 + 测试质量静态体检，专治"假通过"测试 |
| `release-notes-from-diff` | 文档生成 +150% | 从 Conventional Commits 到 Keep a Changelog，自动识别破坏性变更并给迁移提示 |
| `sql-query-guard` | 数据分析 +120%、质量治理上升 | 索引失效 6 种模式 + NULL 语义正确性 + 危险 DML 阻断，输出可执行 EXPLAIN 验证点 |

四个技能全部：**零第三方依赖、不联网、只读、不执行被分析代码、纯文本 + Python 标准库**，便于通过商店安全审计（skillstore.io 对含脚本技能会追加安全审计）。

## 四、变现现实：先把预期摆正

| 模式 | 实测数据 | 来源 |
|---|---|---|
| 单次买断 | 转化 <2%，维护负担高，用户默认技能应免费 | [State of AI Skills](https://aiskill.market/blog/the-state-of-ai-skills-mid-2026) |
| 订阅包 | 转化 5-8%，收入可预测，当前对个人创作者最优 | 同上 |
| 企业许可 | 单创作者收入最高，但销售周期与售后要求最高 | 同上 |
| Agensi | 70/30 分成，$5–25 定价，头部 $500–3,000/月，**中位数 <$50/月**，首笔销售通常第 2–3 个月 | [Agensi 指南](https://www.agensi.io/learn/sell-ai-agent-skills-creator-guide) / [Speka](https://speka.info/blog/how-to-sell-a-skill-md-on-agensi-earn-real-money) |
| AISkillDB | 20% 佣金、EUR 定价、15 天结算等待期、需审核 | [AISkillDB 出售页](https://aiskilldb.com/zh/sell) |
| ClawHub | **MIT-0 免费发布，明确不支持付费技能或按技能定价** | [ClawHub CLI 文档](https://docs.openclaw.ai/zh-CN/clawhub/cli) |

**现实结论**：靠上架 4 个免费技能"娶媳妇"不现实；合理路径是**免费渠道铺安装量 → 用技能作为能力证明承接企业定制/审计服务 → 或把专精技能打包成订阅/企业许可**。收入高度集中在头部 10%。

## 五、上架渠道形态对照（决定哪些能自动化）

| 形态 | 提交动作 | 代表渠道 | 能否自动 |
|---|---|---|---|
| 仓库自动索引 | `skills/<name>/SKILL.md` + topics + marketplace.json | skills.sh、SkillsMP、claude-plugins.dev | ✅ 需公开 GitHub 仓库 |
| 公开提交接口 | HTTP POST（无需账号） | [skillbay.sh](https://skillbay.sh/help)（`/api/v1/submissions`）、skillstore.io | ✅ 需联系邮箱 |
| GitHub PR | fork → 加文件 → PR | buildwithclaude、社区 registry | ✅ 需 GitHub 账号 |
| 登录式 CLI | 登录后发布 | ClawHub、Tank、Cow Skill Hub | ⚠️ 需本人授权 |
| 平台托管 | 用平台方言重写 | 扣子 Coze、智谱 AgentMore、GPT Store | ❌ 属于另一个开发项目 |

本仓库已按第 1 类布局组织，并产出第 2 类所需的 zip 包与 before/after 证据。真正发布只需**公开仓库 URL 或联系邮箱 + 本人授权**。
