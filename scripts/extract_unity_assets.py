#!/usr/bin/env python3
"""Kiểm kê và trích xuất Unity asset từ APK/bundle bằng UnityPy.

Dùng:
  python3 -I extract_unity_assets.py <đầu-vào> <thư-mục-ra> [--types Sprite,Texture2D,TextAsset,MonoBehaviour] [--list-only]

<đầu-vào> có thể là file .apk/.xapk, một bundle hoặc thư mục đã giải nén. Script
làm việc trên đường dẫn được truyền vào và chỉ ghi vào <thư-mục-ra>.

Kết quả:
  <thư-mục-ra>/inventory.csv   mỗi object một dòng: container, file nguồn, path_id, type, tên, file xuất
  <thư-mục-ra>/sprites/...     PNG của Sprite/Texture2D, kèm <tên>.sprite.json chứa rect, pivot, border, PPU
  <thư-mục-ra>/text/...        TextAsset
  <thư-mục-ra>/typetree/...    MonoBehaviour còn typetree, dạng JSON. Bản build thường strip typetree:
                               các dòng đó ghi exported=typetree-stripped; cần Cpp2IL/assembly để đọc.

PNG không chứa cấu hình Sprite; dùng file .sprite.json để nhập lại border (trái, dưới, phải, trên) trong Unity.
Chạy với `python3 -I` khi đầu vào là file tải về, để không nạp module lạ từ thư mục hiện tại.
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

try:
    import UnityPy
except ImportError:
    sys.exit("Thiếu UnityPy: pip install UnityPy")

DEFAULT_TYPES = ["Sprite", "Texture2D", "TextAsset", "MonoBehaviour"]


def safe(name: str) -> str:
    return re.sub(r"[^\w.\-]+", "_", name or "unnamed")[:120]


def plain(value):
    """Đổi Rectf/Vector2f/Vector4f... của UnityPy thành dict số để ghi JSON."""
    if isinstance(value, (int, float, str)) or value is None:
        return value
    fields = {k: getattr(value, k) for k in ("x", "y", "z", "w", "width", "height") if hasattr(value, k)}
    return {k: v for k, v in fields.items() if isinstance(v, (int, float))} or str(value)


def sprite_meta(data) -> dict:
    meta = {}
    for key in ("m_Rect", "m_Pivot", "m_Border", "m_PixelsToUnits", "m_Offset"):
        value = getattr(data, key, None)
        if value is not None:
            meta[key.removeprefix("m_")] = plain(value)
    # Border trong Unity: x=trái, y=dưới, z=phải, w=trên (pixel nguồn).
    border = meta.get("Border")
    if isinstance(border, dict):
        meta["BorderLBRT"] = [border.get("x"), border.get("y"), border.get("z"), border.get("w")]
    return meta


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument("--types", default=",".join(DEFAULT_TYPES))
    ap.add_argument("--list-only", action="store_true", help="chỉ ghi inventory.csv, không xuất file")
    args = ap.parse_args()

    wanted = {t.strip() for t in args.types.split(",") if t.strip()}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    env = UnityPy.load(args.source)
    rows, errors = [], []

    for obj in env.objects:
        type_name = obj.type.name
        if type_name not in wanted:
            continue
        container = getattr(obj, "container", None) or ""
        source_file = getattr(obj.assets_file, "name", "")
        row = {"container": container, "source_file": source_file, "path_id": obj.path_id,
               "type": type_name, "name": "", "exported": ""}
        try:
            if type_name == "MonoBehaviour":
                # Bản build thường strip typetree; khi đó cần Cpp2IL/assembly để đọc, không coi là lỗi parser.
                if not (obj.serialized_type and obj.serialized_type.nodes):
                    row["exported"] = "typetree-stripped"
                    rows.append(row)
                    continue
                tree = obj.read_typetree()
                row["name"] = tree.get("m_Name", "")
                if not args.list_only:
                    target = out / "typetree" / f"{safe(row['name'])}_{obj.path_id}.json"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(json.dumps(tree, indent=2, ensure_ascii=False, default=str))
                    row["exported"] = str(target.relative_to(out))
                rows.append(row)
                continue
            data = obj.read()
            name = getattr(data, "m_Name", "") or getattr(data, "name", "")
            row["name"] = name
            if not args.list_only:
                stem = f"{safe(name)}_{obj.path_id}"
                if type_name in ("Sprite", "Texture2D"):
                    target = out / "sprites" / safe(source_file) / f"{stem}.png"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    data.image.save(target)
                    if type_name == "Sprite":
                        target.with_suffix(".sprite.json").write_text(
                            json.dumps(sprite_meta(data), indent=2, ensure_ascii=False))
                    row["exported"] = str(target.relative_to(out))
                elif type_name == "TextAsset":
                    target = out / "text" / f"{stem}.bytes"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    script = data.m_Script
                    target.write_bytes(script.encode("utf-8", "surrogateescape") if isinstance(script, str) else bytes(script))
                    row["exported"] = str(target.relative_to(out))
        except Exception as exc:  # parser có thể hụt với một số type; ghi lại thay vì dừng
            errors.append(f"{source_file}:{obj.path_id} {type_name}: {exc}")
        rows.append(row)

    with open(out / "inventory.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["container"])
        writer.writeheader()
        writer.writerows(rows)
    if errors:
        (out / "errors.txt").write_text("\n".join(errors), encoding="utf-8")

    stripped = sum(1 for r in rows if r["exported"] == "typetree-stripped")
    print(f"UnityPy {getattr(UnityPy, '__version__', '?')}: {len(rows)} object, {len(errors)} lỗi, "
          f"{stripped} MonoBehaviour không có typetree -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
