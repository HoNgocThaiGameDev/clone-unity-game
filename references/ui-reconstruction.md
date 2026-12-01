# Dựng và nghiệm thu UI theo bản gốc

Dùng khi phạm vi có Init, menu, HUD, popup hoặc chuyển cảnh. Bản dựng full lấy danh sách trạng thái từ [flow-coverage.md](flow-coverage.md); lỗi hẹp chỉ lập danh mục cho phần bị ảnh hưởng và biến thể dùng chung asset/component. Chi tiết theo loại thành phần (Safe Area, tab, 9-slice, shape, slider) nằm ở [ui-details.md](ui-details.md). Quy tắc framework và controller ở [framework.md](framework.md).

## Thứ tự: UI trước, nhưng dựng theo cụm

Với dự án mới hoặc bản dựng full, làm UI trước gameplay **theo từng cụm** (một scene, một page hoặc một nhóm popup). Mỗi cụm đi trọn vòng dựng → chạy preview → nghiệm thu ở mức đã chốt rồi mới sang cụm kế. Cổng "chuyển sang gameplay" bên dưới áp dụng cho toàn bộ cụm, không chặn việc bắt đầu một cụm UI khi cụm khác còn mở.

1. **Chốt danh mục và tuyến điều hướng.** Theo scene, page, popup, thành phần con và trạng thái: splash/loading, overlay chuyển cảnh, menu/tab/meta, HUD, tutorial, hint/toast, pause, kết quả, xác nhận, lỗi. Gắn mỗi nguồn mở với trigger, điều kiện, nội dung động, thứ tự lớp và đích khi xác nhận/hủy/Back.
2. **Dựng trực tiếp trong scene và prefab của game** trên luồng ba scene ([framework.md](framework.md)). Dựng đủ biến thể có trong bản gốc, gồm trạng thái nút, mở/đóng, UI gắn board, lớp dim/fade.
3. **Chạy UI bằng dữ liệu thử.** Dùng điểm bind/presenter hiện có. Preview cấp snapshot và phát sự kiện theo ca (sắp hết lượt, booster khóa, thắng/thua, mục tiêu đổi). Nút thật phát lệnh qua tuyến điều hướng đang dựng. Preview nằm trong Editor hoặc test, dùng save cô lập, không vào bản phát hành.

### Điều kiện chuyển sang gameplay

- Mọi màn hình, popup, trạng thái bắt buộc trong phạm vi đã có trong scene/prefab đích (đối soát theo ID).
- Ca UI kiểm được độc lập đã đạt ở mức nghiệm thu đã chốt; chạy PlayMode từ `Init` cho điều hướng, preview cho trạng thái cần dữ liệu gameplay.
- Phần chỉ xác minh được khi có gameplay thật (ví dụ thời điểm session phát sự kiện thua): dựng đến mức chạy được qua preview, ghi trigger/dữ liệu cần nối và giữ **chưa xác minh**. Ghi kết quả preview và kết quả qua session ở hai cột riêng.
- Thiếu asset hay bằng chứng gốc: ghi ID, phần đã dựng và điều kiện cần bổ sung; không chặn gameplay vô thời hạn vì mục đó.

## Nối gameplay vào UI

Dùng dữ liệu và sự kiện thật từ catalog, session và tiến trình tại các điểm bind đã thử bằng preview. `UIController` nhận dữ liệu hiển thị và gửi yêu cầu; session quyết định kết quả; controller gameplay/scene có sẵn điều phối (R2). Phát lại các ca chờ tích hợp từ `Init` qua thao tác thật: giá trị HUD, thứ tự và thời điểm popup, khóa/mở input, đích retry/next/thoát, tác động save. Chạy lại ca UI liên quan sau khi đổi sang dữ liệu thật.

## Danh mục từ bản gốc

1. Đi theo luồng người chơi, rồi rà hierarchy, prefab, scene, atlas, font, animation, binding để tìm chi tiết khó thấy. Mở popup từ từng bối cảnh: Settings trong Menu và trong Game có thể là hai prefab.
2. Tách thành mục khi thành phần có asset, mode render, layout, trạng thái, vùng chạm hoặc mốc animation cần đối chiếu riêng. Nhóm bản lặp cùng asset và hành vi; override giữ ca riêng.
3. Ghi prefab/đường dẫn hierarchy, ID sprite/font/material, trạng thái và nguồn giá trị (**đọc trực tiếp**, **đo runtime**, **suy luận**). Asset hoặc cách render chưa xác định thì giữ mục mở, đánh dấu xấp xỉ.

| ID | Màn hình và trạng thái | Thành phần | Nguồn và giá trị | Bản Unity và ca kiểm | Trạng thái |
|---|---|---|---|---|---|
| GAME-SETTINGS-FRAME | Game → Settings mở ổn định | Viền khung và nền lòng | Path ID, `Image.type`, `Sprite.border`, rect, crop góc | Prefab/GUID, cùng trạng thái, crop góc | Chưa xác minh |
| GAME-SETTINGS-RESUME | Game → Settings → Resume | Nút, chữ, đích khi bấm | Sprite theo trạng thái, hitbox, font, mốc trả input | Ảnh thường/nhấn, phát lại qua nút trong Game View | Chưa xác minh |

Template đầy đủ: [`templates/evidence-table.md`](../templates/evidence-table.md).

## Chi tiết và thứ tự lớp

Áp dụng cho mọi nhóm UI trong phạm vi. Ở **L1** chỉ cần bước 1 và 3 cho lớp nhìn thấy rõ; **L2** làm đủ 1–4; **L3** thêm bước 5 cho mọi chi tiết. Phần dữ liệu và hành vi của từng nhóm làm theo [scroll-and-runtime-ui.md](scroll-and-runtime-ui.md) (mục "Áp dụng cho mọi thành phần UI").

1. **Kiểm kê chi tiết nguồn:** nền, khung, viền, góc, mép sáng, bóng, lớp phủ, vạch chia, icon, text, badge, fill, handle, mask, hiệu ứng, kể cả lớp ẩn và đối tượng sinh lúc chạy. Xác định mỗi chi tiết vẽ trong sprite, material, mesh, Spine hay GameObject riêng.
2. **Thứ tự vẽ và che khuất:** parent, sibling index, Canvas/render mode, `overrideSorting/sortingOrder`, sorting layer, mask/stencil, alpha, trạng thái bật; code/animation thay đổi chúng.
3. **Ánh xạ sang bản dựng:** rect, anchor/pivot, trim/padding, PPU/border, scale, material, font, màu, thứ tự vẽ. Đọc lại instance sau layout và binding để bắt lớp bị tắt, alpha 0, sai sibling, bị crop.
4. **Trạng thái và chuyển động** có thật trong nguồn: mở/đóng, normal/pressed/selected/disabled/locked, rỗng/có dữ liệu, min/max, popup chồng; frame trước và sau thao tác.
5. **Đối chiếu ở kích thước thật:** crop góc, cạnh, vùng giao lớp ở cùng viewport và mốc; frame giữa animation; px lệch.

Chi tiết đã nằm trong sprite, font material hoặc shader gốc thì giữ cách biểu diễn đó, không thêm lớp viền hay bóng trùng. Instance cùng cấu hình dùng chung bằng chứng; khác kích thước, mask, parent, thứ tự lớp hay trạng thái thì cần ca riêng.

## Gỡ thành phần UI dư

- Xác định phần thừa do template, bản dựng cũ hoặc preview để lại bằng cách đối chiếu scene, prefab và runtime gốc, kể cả phần ẩn và nhánh lỗi.
- Lần serialized reference, binding, event và caller. Gỡ GameObject/component dư ở scene/prefab của title. Logic dùng chung còn phục vụ game khác thì để title bỏ binding và giữ tương thích. Chỉ xóa asset dùng chung khi đã kiểm tra mọi nơi dùng. Không áp dụng cho cấu trúc framework ([framework.md](framework.md), R3).
- Kiểm tra hierarchy lúc mở scene và PlayMode qua entry point thật, thử lại nhánh từng dùng phần tử đó. Ví dụ: gốc hiển thị tiến trình bằng ly và chữ Loading → gỡ slider và nhãn phần trăm khỏi Init, chuyển thành binding tùy chọn nếu framework còn dùng, rồi kiểm tra loading, lỗi/Retry, chuyển scene.

## Init và chuyển cảnh

- Ghi từ lúc mở app đến frame đầu có thể thao tác. Tách splash hệ điều hành, splash engine, loading trong `Init`, onboarding, overlay chuyển scene và màn đích. Cold start và Home → Game là hai ca riêng.
- Mỗi pha: nền, logo, lớp che, progress/spinner, font, audio, Safe Area, thứ tự vẽ, nguồn giá trị progress, các mốc hiện/mờ/đầy/đổi scene/lộ màn đích/mở input và thời lượng theo timecode.
- Thử các nhánh có thật: cold start lần đầu, có save, resume, vào thẳng gameplay, Menu → Game, next/retry, về Menu. Ghi riêng phần Android không quan sát được trong Editor (ví dụ splash hệ điều hành).

## Nghiệm thu từng thành phần

1. Phát lại qua entry point và control thật, cùng level, biến thể, locale, trạng thái, viewport, Safe Area và mốc `t=0`. Kiểm tra cấu hình màn hình thứ hai khi layout hoặc 9-slice phụ thuộc viewport.
2. Lưu ảnh toàn màn và crop chi tiết; giữ ảnh thô. Dùng [`scripts/image_diff.py`](../scripts/image_diff.py) để đo khác biệt theo vùng. Công cụ capture thay đổi canvas/camera/scale thì xác nhận ảnh tái hiện đúng Game View.
3. Kiểm tra hình **và** hành vi qua chuỗi mở → ổn định → thao tác → đóng. Popup: dim phủ đúng vùng, lớp trước/sau đúng, nút đi đúng đích, input phía sau bị chặn rồi mở lại.
4. Đối soát danh mục và đóng mục theo [quy tắc đóng mục](evidence-and-parity.md) (mục "Quy tắc đóng mục").
