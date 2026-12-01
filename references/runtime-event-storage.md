# Track runtime, mở event và lưu dữ liệu phục hồi

Đọc khi cần chơi để khảo sát cơ chế, vượt mốc tiến trình, mở popup/event hoặc thu state/data cho bản dựng. Ưu tiên lần mã và kích hoạt đúng nhánh thay vì chơi tuần tự. Tiếp tục bám đúng package, phiên bản và instance BlueStacks/thiết bị mà người dùng chỉ định.

## Chọn lớp thực thi và công cụ

- Kiểm kê APK, split, engine và binary bằng REA (xem [tools.md](tools.md) để biết REA là gì và phương án khi không có). Ghép binary/metadata đúng hash và ABI. Ghidra qua REA dùng để phân tích tĩnh, decompile và xác định class, field, hàm, caller cùng điều kiện mở; không mô tả riêng Ghidra như công cụ theo dõi runtime.
- Với native/IL2CPP, dùng debugger hoặc instrumentation runtime thực sự có sẵn và được hỗ trợ để quan sát hàm đã xác định. Ghi module base, offset/RVA, địa chỉ nạp, ASLR, PID và cách ánh xạ. Không dùng địa chỉ tĩnh như địa chỉ runtime khi chưa quy đổi.
- Với managed, Java/Kotlin hoặc JavaScript/WebView, theo lớp sở hữu gameplay tương ứng. Một APK có thư viện native quảng cáo không có nghĩa gameplay nằm trong native. Có thể dùng Ghidra để xác nhận phần native liên quan; dùng REA/JADX và công cụ runtime managed/CDP phù hợp cho nhánh thật. Với CLI, kiểm tra schema thực tế; không giả định REA có arbitrary evaluation, attach hay breakpoint khi không quảng bá khả năng đó.

## Phạm vi code game và SDK

"Track native game" trong công việc clone nhằm phục hồi luật, state, input, board, spawn, level, tiến trình, booster, UI và hiệu ứng của game. Xác định module nào sở hữu các phần này trước khi decompile sâu. Nếu game là WebView, gameplay JavaScript là nguồn chính; nếu Unity IL2CPP, dùng binary/metadata gameplay; không ép chọn native chỉ vì APK có `.so`.

Chỉ kiểm kê SDK/bridge đủ để xác định ranh giới và điểm callback game phụ thuộc. Không dịch ngược sâu chữ ký attribution, crash reporter, quảng cáo hay dựng lại SDK như một phần hoàn thành game. Trừ khi người dùng yêu cầu riêng, SDK nằm ngoài phạm vi; dựng phản hồi và luồng game qua adapter framework cần thiết, giữ ca phụ thuộc dịch vụ ở trạng thái rõ ràng.

Sau khi xác định được nguồn gameplay, chuyển ngay sang phục hồi dữ liệu và triển khai các cụm chức năng trong Unity. Báo tiến độ bằng phần game đã dựng và đã kiểm, không dùng số SDK/hàm SDK đã phân tích để đại diện độ hoàn thiện game.

## Từ trigger đến event

1. Lần từ entry point qua điều kiện level/flag/timer/resource, state model và dữ liệu tới callback, prefab/view, animation và kết quả lưu. Chốt event ID và những giá trị cần quan sát trước khi attach.
2. Dùng hồ sơ thử cô lập hoặc snapshot/save cục bộ đã sao lưu trên bản build được phép phân tích. Giữ nguyên tiến trình của người chơi và dùng tài khoản thử nếu quy trình cần tài khoản.
3. Đặt observer/breakpoint/hook tại hàm cần theo dõi, ghi tham số, state trước/sau, callback và timestamp. Chỉ đọc vùng dữ liệu liên quan tới game/event trong phạm vi.
4. Dùng debug menu, import trạng thái hoặc fixture có sẵn trong dự án để đặt level, flag hoặc timer thử. Đi qua trigger gốc để model, UI và animation chạy. Ghi điều kiện thử và route được kiểm. Dùng môi trường thử của dự án cho các ca phụ thuộc dịch vụ hoặc thanh toán.
5. Thu các mốc trước event, trong chuyển động và sau ổn định. Ghi dữ liệu serialized/runtime, asset ID, hierarchy và các nhánh con. Lưu vào storage bên dưới rồi kết thúc phiên debug và khôi phục snapshot thử khi cần.
6. Nếu không attach được, ghi lỗi và giới hạn cụ thể. Tiếp tục phân tích tĩnh, export dữ liệu và dựng phần đã có nguồn; giữ runtime chưa xác minh. Không lặp chơi tay để thay cho trace hoặc gọi fixture là capture app gốc.

## Storage dùng cho tái dựng

Giữ dữ liệu thô và dữ liệu đã chuẩn hóa ngoài `Assets` (ví dụ `Evidence/Storage/<package>/<version-hash>/<event-id>/<capture-id>/`). Chỉ nhập asset/data đã chọn vào catalog của title trong `Project Files`.

**Không commit storage vào git.** APK, split, binary, video và dump thường nặng hàng trăm MB và chứa file của bản gốc. Trước capture đầu tiên, thêm các dòng trong [`templates/gitignore-evidence.txt`](../templates/gitignore-evidence.txt) vào `.gitignore` của dự án (hỏi người dùng nếu dự án đang dùng Git LFS hoặc storage ngoài). Template mặc định chỉ giữ lại `manifest.json` và bảng hồ sơ `.md`; muốn commit thêm crop thì hỏi người dùng. Trước mỗi commit, kiểm tra `git status` không có file trong `Evidence/Storage`.

Mỗi capture lưu `manifest.json` theo [`templates/manifest.schema.json`](../templates/manifest.schema.json) (mục `captures[]`):

- Identity: package, version, hash APK/split/binary/metadata, ABI, engine, serial/instance, PID, locale, viewport, thời điểm.
- Route: event ID, điều kiện tự nhiên, trigger/caller, nguồn mã và địa chỉ/offset hoặc source range; công cụ và phiên bản.
- Intervention: profile/snapshot, state ban đầu, field/giá trị trước và sau, lệnh/hook thực hiện, route bỏ qua, trạng thái khôi phục.
- Data: state trước/sau, tham số/kết quả callback, chuỗi sự kiện theo timestamp, schema/đơn vị và reference asset/model.
- Media: ảnh/video/timecode và hierarchy/config dump có liên quan; hash các file bằng chứng.
- Reconstruction: ID nguồn → catalog level/prefab/component Unity, đường import và kết quả đối chiếu.
- Status: đọc tĩnh, đo runtime, runtime có can thiệp, suy luận hoặc chưa xác minh. Runtime ép nhánh xác nhận phần đã quan sát; không tự chứng minh luật mở khóa tự nhiên hay hành vi server.

Cho mỗi dữ liệu được dùng để dựng, giữ liên kết ngược tới capture/source và hash. Dùng cùng catalog/schema cho runtime Unity và Level Editor. Không đưa khóa SDK, credential hoặc dữ liệu tài khoản không cần thiết vào storage hay asset runtime.
