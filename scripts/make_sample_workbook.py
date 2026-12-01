#!/usr/bin/env python3
"""Sinh workbook .xlsx mẫu cho Level Editor, chỉ dùng thư viện chuẩn của Python.

Dùng:
  python3 make_sample_workbook.py [out.xlsx]      (mặc định: templates/LevelWorkbook.sample.xlsx)

Sửa SHEETS bên dưới cho đúng schema của game rồi chạy lại. Quy ước:
  - Dòng 1 là tiêu đề cột; tên cột là khóa, importer đọc theo tên, không theo vị trí.
  - Sheet `Levels`: một dòng một level. `LevelId` là khóa ổn định, không đổi khi sắp xếp lại.
  - Sheet `Objects`: một dòng một đối tượng, liên kết bằng `LevelId`. `ObjectId` duy nhất trong level.
  - Sheet `_Schema`: mô tả cột (kiểu, bắt buộc, mặc định, đơn vị) để người nhập dữ liệu đọc.
"""

import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

SCHEMA_VERSION = 1

SHEETS = {
    "Levels": [
        ["LevelId", "Order", "Group", "MoveLimit", "TimeLimitSec", "TargetType", "TargetCount", "SchemaVersion"],
        ["L001", 1, "World1", 20, 0, "ClearAll", 0, SCHEMA_VERSION],
        ["L002", 2, "World1", 18, 0, "Collect:Red", 12, SCHEMA_VERSION],
        ["L003", 3, "World1", 0, 90, "Collect:Blue", 8, SCHEMA_VERSION],
    ],
    "Objects": [
        ["LevelId", "ObjectId", "Type", "X", "Y", "Rotation", "Layer", "Data"],
        ["L001", "o1", "Tile:Red", 0, 0, 0, 0, ""],
        ["L001", "o2", "Tile:Blue", 1, 0, 0, 0, ""],
        ["L001", "o3", "Obstacle:Ice", 1, 0, 0, 1, "hp=2"],
        ["L002", "o1", "Tile:Red", 0, 0, 90, 0, ""],
        ["L003", "o1", "Container", 0, 0, 0, 0, "capacity=4;items=Red,Blue,Red,Blue"],
    ],
    "_Schema": [
        ["Sheet", "Column", "Type", "Required", "Default", "Note"],
        ["Levels", "LevelId", "string", "yes", "", "Khóa ổn định, duy nhất"],
        ["Levels", "Order", "int", "yes", "", "Thứ tự chơi"],
        ["Levels", "Group", "string", "no", "", "World/chapter nếu có"],
        ["Levels", "MoveLimit", "int", "no", "0", "0 = không giới hạn"],
        ["Levels", "TimeLimitSec", "int", "no", "0", "Giây; 0 = không giới hạn"],
        ["Levels", "TargetType", "string", "yes", "", "Theo hồ sơ gameplay"],
        ["Levels", "TargetCount", "int", "no", "0", ""],
        ["Levels", "SchemaVersion", "int", "yes", str(SCHEMA_VERSION), "Từ chối import khi khác phiên bản importer"],
        ["Objects", "LevelId", "string", "yes", "", "Phải tồn tại trong Levels"],
        ["Objects", "ObjectId", "string", "yes", "", "Duy nhất trong level"],
        ["Objects", "Type", "string", "yes", "", "Loại đối tượng có trong palette"],
        ["Objects", "X", "int", "yes", "", "Ô lưới, gốc trái-dưới"],
        ["Objects", "Y", "int", "yes", "", "Ô lưới, gốc trái-dưới"],
        ["Objects", "Rotation", "int", "no", "0", "Độ, bội số 90"],
        ["Objects", "Layer", "int", "no", "0", "0 = lớp chính"],
        ["Objects", "Data", "string", "no", "", "key=value;key=value cho thuộc tính riêng"],
    ],
}


def col_name(i: int) -> str:
    name = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        name = chr(65 + r) + name
    return name


def sheet_xml(rows) -> str:
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>']
    for r, row in enumerate(rows, start=1):
        cells = []
        for c, value in enumerate(row):
            ref = f"{col_name(c)}{r}"
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                cells.append(f'<c r="{ref}"><v>{value}</v></c>')
            elif value != "":
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(value))}</t></is></c>')
        out.append(f'<row r="{r}">{"".join(cells)}</row>')
    out.append("</sheetData></worksheet>")
    return "".join(out)


def build(path: Path) -> None:
    names = list(SHEETS)
    ct = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
          '<Default Extension="xml" ContentType="application/xml"/>',
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>']
    ct += [f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
           for i in range(1, len(names) + 1)]
    ct.append("</Types>")
    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
                 '</Relationships>')
    wb = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
          '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>']
    wb += [f'<sheet name="{escape(n)}" sheetId="{i}" r:id="rId{i}"/>' for i, n in enumerate(names, 1)]
    wb.append("</sheets></workbook>")
    wb_rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
               '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    wb_rels += [f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
                for i in range(1, len(names) + 1)]
    wb_rels.append("</Relationships>")

    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        # Ghi timestamp cố định để file sinh lại không đổi nếu nội dung không đổi.
        def put(name, data):
            info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
        put("[Content_Types].xml", "".join(ct))
        put("_rels/.rels", root_rels)
        put("xl/workbook.xml", "".join(wb))
        put("xl/_rels/workbook.xml.rels", "".join(wb_rels))
        for i, n in enumerate(names, 1):
            put(f"xl/worksheets/sheet{i}.xml", sheet_xml(SHEETS[n]))


if __name__ == "__main__":
    default = Path(__file__).resolve().parent.parent / "templates" / "LevelWorkbook.sample.xlsx"
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    build(target)
    print(f"đã ghi {target}")
