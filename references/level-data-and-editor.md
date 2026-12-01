# Dịch ngược dữ liệu level và dựng Level Editor

Đọc tài liệu này khi cần phục hồi thiết kế level từ bản gốc hoặc dựng công cụ authoring. Dùng dữ liệu và luật của game đích để dựng màn chơi. Dùng hồ sơ gameplay để chọn cấu trúc dữ liệu và vùng chỉnh sửa.

## Tìm và kiểm chứng dữ liệu gốc

1. Chốt danh sách world, level và biến thể cần dựng theo đúng package và phiên bản. Ưu tiên dữ liệu xuất từ dự án hoặc dữ liệu thô đã thu. Đọc bổ sung qua UnityPy theo [quy trình headless](tools.md) (mục "Chạy headless") khi cần. Kiểm tra APK base, split, bundle, Addressables catalog có sẵn, ScriptableObject, prefab và override trong scene, TextAsset, bảng JSON/CSV và bảng nhị phân liên quan. Giữ đường dẫn nguồn, bundle, path ID hoặc khóa tương đương và hash của bản gốc.
2. Dùng REA kiểm kê artifact. Dùng [angr MCP hoặc Ghidra headless qua REA](tools.md) (mục "Dịch ngược logic") để lần từ chỗ game chọn level qua hàm nạp, giải mã cấu trúc và dựng đối tượng. Xác nhận nguồn có hiệu lực, kiểu dữ liệu, giá trị mặc định, thứ tự mảng và các override lúc chạy. Với mỗi level, lưu ID gốc, thứ tự chơi, các nhóm nếu có và liên kết asset. Ghi các trường quyết định luật và bố cục đã xác minh, như thứ tự phần tử trong vật chứa, tọa độ lưới, hướng và kích thước vật thể, giới hạn lượt, mục tiêu hoặc trigger.
3. Đối chiếu bằng ADB trên thiết bị Android hoặc instance BlueStacks phù hợp. Ghi trạng thái lúc vào màn và các mốc sau khi cơ chế chạy. Phân biệt layout lúc nạp, layout sau tutorial/animation, biến thể theo seed và trạng thái đã chơi. Ghi ca, level ID, artifact và hàm nguồn hoặc frame/timecode cho từng trường quan trọng. Đánh dấu **đọc trực tiếp**, **đo runtime**, **suy luận** hoặc **chưa xác minh**. Khi giá trị khác nhau giữa dữ liệu và ảnh, kiểm tra lại phiên bản, thứ tự override, state và phép đổi tọa độ.
4. Lập mapping ID nguồn → ID catalog Unity → asset/prefab và GUID, dựa trên [quét GameObject của level](gameplay-objects.md) (mục "Quét hierarchy và tham chiếu") khi level chứa hierarchy hoặc prefab. Dùng schema của title làm dữ liệu dùng chung cho Editor và runtime. Giữ ID ổn định qua sửa và đổi thứ tự. Với mọi level và biến thể dữ liệu trong phạm vi, so bản trích xuất chuẩn hóa với dữ liệu catalog mà runtime đọc. Chuẩn hóa ID, đơn vị và hệ tọa độ theo mapping, đồng thời giữ thứ tự có ảnh hưởng đến gameplay. Báo level/biến thể và đường dẫn trường bị lệch, thiếu, thừa hoặc chưa có nguồn xác minh. Sau import, mở các level cần quan sát trong Editor và chạy các ca gameplay thuộc phạm vi. Đối chiếu cả mốc chuyển màn nếu công việc gồm luồng tiến trình.

## Bố cục Level Editor dùng chung

Bố trí cửa sổ theo trình tự chọn level → chỉnh dữ liệu và bố cục → lưu → thử level. Thành phần trong mỗi vùng dựa trên [hồ sơ gameplay](evidence-and-parity.md) (mục "Hồ sơ gameplay").

| Vùng | Chức năng |
|---|---|
| Thanh trên | Chọn catalog. Hiện bộ chọn nhóm level khi dữ liệu có nhóm. Đặt lệnh `Import Excel` ở vị trí dễ thấy. |
| Cột danh sách | Chọn level, thêm/xóa và sắp xếp khi catalog hỗ trợ. Giữ selection theo ID khi đổi thứ tự. |
| Panel chi tiết | Sửa thuộc tính, mục tiêu và điều kiện của level. Dùng tab khi có các khu vực làm việc hoặc nhóm thiết lập riêng. Ví dụ, tách bố cục, mục tiêu hoặc từng vùng level nếu schema cần. Giữ level đang chọn và phần chỉnh sửa chưa lưu khi chuyển tab. |
| Vùng chỉnh sửa và palette | Đặt hoặc sửa đối tượng trong canvas hoặc Scene View. Chọn cách hiển thị theo dữ liệu, như lưới cho match, dãy vật chứa cho sort hoặc mặt bằng/làn cho jam. Chỉ hiện công cụ và loại đối tượng game có dùng. |
| Thao tác level | Lưu và nạp lại dữ liệu. Cho phép `Test Level` từ level đang chọn. |

## Tích hợp công cụ

- Giữ editor và schema riêng của game trong `Project Files`. Dùng GameFrameWorkPackage cho core. Với dự án đã có Level Editor, nối bố cục và các lệnh vào document, canvas, catalog và importer đang dùng.
- Ghi vào catalog mà gameplay tải. Hỗ trợ Undo cho thao tác chỉnh sửa phù hợp. Gắn ID ổn định cho bản ghi và reference. Nếu cần scene authoring, đặt nó ở phạm vi Editor và loại khỏi danh sách scene chạy game.
- `Test Level` nạp level đang chọn từ catalog qua preview session cô lập. Dùng entry point của game và đi từ `Init` khi kiểm tra luồng khởi động. Xác nhận save người chơi giữ nguyên.

## Import Excel theo schema của game

- Cửa sổ Level Editor phải có lệnh `Import Excel` để chọn file `.xlsx` theo cột và nhập một hoặc nhiều level. Cung cấp workbook mẫu có tiêu đề và dòng hợp lệ theo schema của game. Bắt đầu từ [`templates/LevelWorkbook.sample.xlsx`](../templates/LevelWorkbook.sample.xlsx) (sheet `Levels` cho thuộc tính cấp level, `Objects` cho đối tượng; thêm `Cells` hoặc `Containers` khi schema cần) và sinh lại bằng [`scripts/make_sample_workbook.py`](../scripts/make_sample_workbook.py) sau khi sửa cột.
- Định nghĩa khóa level và khóa liên kết, cột bắt buộc, kiểu dữ liệu, đơn vị, thứ tự hoặc tọa độ, giá trị mặc định và phiên bản schema. Dùng cùng schema authoring để chuyển dữ liệu về catalog runtime. Ghi rõ quy tắc thêm/cập nhật và cách xử lý level vắng mặt trong workbook khi nhập từng nhóm.
- **Đọc `.xlsx`:** nếu dự án đã có thư viện (ExcelDataReader, NPOI, ClosedXML…) thì dùng lại. Nếu chưa có, dùng [`templates/Editor/XlsxReader.cs`](../templates/Editor/XlsxReader.cs): đọc `.xlsx` bằng `System.IO.Compression` và XML, không cần DLL ngoài, chỉ chạy trong Editor. Không thêm DLL mới vào dự án khi chưa hỏi người dùng. Hỗ trợ `.csv` chỉ là phụ; lệnh chính vẫn là `Import Excel`.
- Parse và xác thực toàn bộ workbook trước khi ghi. Báo sheet, dòng, cột cho lỗi ID trùng, tham chiếu thiếu hoặc giá trị sai. Cập nhật qua importer/catalog hiện có và bảo toàn ID cùng GUID của bản ghi được cập nhật. Import lại cùng file phải cho cùng kết quả.

## Nghiệm thu

1. Mở cửa sổ khi dock và ở kích thước tối thiểu. Chọn level, sửa một trường và một phần tử trong vùng chỉnh sửa, lưu rồi nạp lại. Xác nhận đúng ID, tọa độ hoặc thứ tự, thuộc tính và tham chiếu. Nếu có tab, đổi tab rồi quay lại để kiểm tra selection và dữ liệu đang sửa.
2. Dùng `Import Excel` trong cửa sổ để nhập workbook mẫu nhiều level. Xác nhận dữ liệu hiện đúng trong danh sách và vùng chỉnh sửa. Chạy đối chiếu dữ liệu chuẩn hóa sau import với catalog runtime cho mọi level và biến thể trong phạm vi nghiệm thu. Import lại để kiểm tra ID, GUID và số level. Thử một workbook lỗi để kiểm tra vị trí thông báo và catalog trước/sau.
3. Chạy `Test Level` trên ít nhất một level đã import. Xác nhận đúng ID, trạng thái ban đầu, mục tiêu, các luật thuộc ca kiểm thử và save người chơi. Lưu ảnh Level Editor và bằng chứng gameplay theo [mẫu nghiệm thu](evidence-and-parity.md).
