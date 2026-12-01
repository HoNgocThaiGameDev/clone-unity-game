#!/usr/bin/env python3
"""So ảnh bản gốc và bản Unity theo vùng, xuất số đo và ảnh khác biệt.

Dùng:
  python3 image_diff.py <gốc.png> <unity.png> <thư-mục-ra> [--crop x,y,w,h] [--region tên:x,y,w,h ...]
                        [--resize] [--threshold 16] [--max-diff-ratio 0.01]

--crop     cắt cả hai ảnh trước khi so (bỏ khung giả lập, thanh hệ thống). Tọa độ theo ảnh gốc.
--region   vùng cần đo riêng (góc khung, thanh tiến trình, nút...). Lặp lại được. Tọa độ sau --crop.
--resize   co ảnh Unity về kích thước ảnh gốc nếu khác nhau (ghi rõ trong báo cáo vì làm đổi pixel).
--threshold        chênh lệch kênh tối đa (0-255) để coi một pixel là giống.
--max-diff-ratio   tỷ lệ pixel khác tối đa để vùng được đánh dấu "khớp". Đây chỉ là gợi ý;
                   ngưỡng thật lấy theo dự án hoặc người dùng chốt.

Kết quả: report.json, diff.png (pixel khác tô đỏ trên ảnh gốc làm mờ), side_by_side.png,
và crop từng vùng ở tỷ lệ 1:1 để đính vào hồ sơ.
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops
except ImportError:
    sys.exit("Thiếu Pillow: pip install Pillow")


def box(spec: str):
    x, y, w, h = (int(v) for v in spec.split(","))
    return (x, y, x + w, y + h)


def measure(a: Image.Image, b: Image.Image, threshold: int):
    diff = ImageChops.difference(a, b).convert("L")
    mask = diff.point(lambda v: 255 if v > threshold else 0)
    total = a.width * a.height
    changed = total - mask.histogram()[0]
    bbox = mask.getbbox()
    hist = diff.histogram()
    mean = sum(i * c for i, c in enumerate(hist)) / max(total, 1)
    return {"pixels": total, "changed": changed, "changed_ratio": round(changed / max(total, 1), 6),
            "mean_abs_diff": round(mean, 3), "changed_bbox": list(bbox) if bbox else None}, mask


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("unity")
    ap.add_argument("out")
    ap.add_argument("--crop")
    ap.add_argument("--region", action="append", default=[])
    ap.add_argument("--resize", action="store_true")
    ap.add_argument("--threshold", type=int, default=16)
    ap.add_argument("--max-diff-ratio", type=float, default=0.01)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    a = Image.open(args.original).convert("RGB")
    b = Image.open(args.unity).convert("RGB")
    notes = []

    if args.crop:
        c = box(args.crop)
        a, b = a.crop(c), b.crop(c)
        notes.append(f"đã crop {args.crop} trên cả hai ảnh")
    if a.size != b.size:
        if not args.resize:
            sys.exit(f"Kích thước khác nhau {a.size} vs {b.size}; capture lại cùng viewport hoặc dùng --resize")
        notes.append(f"đã resize ảnh Unity {b.size} -> {a.size}; số đo pixel chỉ mang tính tham khảo")
        b = b.resize(a.size, Image.LANCZOS)

    whole, mask = measure(a, b, args.threshold)
    report = {"original": args.original, "unity": args.unity, "size": list(a.size), "threshold": args.threshold,
              "max_diff_ratio": args.max_diff_ratio, "notes": notes, "whole": whole, "regions": {}}

    overlay = Image.blend(a, Image.new("RGB", a.size, "white"), 0.6)
    overlay.paste(Image.new("RGB", a.size, (255, 0, 0)), mask=mask)
    overlay.save(out / "diff.png")
    sbs = Image.new("RGB", (a.width * 2, a.height))
    sbs.paste(a, (0, 0))
    sbs.paste(b, (a.width, 0))
    sbs.save(out / "side_by_side.png")

    for spec in args.region:
        name, _, coords = spec.partition(":")
        r = box(coords)
        ra, rb = a.crop(r), b.crop(r)
        stats, _ = measure(ra, rb, args.threshold)
        stats["box"] = coords
        stats["match"] = stats["changed_ratio"] <= args.max_diff_ratio
        report["regions"][name] = stats
        ra.save(out / f"{name}_original.png")
        rb.save(out / f"{name}_unity.png")

    (out / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(json.dumps({"whole": whole, "regions": {k: {"changed_ratio": v["changed_ratio"], "match": v["match"]}
                                                  for k, v in report["regions"].items()}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
