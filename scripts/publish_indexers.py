#!/usr/bin/env python3
"""推送公开 GitHub 仓库后，一键提交到已经实测的免账号索引型渠道。

用法：
    python3 scripts/publish_indexers.py --repo https://github.com/<owner>/<repo> --confirm

默认 dry-run。只调用本轮/上轮实测有公开 POST 接口的渠道，不编造未验证端点。
"""
import argparse
import json
import sys
import urllib.error
import urllib.request

NOTES = (
    "Agent Skills 仓库：4 个细分技能（owasp-api-security-review / pytest-contract-tests / "
    "release-notes-from-diff / sql-query-guard），遵循 agentskills.io 规范，"
    "skills/<name>/SKILL.md 布局；零第三方依赖、不联网、只读、不执行被分析代码；"
    "附带可执行静态分析脚本与 before/after 证据，上架体检 0 ERROR / 0 WARN。"
)

CHANNELS = {
    "skillstore.io": {
        "url": "https://skillstore.io/api/submit",
        "body": lambda repo, slug: {"github_url": repo, "notes": NOTES, "notify_via_github": False},
    },
    "skillsmd.dev": {
        "url": "https://skillsmd.dev/api/submit",
        "body": lambda repo, slug: {"repo": slug, "notes": NOTES},
    },
}


def post_json(url, body, dry_run):
    if dry_run:
        print("[DRY RUN] POST", url, json.dumps(body, ensure_ascii=False))
        return 0
    req = urllib.request.Request(
        url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "skill-forge/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(resp.status, resp.read().decode("utf-8", errors="replace")[:500])
            return 0
    except urllib.error.HTTPError as exc:
        print("HTTP", exc.code, exc.read().decode("utf-8", errors="replace")[:500], file=sys.stderr)
        return 1
    except Exception as exc:
        print("ERR", type(exc).__name__, exc, file=sys.stderr)
        return 1


def main():
    ap = argparse.ArgumentParser(description="提交公开 GitHub 仓库到索引型技能目录")
    ap.add_argument("--repo", required=True, help="https://github.com/<owner>/<repo>")
    ap.add_argument("--confirm", action="store_true")
    args = ap.parse_args()
    slug = args.repo.rstrip("/").rsplit("/", 2)[-2] + "/" + args.repo.rstrip("/").rsplit("/", 1)[-1]
    if not args.repo.startswith("https://github.com/"):
        print("错误：请传原始 GitHub URL（不要用镜像地址）", file=sys.stderr)
        return 1
    failed = 0
    for name, ch in CHANNELS.items():
        print("===", name, "===")
        failed += post_json(ch["url"], ch["body"](args.repo, slug), dry_run=not args.confirm)
    print("提示：skills.sh 用 npx skills add <owner>/<repo> 播种安装量；"
          "skills.re 与 agentskills.in 在 /submit 页面粘贴仓库 URL（免账户）。")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
