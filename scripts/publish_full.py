#!/usr/bin/env python3
"""通过 skillbay.sh 完整提交接口上传：单顶层目录 zip 包 + before/after 实证。

相比 quick 接口，完整接口把 worked examples 作为首要审核信号，并附完整技能包
（SKILL.md + scripts + references）。默认 dry-run，必须 --confirm 才真正发送。

专业背景字段只填写可核验的工程事实与技能内真实规则，不虚构个人从业经历。
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
import zipfile

ENDPOINT = "https://skillbay.sh/api/v1/submissions"

META = {
    "owasp-api-security-review": {
        "title": "OWASP API Security Review",
        "summary": "OWASP API Top 10 分级审查，精确定位 BOLA/BFLA 并给出修复与门禁结论",
        "category": "coding",
        "specialty": "OWASP API1/BOLA 与 API5/BFLA 授权缺陷的静态审查与修复",
        "frequency": "按 OWASP API Security Top 10 (2023) 全 10 类逐条编排检测规则，并在样例接口上逐条实测",
        "credibility": (
            "通用审查最容易把「已登录」等同于「已授权」，漏掉 BOLA：@app.get('/orders/{order_id}') "
            "配 Depends(get_current_user) 却只按 Order.id 过滤，登录用户可遍历他人订单。本技能强制区分"
            "认证与对象级授权，要求补 user_id 归属过滤、查不到返回 404 而非 403 以防资源枚举，并给出"
            "跨用户令牌的验证用例。另一类常见误判是把 CORS 通配符与凭据配置分开看、把限流缺失当成确定"
            "漏洞而非需核查网关的提示项；技能对 Critical/High/Medium/Low 与门禁结论做了明确分级，"
            "附带只读 scan_api.py 输出文件与行号，避免凭印象给出泛泛建议。"
        ),
        "proofLinks": "https://owasp.org/API-Security/editions/2023/en/0x11-t10/\nhttps://agentskills.io/specification",
    },
    "pytest-contract-tests": {
        "title": "Pytest Contract Tests",
        "summary": "契约矩阵 + fixture 作用域规范，专治「假通过」测试与共享状态污染",
        "category": "coding",
        "specialty": "pytest 契约测试设计与无效断言/宽作用域 fixture 静态体检",
        "frequency": "围绕 6 类无效测试反模式编排 AST 静态规则，并用样例测试文件实测命中",
        "credibility": (
            "通用写法最大的坑是 assert result 这类真值断言：对返回 0、空列表、False 都会误判通过，"
            "而且不校验副作用。本技能要求按「正常+边界+异常」契约矩阵断言行为而非实现，mock 只注入"
            "不可控的网关/时钟边界；同时通过 AST 检查 session/module 级可写 fixture、裸 except、"
            "time.sleep、无断言测试等反模式。通用审查常把覆盖率当质量指标，本技能把「能否让错误实现"
            "失败」作为唯一判据，并给出可直接运行的参数化用例。"
        ),
        "proofLinks": "https://docs.pytest.org/en/stable/how-to/fixtures.html\nhttps://agentskills.io/specification",
    },
    "release-notes-from-diff": {
        "title": "Release Notes From Diff",
        "summary": "Conventional Commits → CHANGELOG / PR 描述，破坏性变更强制置顶",
        "category": "coding",
        "specialty": "Conventional Commits 解析与面向用户的破坏性变更发布说明编排",
        "frequency": "覆盖 feat/fix/refactor/perf/docs/chore 等提交类型与 BREAKING CHANGE 标记，并在样例提交日志上实测",
        "credibility": (
            "通用做法直接把 git log 原样贴进 CHANGELOG，把内部 refactor 与用户可见变更混在一起，"
            "且把删除响应字段这类破坏性变更埋在列表中间。本技能强制先输出「迁移指南 / 破坏性变更」"
            "再列新增与修复，按对用户的影响面而非代码改动量排序；解析脚本识别 feat!、"
            "BREAKING CHANGE: 脚注与 scope，忽略纯构建/格式提交，并生成可直接用于 PR 的描述。"
        ),
        "proofLinks": "https://www.conventionalcommits.org/en/v1.0.0/\nhttps://keepachangelog.com/en/1.1.0/",
    },
    "sql-query-guard": {
        "title": "SQL Query Guard",
        "summary": "索引失效 6 模式 + NULL 陷阱 + 危险 DML 阻断 + EXPLAIN 验证点",
        "category": "coding",
        "specialty": "SQL 查询索引失效识别与无 WHERE / 无事务危险 DML 拦截",
        "frequency": "按 6 类索引失效模式、3 类 NULL 逻辑陷阱与 2 类危险 DML 规则编排静态分析并实测",
        "credibility": (
            "通用审查常只看 SQL 语法是否正确，放过 DATE(created_at) = '...'、前导 LIKE '%abc'、"
            "隐式类型转换、对索引列做运算等导致索引失效的写法，也容易忽略 NOT IN 遇到 NULL 时"
            "整集返回空、以及 UPDATE/DELETE 缺 WHERE 或 LIMIT 的线上事故。本技能给出每类模式的"
            "可重写形式，要求用 EXPLAIN 核对 type/key/rows（而不只看能否跑出结果），并对危险 DML"
            "默认阻断、要求先 SELECT 验证影响行数再在事务中执行。"
        ),
        "proofLinks": "https://dev.mysql.com/doc/refman/8.0/en/explain.html\nhttps://agentskills.io/specification",
    },
}


def build_multipart(fields, zip_path):
    boundary = "----SkillForgeFull" + uuid.uuid4().hex
    parts = []
    for key, value in fields.items():
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n".encode("utf-8")
        )
    with open(zip_path, "rb") as fh:
        data = fh.read()
    parts.append(
        (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
         f"filename=\"{os.path.basename(zip_path)}\"\r\nContent-Type: application/zip\r\n\r\n").encode("utf-8")
        + data + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def make_single_root_zip(skill_dir, slug, out_path):
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(skill_dir):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for name in sorted(files):
                full = os.path.join(root, name)
                rel = os.path.relpath(full, skill_dir)
                zf.write(full, os.path.join(slug, rel))


def submit(fields, zip_path, dry_run):
    body, content_type = build_multipart(fields, zip_path)
    if dry_run:
        print("[DRY RUN] POST", ENDPOINT)
        print(json.dumps(fields, ensure_ascii=False, indent=2)[:1200])
        print("zip:", zip_path, f"({len(body)} bytes multipart)")
        return 0
    req = urllib.request.Request(
        ENDPOINT, data=body, method="POST",
        headers={"Content-Type": content_type, "Accept": "application/json", "User-Agent": "skill-forge/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            print(resp.status, resp.read().decode("utf-8", errors="replace"))
            return 0
    except urllib.error.HTTPError as exc:
        print("HTTP", exc.code, exc.read().decode("utf-8", errors="replace"), file=sys.stderr)
        return 1
    except Exception as exc:
        print("ERR", type(exc).__name__, exc, file=sys.stderr)
        return 1


def main():
    ap = argparse.ArgumentParser(description="完整提交技能包与 before/after 实证到 skillbay.sh")
    ap.add_argument("--name", required=True)
    ap.add_argument("--email", required=True)
    ap.add_argument("--price", default="0")
    ap.add_argument("--only", default="")
    ap.add_argument("--confirm", action="store_true")
    ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--workdir", default="/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1da6-b70ae338c000/fullpkg")
    args = ap.parse_args()

    os.makedirs(args.workdir, exist_ok=True)
    with open(os.path.join(args.repo, "evidence", "examples.json"), encoding="utf-8") as fh:
        examples = json.load(fh)
    by_skill = {}
    for ex in examples:
        by_skill.setdefault(ex["skill"], []).append(
            {k: v for k, v in ex.items() if k in ("prompt", "without", "with", "notes", "model")}
        )

    selected = set(args.only.split(",")) if args.only else set(META)
    failed = 0
    for slug in sorted(selected):
        meta = META[slug]
        skill_dir = os.path.join(args.repo, "skills", slug)
        zip_path = os.path.join(args.workdir, slug + ".zip")
        make_single_root_zip(skill_dir, slug, zip_path)
        fields = {
            "title": meta["title"],
            "summary": meta["summary"],
            "description": (
                f"{meta['summary']}。遵循 agentskills.io 规范，零第三方依赖、不联网、只读、"
                "不执行被分析代码；包含 SKILL.md、references 与可执行静态分析脚本，"
                "已通过上架体检（0 ERROR / 0 WARN）与样例实测。此条为完整包 + before/after 实证提交，"
                "补充此前仅含 SKILL.md 的 quick 提交。"
            ),
            "category": meta["category"],
            "price": args.price,
            "contactName": args.name,
            "contactEmail": args.email,
            "specialty": meta["specialty"],
            "frequency": meta["frequency"],
            "credibility": meta["credibility"],
            "proofLinks": meta["proofLinks"],
            "examples": json.dumps(by_skill.get(slug, []), ensure_ascii=False),
            "notes": (
                f"完整包提交（{slug}）：zip 内含单一顶层目录与 SKILL.md，附同 prompt 的 "
                "before/after 实证。公开 GitHub 仓库尚未推送，proofLinks 提供所依据的官方规范与标准文档。"
            ),
        }
        print(f"=== {slug} ===")
        failed += submit(fields, zip_path, dry_run=not args.confirm)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
