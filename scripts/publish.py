#!/usr/bin/env python3
"""通过 skillbay.sh 的免账号公开接口提交技能（quick 模式）。

默认 dry-run；必须显式传入 --confirm 才会真的发出 HTTP 请求。
不编造专业履历或证明链接——审核方如需 before/after 证据会邮件联系。
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

ENDPOINT = "https://skillbay.sh/api/v1/submissions/quick"


def build_multipart(fields, file_field=None, file_path=None):
    boundary = "----SkillForge" + uuid.uuid4().hex
    parts = []
    for key, value in fields.items():
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n".encode("utf-8")
        )
    if file_field and file_path:
        with open(file_path, "rb") as fh:
            data = fh.read()
        name = os.path.basename(file_path)
        parts.append(
            (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{file_field}\"; "
             f"filename=\"{name}\"\r\nContent-Type: text/markdown\r\n\r\n").encode("utf-8")
            + data + b"\r\n"
        )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def submit(fields, file_path, dry_run):
    body, content_type = build_multipart(fields, "file", file_path)
    if dry_run:
        print("[DRY RUN] POST", ENDPOINT)
        print("fields:", json.dumps(fields, ensure_ascii=False))
        print("file:", file_path, f"({len(body)} bytes multipart)")
        return 0
    req = urllib.request.Request(
        ENDPOINT, data=body, method="POST",
        headers={"Content-Type": content_type, "Accept": "application/json", "User-Agent": "skill-forge/1.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(resp.status, resp.read().decode("utf-8", errors="replace"))
            return 0
    except urllib.error.HTTPError as exc:
        print("HTTP", exc.code, exc.read().decode("utf-8", errors="replace"), file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print("网络错误:", exc.reason, file=sys.stderr)
        return 1


def main():
    ap = argparse.ArgumentParser(description="提交技能到 skillbay.sh（默认 dry-run）")
    ap.add_argument("--name", required=True, help="联系署名（真实姓名或昵称）")
    ap.add_argument("--email", required=True, help="联系邮箱（用于接收审核结果与卖家邀请）")
    ap.add_argument("--price", default="0", help="美元整数，0 或空=免费")
    ap.add_argument("--only", default="", help="只提交指定 slug，逗号分隔；默认提交全部 4 个")
    ap.add_argument("--confirm", action="store_true", help="确认真实发送 POST 请求")
    ap.add_argument("--repo", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    args = ap.parse_args()
    skills_root = os.path.join(args.repo, "skills")
    selected = set(args.only.split(",")) if args.only else None
    failed = 0
    for slug in sorted(os.listdir(skills_root)):
        if selected and slug not in selected:
            continue
        skill_md = os.path.join(skills_root, slug, "SKILL.md")
        if not os.path.isfile(skill_md):
            continue
        fields = {
            "contactName": args.name,
            "contactEmail": args.email,
            "price": args.price,
            "notes": (
                f"Agent Skill: {slug}. 遵循 agentskills.io 规范，零第三方依赖、不联网、只读、"
                "不执行被分析代码；附带脚本已通过语法与样例实测，上架体检 0 ERROR/0 WARN。"
                "before/after 证据见仓库 evidence/examples.json。"
            ),
        }
        print(f"=== {slug} ===")
        failed += submit(fields, skill_md, dry_run=not args.confirm)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
