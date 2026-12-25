#!/usr/bin/env python3
"""为每个技能生成上架 zip 包：SKILL.md 位于压缩包根目录。"""
import argparse
import os
import sys
import zipfile

SKIP = {"__pycache__", ".git", ".DS_Store"}


def build(skill_dir, out_dir):
    name = os.path.basename(skill_dir.rstrip("/"))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{name}.zip")
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(skill_dir):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP)
            for fn in sorted(filenames):
                if fn in SKIP or fn.endswith((".pyc", ".DS_Store")):
                    continue
                full = os.path.join(dirpath, fn)
                arcname = os.path.relpath(full, skill_dir)
                zf.write(full, arcname)
    return out_path


def main():
    ap = argparse.ArgumentParser(description="打包技能为 zip（SKILL.md 在包根）")
    ap.add_argument("repo", nargs="?", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out_dir = args.out or os.path.join(args.repo, "dist")
    skills_root = os.path.join(args.repo, "skills")
    for entry in sorted(os.listdir(skills_root)):
        path = os.path.join(skills_root, entry)
        if os.path.isdir(path) and os.path.isfile(os.path.join(path, "SKILL.md")):
            zp = build(path, out_dir)
            with zipfile.ZipFile(zp) as zf:
                print(f"{os.path.basename(zp)}  ({os.path.getsize(zp)} bytes, {len(zf.namelist())} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
