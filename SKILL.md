---
name: clone-unity-game
description: Dựng hoặc sửa game Unity casual puzzle (sort, match, jam, block, merge) theo bản Android do bạn sở hữu hoặc được cấp quyền tái dựng, trên GameFrameWorkPackage. Dùng khi người dùng muốn dựng lại game/UI theo bản gốc, tiếp tục bản dựng dở, sửa lệch UI (Init, Menu, HUD, popup, tab, 9-slice, Safe Area, thanh tiến trình, animation) hoặc mechanics so với bản gốc, quét prefab/GameObject gameplay, phục hồi dữ liệu level, hoặc làm Level Editor có Import Excel. Không dùng cho game Unity không có bản gốc để đối chiếu.
---

# Clone Unity Game

Áp dụng cho các dòng casual puzzle khi dựng game Unity theo bản gốc, tiếp tục một bản dựng đang dở, sửa sai lệch UI, animation hay mechanics hoặc phục hồi dữ liệu level và công cụ authoring.

Chỉ đối chiếu để tái dựng chính xác khi dự án và nội dung thuộc quyền của bạn hoặc bạn có quyền tái sử dụng. Khi tham khảo game bên thứ ba, dùng cơ chế chung để phát triển thiết kế, asset và level riêng.

## Bắt đầu mỗi phiên

1. **Preflight.** Chạy [`scripts/preflight.sh`](scripts/preflight.sh) để biết công cụ, thiết bị ADB, phiên bản framework và Unity thực tế. Chọn nhánh công cụ theo [tools.md](references/tools.md). Không lên kế hoạch dựa trên công cụ chưa xác nhận.
2. **Chốt phạm vi và mức nghiệm thu.** Xác định loại việc (bảng dưới), phạm vi theo luồng/cơ chế/level, và mức **L1 smoke / L2 parity chính / L3 pixel parity** ([evidence-and-parity.md](references/evidence-and-parity.md)). Người dùng không nói thì dùng **L2** và làm theo ưu tiên P0 → P1 → P2.
3. **Tạo manifest** từ [`templates/manifest.schema.json`](templates/manifest.schema.json) và thêm [`templates/gitignore-evidence.txt`](templates/gitignore-evidence.txt) vào `.gitignore` trước capture đầu tiên.

| Loại việc | Làm gì | Đọc |
|---|---|---|
| Sửa lỗi cụ thể | Tái hiện đúng ca được báo, sửa phạm vi nhỏ nhất. Có ảnh thì bắt đầu từ ảnh, mã và asset đang dùng; chỉ thu APK/ADB/dịch ngược khi cần thêm bằng chứng. | Tài liệu theo loại thành phần bị lỗi |
| Tiếp tục bản dựng dở | Đọc tài liệu, diff, asset đã nhập, hồ sơ có sẵn; dùng lại bằng chứng còn hiệu lực, tiếp từ phần thiếu. Giữ thay đổi đang làm và liên kết GUID. | [evidence-and-parity.md](references/evidence-and-parity.md) |
| Dựng full / dự án mới | Lập danh mục theo luồng, cơ chế, level, biến thể; UI trước theo cụm, rồi gameplay, rồi nối. | [flow-coverage.md](references/flow-coverage.md), [ui-reconstruction.md](references/ui-reconstruction.md) |
| Level data / Level Editor | Dịch ngược dữ liệu level, dựng editor có `Import Excel`. | [level-data-and-editor.md](references/level-data-and-editor.md) |

## Quy tắc bắt buộc

- **Framework:** dùng lại GameFrameWorkPackage và controller có sẵn, không tạo controller/manager mới, không thay scene hay hệ UI, giữ UI tĩnh author được trong Editor. Toàn bộ quy tắc ở [framework.md](references/framework.md) (R1–R3); đọc trước khi sửa code hoặc scene.
- **Đóng mục:** chỉ đánh dấu đạt theo "Quy tắc đóng mục" trong [evidence-and-parity.md](references/evidence-and-parity.md). Không dùng placeholder, số hardcode hay một ảnh để đóng mục.
- **Ngoài phạm vi mặc định:** quảng cáo, Firebase, tracking và SDK dùng chung. Chỉ nhận dạng ranh giới SDK đủ để loại khỏi phạm vi; mục tiêu dịch ngược là code và dữ liệu gameplay ([runtime-event-storage.md](references/runtime-event-storage.md)).
- **Tiến trình người chơi:** thao tác có thể tự lưu chạy trên hồ sơ thử hoặc preview cô lập, ở cả bản gốc và bản dựng.
- **Build và cài:** chỉ build khi người dùng yêu cầu, chỉ cài khi được phép.

## Trình tự cho bản dựng full

Dựng theo cụm chức năng dùng được ngay: mỗi cụm đi trọn dựng → kiểm tra ngắn đúng thao tác đó → nghiệm thu ở mức đã chốt. Chỉ chạy toàn luồng ở mốc bàn giao hoặc khi thay đổi chung ảnh hưởng nhiều luồng. Với việc hẹp, chỉ làm các bước liên quan.

1. **Cố định bản gốc và thu bằng chứng.** Package, phiên bản, ABI, SHA-256 APK/split, cấu hình thiết bị; trích xuất asset và lần logic theo [tools.md](references/tools.md). Quan sát bằng ADB trên đúng thiết bị/BlueStacks. Khi cần mở UI khóa hoặc event, theo [runtime-event-storage.md](references/runtime-event-storage.md) thay vì chơi tuần tự.
2. **Lập danh mục.** Quét toàn luồng theo [flow-coverage.md](references/flow-coverage.md); lập hồ sơ gameplay và danh mục GameObject theo [gameplay-objects.md](references/gameplay-objects.md).
3. **Dựng UI theo cụm** trên `Init.unity`, `Menu.unity`, `Game.unity` theo [ui-reconstruction.md](references/ui-reconstruction.md); chi tiết theo loại thành phần ở [ui-details.md](references/ui-details.md); dữ liệu, binding và vùng cuộn ở [scroll-and-runtime-ui.md](references/scroll-and-runtime-ui.md). Chuyển sang gameplay khi đạt "Điều kiện chuyển sang gameplay". Yêu cầu chỉ dựng UI thì bàn giao ở đây.
4. **Dựng gameplay** theo [gameplay-objects.md](references/gameplay-objects.md). Controller framework điều phối; module/session của title sở hữu mechanics.
5. **Level data và Level Editor** khi trong phạm vi, theo [level-data-and-editor.md](references/level-data-and-editor.md).
6. **Nối gameplay vào UI** bằng dữ liệu và trigger thật; sửa tại nguồn sai lệch (layout, UV, sprite trim, material, dữ liệu level, điều kiện gameplay). Phát lại ca chơi và ca UI, ghi mốc lệch đầu tiên.

Ví dụ một lượt sửa lỗi HUD trọn vẹn: [examples/hud-fix-walkthrough.md](examples/hud-fix-walkthrough.md).

## Báo kết quả

- Kiểm tra bằng EditMode, PlayMode hoặc Game View theo phạm vi; ghi môi trường từng bản. Chỉ báo "đã đối chiếu Android" khi cả hai bản chạy trên Android; Android gốc so với Unity Editor ghi là **liên môi trường**.
- Trước khi báo hoàn tất bản full, đối soát theo [flow-coverage.md](references/flow-coverage.md) (mục "Đối soát trước bàn giao").
- Báo độ bao phủ theo [evidence-and-parity.md](references/evidence-and-parity.md) (mục "Độ bao phủ và báo cáo"): số đạt / sai lệch / chưa xác minh mỗi phần, mức nghiệm thu, ưu tiên đã làm, và các ID còn mở. Chỉ nói **đạt 100% ở mức Lx** khi mọi mục bắt buộc trong phạm vi đã chốt đều đạt.

## Mặc định có thể ghi đè

Theo dự án hoặc yêu cầu người dùng nếu khác, và ghi lựa chọn vào manifest:

- `UIController` persistent đặt ở `Menu.unity`, không ở `Init` ([framework.md](references/framework.md)).
- Ngôn ngữ mặc định của bản Unity là tiếng Anh (hồ sơ mới, nội dung trong scene/prefab, dữ liệu preview); đối chiếu bản gốc ở tiếng Anh khi có tùy chọn. Giữ các bản dịch trong phạm vi và ngôn ngữ người chơi đã chọn.
- Mức nghiệm thu L2.
