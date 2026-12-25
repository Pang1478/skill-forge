#!/usr/bin/env python3
"""上架体检：检查 Agent Skills 规范、目录布局、LICENSE 与安全边界。

只读；报 ERROR 时不要提交到任何市场。
"""
import argparse
import json
import os
import py_compile
import re
import sys
import tempfile

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DANGEROUS = [
    (r"\bcurl\b[^|\n]*\|\s*(?:ba)?sh", "curl|bash 管道安装"),
    (r"\bsubprocess\.(?:Popen|call|run)\b", "子进程调用"),
    (r"\bos\.system\(", "系统命令执行"),
    (r"\beval\(", "eval 动态执行"),
    (r"\bexec\(", "exec 动态执行"),
    (r"\b(?:requests|urllib|httpx|socket)\b", "网络访问"),
    (r"\bshutil\.rmtree\b", "递归删除"),
]
BINARY_EXT = {".pyc", ".so", ".dll", ".exe", ".png", ".jpg", ".zip", ".woff", ".woff2", ".pdf"}


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return None, "缺少 YAML frontmatter"
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, "frontmatter 未闭合"
    block = text[4:end]
    meta = {}
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", line)
        if not m:
            continue  # 忽略嵌套缩进行（metadata 子键）
        meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return meta, None


def check_skill(skill_dir, repo_root):
    issues = []
    name = os.path.basename(skill_dir.rstrip("/"))
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        return [{"level": "ERROR", "message": "缺少 SKILL.md"}]
    with open(skill_md, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    meta, err = parse_frontmatter(text)
    if err:
        issues.append({"level": "ERROR", "message": err})
    else:
        if meta.get("name") != name:
            issues.append({"level": "ERROR", "message": f"frontmatter name='{meta.get('name')}' 与目录名 '{name}' 不一致"})
        if not NAME_RE.match(meta.get("name", "")):
            issues.append({"level": "ERROR", "message": "name 不符合小写字母/数字/连字符规范"})
        desc = meta.get("description", "")
        if not desc or len(desc) > 1024:
            issues.append({"level": "ERROR", "message": "description 缺失或超过 1024 字符"})
        if len(desc) < 40:
            issues.append({"level": "WARN", "message": "description 过短，建议补充触发关键词"})
    lines = text.count("\n") + 1
    if lines > 500:
        issues.append({"level": "WARN", "message": f"SKILL.md 共 {lines} 行，建议将细节下沉到 references/"})
    for dirpath, dirnames, filenames in os.walk(skill_dir):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for fn in filenames:
            rel = os.path.relpath(os.path.join(dirpath, fn), skill_dir)
            ext = os.path.splitext(fn)[1].lower()
            if ext in BINARY_EXT or fn in (".DS_Store", "LICENSE") or fn.startswith("."):
                issues.append({"level": "ERROR", "message": f"含不允许的文件: {rel}"})
            if ext in (".py", ".sh", ".js", ".ts"):
                with open(os.path.join(dirpath, fn), "r", encoding="utf-8", errors="replace") as fh:
                    content = fh.read()
                for pattern, label in DANGEROUS:
                    if re.search(pattern, content):
                        issues.append({"level": "WARN", "message": f"{rel} 含 {label}，需在提交备注中说明"})
                if ext == ".py":
                    try:
                        with tempfile.NamedTemporaryFile(suffix=".pyc", delete=True) as tmp:
                            py_compile.compile(os.path.join(dirpath, fn), cfile=tmp.name, doraise=True)
                    except py_compile.PyCompileError as exc:
                        issues.append({"level": "ERROR", "message": f"{rel} 语法错误: {exc}"})
    lic = os.path.join(repo_root, "LICENSE")
    if not os.path.isfile(lic) or "MIT License" not in open(lic, encoding="utf-8").read():
        issues.append({"level": "ERROR", "message": "仓库根目录缺少 MIT LICENSE"})
    return issues


def main():
    ap = argparse.ArgumentParser(description="Agent Skills 上架前体检")
    ap.add_argument("repo", nargs="?", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = ap.parse_args()
    skills_root = os.path.join(args.repo, "skills")
    if not os.path.isdir(skills_root):
        print("未找到 skills/ 目录", file=sys.stderr)
        return 2
    mp = os.path.join(args.repo, ".claude-plugin", "marketplace.json")
    repo_issues = []
    if not os.path.isfile(mp):
        repo_issues.append({"level": "WARN", "message": "缺少 .claude-plugin/marketplace.json"})
    else:
        try:
            json.load(open(mp, encoding="utf-8"))
        except json.JSONDecodeError as exc:
            repo_issues.append({"level": "ERROR", "message": f"marketplace.json 非法: {exc}"})
    results = {}
    for entry in sorted(os.listdir(skills_root)):
        path = os.path.join(skills_root, entry)
        if os.path.isdir(path):
            results[entry] = check_skill(path, args.repo)
    total_error = sum(1 for v in results.values() for i in v if i["level"] == "ERROR")
    total_warn = sum(1 for v in results.values() for i in v if i["level"] == "WARN") + len(repo_issues)
    if args.format == "json":
        print(json.dumps({"repo": args.repo, "errors": total_error, "warnings": total_warn,
                          "skills": results, "repoIssues": repo_issues}, ensure_ascii=False, indent=2))
    else:
        print(f"# 上架体检：{len(results)} 个技能 · ERROR {total_error} · WARN {total_warn}\n")
        for name, issues in results.items():
            print(f"## {name}")
            if not issues:
                print("- 通过，无问题")
            for i in issues:
                print(f"- [{i['level']}] {i['message']}")
            print()
        if repo_issues:
            print("## 仓库级")
            for i in repo_issues:
                print(f"- [{i['level']}] {i['message']}")
    return 1 if total_error else 0


if __name__ == "__main__":
    sys.exit(main())
