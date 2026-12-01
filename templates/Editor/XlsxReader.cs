// XlsxReader: đọc .xlsx cho Level Editor mà không cần DLL ngoài.
// Đặt file này trong một thư mục Editor của title (ví dụ Assets/Project Files/Editor/LevelEditor/).
// Chỉ đọc giá trị ô (chuỗi, số, bool); không đánh giá công thức, chỉ lấy giá trị đã lưu sẵn.
//
// Cách dùng:
//   var book = XlsxReader.Read(path);
//   foreach (var row in book["Levels"].Rows)            // row.Number là số dòng trong Excel
//       string id = row.Get("LevelId");                 // đọc theo tên cột ở dòng 1
//   int order = row.GetInt("Order", sheetErrors);       // ghi lỗi kèm sheet/dòng/cột thay vì ném exception
//
// Thứ tự import khuyến nghị: Read → validate toàn bộ (gom mọi lỗi) → chỉ ghi catalog khi không có lỗi.

using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Xml.Linq;

namespace ProjectFiles.LevelEditorTools
{
    public sealed class XlsxBook
    {
        public readonly Dictionary<string, XlsxSheet> Sheets = new Dictionary<string, XlsxSheet>(StringComparer.Ordinal);
        public XlsxSheet this[string name] =>
            Sheets.TryGetValue(name, out var s) ? s : throw new KeyNotFoundException($"Workbook thiếu sheet '{name}'");
        public bool Has(string name) => Sheets.ContainsKey(name);
    }

    public sealed class XlsxSheet
    {
        public string Name;
        public readonly List<string> Headers = new List<string>();
        public readonly List<XlsxRow> Rows = new List<XlsxRow>();

        /// <summary>Trả về các cột bắt buộc còn thiếu ở dòng tiêu đề.</summary>
        public IEnumerable<string> MissingColumns(params string[] required) =>
            required.Where(c => !Headers.Contains(c));
    }

    public sealed class XlsxRow
    {
        public string Sheet;
        public int Number;
        public readonly Dictionary<string, string> Values = new Dictionary<string, string>(StringComparer.Ordinal);

        public string Get(string column, string fallback = "") =>
            Values.TryGetValue(column, out var v) && v.Length > 0 ? v : fallback;

        public int GetInt(string column, List<string> errors, int fallback = 0)
        {
            var raw = Get(column);
            if (raw.Length == 0) return fallback;
            if (double.TryParse(raw, NumberStyles.Float, CultureInfo.InvariantCulture, out var d) && Math.Abs(d - Math.Round(d)) < 1e-9)
                return (int)Math.Round(d);
            errors?.Add($"{Sheet} dòng {Number}, cột {column}: '{raw}' không phải số nguyên");
            return fallback;
        }

        public float GetFloat(string column, List<string> errors, float fallback = 0f)
        {
            var raw = Get(column);
            if (raw.Length == 0) return fallback;
            if (float.TryParse(raw, NumberStyles.Float, CultureInfo.InvariantCulture, out var f)) return f;
            errors?.Add($"{Sheet} dòng {Number}, cột {column}: '{raw}' không phải số");
            return fallback;
        }

        public bool IsEmpty => Values.Values.All(string.IsNullOrEmpty);
    }

    public static class XlsxReader
    {
        static readonly XNamespace Main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main";
        static readonly XNamespace Rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships";
        static readonly XNamespace PkgRel = "http://schemas.openxmlformats.org/package/2006/relationships";

        public static XlsxBook Read(string path)
        {
            // FileShare.ReadWrite: vẫn đọc được khi file đang mở trong Excel.
            using (var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
            using (var zip = new ZipArchive(stream, ZipArchiveMode.Read))
            {
                var shared = ReadSharedStrings(zip);
                var targets = ReadRelationships(zip);
                var workbook = Load(zip, "xl/workbook.xml") ?? throw new InvalidDataException("Không phải file .xlsx hợp lệ (thiếu xl/workbook.xml)");
                var book = new XlsxBook();

                foreach (var sheetEl in workbook.Descendants(Main + "sheet"))
                {
                    var name = (string)sheetEl.Attribute("name");
                    var rid = (string)sheetEl.Attribute(Rel + "id");
                    if (name == null || rid == null || !targets.TryGetValue(rid, out var target)) continue;
                    var entry = target.StartsWith("/") ? target.TrimStart('/') : "xl/" + target;
                    var doc = Load(zip, entry);
                    if (doc != null) book.Sheets[name] = ReadSheet(name, doc, shared);
                }
                return book;
            }
        }

        static XDocument Load(ZipArchive zip, string entryName)
        {
            var entry = zip.GetEntry(entryName);
            if (entry == null) return null;
            using (var s = entry.Open()) return XDocument.Load(s);
        }

        static List<string> ReadSharedStrings(ZipArchive zip)
        {
            var list = new List<string>();
            var doc = Load(zip, "xl/sharedStrings.xml");
            if (doc == null) return list;
            foreach (var si in doc.Root.Elements(Main + "si"))
                list.Add(string.Concat(si.Descendants(Main + "t").Select(t => t.Value)));
            return list;
        }

        static Dictionary<string, string> ReadRelationships(ZipArchive zip)
        {
            var map = new Dictionary<string, string>();
            var doc = Load(zip, "xl/_rels/workbook.xml.rels");
            if (doc == null) return map;
            foreach (var r in doc.Root.Elements(PkgRel + "Relationship"))
                map[(string)r.Attribute("Id")] = (string)r.Attribute("Target");
            return map;
        }

        static XlsxSheet ReadSheet(string name, XDocument doc, List<string> shared)
        {
            var sheet = new XlsxSheet { Name = name };
            var grid = new SortedDictionary<int, Dictionary<int, string>>();

            int implicitRow = 0;
            foreach (var rowEl in doc.Descendants(Main + "row"))
            {
                int r = int.TryParse((string)rowEl.Attribute("r"), out var rn) ? rn : implicitRow + 1;
                implicitRow = r;
                var cells = new Dictionary<int, string>();
                int implicitCol = -1;
                foreach (var c in rowEl.Elements(Main + "c"))
                {
                    var reference = (string)c.Attribute("r");
                    int col = reference != null ? ColumnIndex(reference) : implicitCol + 1;
                    implicitCol = col;
                    cells[col] = CellValue(c, shared);
                }
                grid[r] = cells;
            }

            if (grid.Count == 0) return sheet;
            var headerRow = grid.First();
            int width = headerRow.Value.Count == 0 ? 0 : headerRow.Value.Keys.Max() + 1;
            var headerByCol = new Dictionary<int, string>();
            for (int i = 0; i < width; i++)
            {
                var h = headerRow.Value.TryGetValue(i, out var v) ? v.Trim() : "";
                sheet.Headers.Add(h);
                if (h.Length > 0) headerByCol[i] = h;
            }

            foreach (var kv in grid.Skip(1))
            {
                var row = new XlsxRow { Sheet = name, Number = kv.Key };
                foreach (var col in headerByCol)
                    row.Values[col.Value] = kv.Value.TryGetValue(col.Key, out var v) ? v.Trim() : "";
                if (!row.IsEmpty) sheet.Rows.Add(row);
            }
            return sheet;
        }

        static string CellValue(XElement c, List<string> shared)
        {
            var type = (string)c.Attribute("t");
            var v = c.Element(Main + "v")?.Value;
            switch (type)
            {
                case "s":
                    return int.TryParse(v, out var idx) && idx >= 0 && idx < shared.Count ? shared[idx] : "";
                case "inlineStr":
                    return string.Concat(c.Descendants(Main + "t").Select(t => t.Value));
                case "b":
                    return v == "1" ? "true" : "false";
                default:
                    return v ?? ""; // "n", "str" (kết quả công thức), "e" (lỗi) hoặc không có type
            }
        }

        /// <summary>"C12" → 2 (0-based).</summary>
        public static int ColumnIndex(string cellReference)
        {
            int col = 0;
            foreach (var ch in cellReference)
            {
                if (ch < 'A' || ch > 'Z') break;
                col = col * 26 + (ch - 'A' + 1);
            }
            return col - 1;
        }
    }
}
