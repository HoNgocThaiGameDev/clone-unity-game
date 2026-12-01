#!/usr/bin/env python3
"""Kiểm tra link trong skill: file đích phải tồn tại, không dùng anchor tới file .md cục bộ.

Dùng:  python3 scripts/check_skill_links.py      (chạy ở thư mục gốc skill)
Trả về mã 1 nếu có lỗi.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def main() -> int:
    problems = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        in_code = False
        for n, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
            if in_code:
                continue
            for target in LINK.findall(line):
                if re.match(r"^[a-z]+:", target):
                    continue  # http(s), mailto...
                path, _, anchor = target.partition("#")
                where = f"{md.relative_to(ROOT)}:{n}"
                if anchor and (path == "" or path.endswith(".md")):
                    problems.append(f"{where}: link anchor '{target}' dễ gãy; dùng tên file kèm (mục \"...\")")
                if path and not (md.parent / path).resolve().exists():
                    problems.append(f"{where}: không tìm thấy '{path}'")
    for p in problems:
        print(p)
    print(f"{len(problems)} lỗi")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
