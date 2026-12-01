# Công cụ, chạy headless và trích xuất bản gốc

Đọc khi bắt đầu một phiên làm việc mới, khi trích xuất hoặc điều tra thêm bản gốc.

## Preflight: kiểm tra công cụ trước khi lên kế hoạch

Chạy [`scripts/preflight.sh`](../scripts/preflight.sh) ở đầu phiên. Script báo công cụ nào có, thiết bị ADB nào đang kết nối và phiên bản framework/Unity của dự án. Ghi kết quả vào manifest rồi chọn nhánh theo bảng dưới; không lập kế hoạch dựa trên công cụ chưa xác nhận.

| Nhu cầu | Công cụ ưu tiên | Khi không có |
|---|---|---|
| Thao tác Unity Editor | Unity MCP (dùng skill `unity-mcp-skill` nếu phiên có) | Unity batch mode `-runTests`/`-executeMethod`; sửa YAML scene/prefab chỉ khi bắt buộc và giữ GUID/fileID |
| Quan sát bản gốc | `adb` trên thiết bị thật hoặc BlueStacks | Dùng ảnh/video người dùng cung cấp; ghi ca runtime là chưa xác minh |
| Đọc Unity asset | Bản export của dự án → UnityPy ([`scripts/extract_unity_assets.py`](../scripts/extract_unity_assets.py)) | Công cụ trích xuất khác đã cấu hình; ghi tên và phiên bản |
| Kiểm kê APK, decompile | REA* + Ghidra headless; Cpp2IL cho IL2CPP; JADX cho Java/Kotlin | Đọc serialized data và runtime; ghi logic là **suy luận** |
| CFG/mã giả hàm cụ thể | MCP `angr` | Ghidra headless |
| Đo animation | `ffprobe`/`ffmpeg` | Ghi độ phân giải thời gian thấp hơn; giữ timing chưa xác minh |
| So ảnh | [`scripts/image_diff.py`](../scripts/image_diff.py) (Pillow) | So bằng mắt trên crop 1:1; ghi là quan sát định tính |

\* **REA** là MCP/CLI reverse-engineering được cấu hình trong môi trường của người dùng (kiểm kê manifest, engine, bundle, ABI, binary và điều khiển Ghidra headless). Kiểm tra schema thực tế của nó trước khi dùng; không giả định có attach, breakpoint hay arbitrary evaluation khi công cụ không công bố.

## Chạy headless

- Chạy bằng CLI, MCP qua `stdio` hoặc API cục bộ; giữ desktop, chuột và bàn phím cho người dùng. Chỉ dùng GUI khi người dùng yêu cầu.
- Với Unity: ưu tiên Unity MCP trên Editor đã kết nối, hoặc chạy EditMode/PlayMode và validator qua batch mode. Ca so hình cần chế độ có render; nếu môi trường hiện tại không tạo được khung hình, ghi ca còn thiếu bằng chứng.
- Chỉ build khi người dùng yêu cầu, chỉ cài khi được phép.

## Trích xuất từ bản gốc

1. **Cố định bản gốc.** `adb devices -l` và `adb -s <serial> shell pm path <package>` để đối chiếu thiết bị và danh sách APK. Thu APK base và split liên quan, hoặc dùng bộ APK/XAPK người dùng cung cấp. Ghi SHA-256 từng file, package, versionName/versionCode, ABI, nguồn thu, cùng độ phân giải, mật độ, hướng, Safe Area, trạng thái level và thiết lập chất lượng của lượt quan sát. [`scripts/adb_capture.sh`](../scripts/adb_capture.sh) có lệnh `pull-apk` làm việc này.
2. **Đọc asset.** Ưu tiên bản export có sẵn, đọc bổ sung qua UnityPy trên **bản sao** dữ liệu đầu vào. Đặt đầu ra theo `<package>/<version>`. Giữ mapping container path → file/path ID. Với gói nhiều split, ghi nguồn từng thành phần. Parser lỗi thì ghi phần thiếu và đổi công cụ.
3. **Kiểm kê và lần logic.** Kiểm kê manifest, engine, bundle, ABI, binary. Lần call path từ startup qua menu, gameplay, popup kết quả đến chuyển level theo mục dưới. Lưu dấu vết hàm, cấu hình serialized và điều kiện biên; tên hàm hoặc luồng chỉ suy luận thì ghi như vậy.
4. **Kiểm kê asset cần dựng.** Sprite, atlas, font, âm thanh, prefab/hierarchy, clip/keyframe, shader/material, particle, collider và level data. Giữ archive/bundle nguồn, path ID, chế độ import và đường dẫn Unity tương ứng. Xác minh asset thực sự được tham chiếu ở trạng thái cần dựng trước khi import. Giữ raw export ngoài `Assets`; không nhập khóa, thông tin ký hay cấu hình dịch vụ của bản gốc.

## Dịch ngược logic

Ghidra xác định đường gọi tĩnh; debugger/instrumentation quan sát runtime. Không coi phân tích tĩnh là runtime trace. Khi cần track hoặc mở event trên tiến trình đang chạy, theo [runtime-event-storage.md](runtime-event-storage.md).

- **Chọn đúng lớp thực thi** trước khi decompile sâu: Unity IL2CPP (binary + `global-metadata.dat` cùng bản, đúng ABI), Unity Mono (assembly managed), Java/Kotlin, hay JavaScript/WebView. APK có `.so` quảng cáo không có nghĩa gameplay nằm trong native.
- **IL2CPP:** dùng metadata và binary cùng bản; tái sử dụng mapping class/field/method từ Cpp2IL khi có. Ghi image base, cách quy đổi file offset ↔ RVA ↔ địa chỉ nạp.
- **angr:** dùng API máy chủ công bố để nạp binary, lấy CFG, đọc mã giả hàm. Với ELF IL2CPP lớn, giới hạn vùng CFG theo hàm đã biết; cần phân tích rộng thì dùng Ghidra.
- Khi nhánh khó đọc và có hai decompiler, so mã giả. Khác nhau thì đối chiếu instruction, cấu hình serialized và runtime trước khi chốt.
