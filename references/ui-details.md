# Chi tiết UI: bố cục, Safe Area, tab, 9-slice, shape và thanh tiến trình

Đọc mục tương ứng khi thành phần đang dựng thuộc loại đó. Quy trình chung (danh mục, thứ tự lớp, nghiệm thu) nằm ở [ui-reconstruction.md](ui-reconstruction.md). Mức độ kiểm tra theo [mức nghiệm thu](evidence-and-parity.md) đã chốt: các ca đánh dấu **[L3]** chỉ bắt buộc ở mức pixel parity.

## Bố cục, text và trạng thái điều khiển

- Ưu tiên số đo sau `CanvasScaler` và layout thực. Ghi `renderMode`, reference resolution, scale mode/match, sorting, safe inset, anchor, pivot, rect, padding, spacing, alignment, mask/clipping và overrides. So bounds của `RectTransform`, bounds pixel nhìn thấy sau trim và vùng bấm.
- Text: font asset/fallback, weight, size, alignment, line/character spacing, wrap, overflow, autosize, màu, outline/underlay, material. So baseline, glyph, số dòng và padding trong cùng locale. Với giá trị động, thử một giá trị dài có thật hoặc biên của trường.
- Button, toggle, tab, slider, badge, counter: chỉ dựng trạng thái có thật (normal, pressed, selected, disabled, locked, on/off, đủ/thiếu tài nguyên). So sprite, màu, alpha, scale, icon theo từng trạng thái; kiểm tra điều kiện đổi, callback, target graphic, hitbox, raycast. Rà chạm nhanh, bấm ngoài popup, Back và popup lồng khi bản gốc có.
- HUD bám board: tách lớp màn hình khỏi lớp bám world. Ghi camera, FOV/orthographic size, phép chiếu, sorting/depth. Đối chiếu thời điểm HUD đổi theo lượt, combo, mục tiêu, countdown, thưởng, cảnh báo.
- Nội dung cuộn: theo [scroll-and-runtime-ui.md](scroll-and-runtime-ui.md).

## Safe Area

Phân loại từng thành phần theo việc người chơi cần đọc/chạm hay chỉ là lớp hình phủ tới mép.

| Vùng | Thành phần điển hình | Cách đặt |
|---|---|---|
| Trong Safe Area | Label số coin và icon đi kèm, điểm, mục tiêu, tiến trình, nút Back, booster, tab, chữ và nút trong popup | Trong container Safe Area hiện có của framework, kể cả toàn bộ vùng chạm |
| Ngoài Safe Area | Nền màn hình, nền thanh tràn mép, dim sau popup, fade chuyển cảnh | Dưới Canvas/parent bằng toàn viewport; lớp phủ toàn màn dùng stretch bốn cạnh, offset 0 |

Tách prefab khi một cụm có cả hai loại (ví dụ nền thanh HUD tràn mép trên, icon và số coin nằm trong Safe Area). Lớp trang trí để input đi qua; lớp chắn chạm của modal/chuyển cảnh chỉ chặn trong thời gian cần và phải nhả input khi kết thúc. Kiểm tra một tỷ lệ dọc chuẩn và một cấu hình có notch, kể cả lúc popup mở hoặc fade đang chạy.

## Tab navigation

Lập sơ đồ tab theo từng màn: vị trí, thứ tự, đích, tab mặc định, tab khóa và điều kiện mở, badge, animation và âm thanh khi chuyển. Quản lý trang và trạng thái tab bằng `UIController` và controller menu có sẵn ([framework.md](framework.md), R2).

1. **Quét lớp từ nguồn.** Nền thanh, mép trên/dưới, viền, góc bo, bóng, highlight, vạch chia, khung tab thường/chọn, phần nhô sau icon, icon, label, badge. Xác định viền nằm trong sprite, shader hay đối tượng riêng; rà child inactive và phần đổi thứ tự khi chọn tab.
2. **Ghi thứ tự vẽ.** Parent, sibling index, Canvas `overrideSorting/sortingOrder`, mask, alpha, trạng thái bật. Spine: skin, attachment, slot, draw order. Ghi quan hệ che tại chỗ giao (mép thanh sau khung tab chọn, icon đè phần nhô…).
3. **Ánh xạ sang Unity.** Đúng `Image.type`, border/PPU (xem 9-slice). Kiểm tra trường hợp viền có asset nhưng bị nền, mask hay canvas khác che.
4. **Phát lại từng tab** ở các trạng thái có thật. So tab vừa bỏ chọn và vừa được chọn; với chuyển động lấy frame trước, giữa, sau **[L3]**.
5. **Hành vi:** chọn lại tab đang mở, Back, popup phủ tab, chạm nhanh nhiều tab, quay về từ gameplay; giữ/đặt lại trang con, vị trí cuộn, tab được chọn theo bản gốc.

## 9-slice và import sprite

1. Xác định kiểu vẽ của **từng lớp** từ serialized data hoặc runtime: `Image.type`, sprite/override, `m_PreserveAspect`, `m_FillCenter`, `m_PixelsPerUnitMultiplier`, fill method/origin, material. `Simple`, `Sliced`, `Tiled`, `Filled`, `RawImage`, shader riêng và Spine có thể trông giống nhau ở một kích thước. Gốc dùng `Simple` thì giữ `Simple`.
2. Với `Sliced`: lấy sprite rect, trim/padding, rotation trong atlas, pivot, `Sprite.border` theo thứ tự **trái, dưới, phải, trên** (pixel nguồn), PPU và `referencePixelsPerUnit` của Canvas. PNG xuất ra không chứa border; giữ mapping để nhập lại border đúng sprite và giữ `.meta`. Import `Sprite (2D and UI)`, `Full Rect` khi cần mesh chữ nhật.
3. Đọc lại mode, sprite, border, PPU/multiplier, `fillCenter`, rect trên instance sau layout/binding. Kiểm tra filter, compression, atlas padding khi có seam. `RawImage` không xử lý `Sprite.border`. Fallback procedural là xấp xỉ cho tới khi có bằng chứng.
4. Thiếu border: đọc lại asset/atlas/variant; chỉ có ảnh runtime thì đo ở hai kích thước của cùng kiểu khung. Một ảnh duy nhất chỉ xác nhận khung ở kích thước đó.
5. Nghiệm thu tại kích thước gốc và một kích thước khác nếu component co giãn, thay rect qua layout và giữ `localScale`. Kiểm tra góc, độ dày cạnh, fill tâm, seam, padding; thử kích thước nhỏ nhất thực tế **[L3]**.

Tham khảo: [uGUI Image](https://docs.unity3d.com/Packages/com.unity.ugui@2.0/manual/script-Image.html) · [Sprite.Create và đơn vị border](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Sprite.Create.html). Kiểm tra `Image.cs` đúng phiên bản uGUI của dự án.

## Shape bo góc, viền mảnh và bóng

Áp dụng cho tile, card, quân cờ, khối có góc bo hoặc viền mảnh.

- Lần từng biểu diễn của cùng artwork: mesh trên bàn, hình trong khay, flying image, hình nghiêng khi va chạm, mảnh vỡ, ảnh thưởng. Dùng chung texture không đảm bảo cùng silhouette; ghi nguồn shape, alpha/mask, padding, UV, material của từng trạng thái.
- Đo contour ngoài và mặt trong: bán kính cố định hay theo phần trăm, điểm bắt đầu cạnh thẳng, đối xứng, bevel. So lúc đứng và lúc nghiêng.
- Giữ riêng viền mảnh, bevel/inset, highlight và bóng. Line tối mảnh có thể là viền thật, cạnh đáy, inset shadow hay bóng ngoài; không tự thêm outline quanh vật thể, không xóa đồng loạt. Rà đường tiếp giáp tile với well/frame để tránh hai viền chồng.
- Kiểm tra alpha sau trích xuất và sau import trên nền sáng, tối và nền gameplay. Texture opaque dành cho mesh 3D dùng lại cho uGUI sẽ lộ góc vuông; phục hồi bản UI có alpha hoặc mask đúng nguồn thay vì scale nhỏ hay tô nền.
- Nghiệm thu bằng crop 1:1 và ảnh toàn HUD ở các trạng thái có thật (trong khay, đang bay, nghiêng, va chạm, mảnh vỡ) và ở kích thước nhỏ nhất dùng trong game **[L3]**.

Ví dụ từ một dự án: tile Twirl & Pair có góc tròn mềm và line tối rất mảnh ở cạnh dưới. Lỗi xuất hiện khi tile bay hoặc nghiêng đổi sang quad vuông. Cách xử lý: giữ độ cong liên tục khi nghiêng, xác định đúng lớp tạo line, so ở tỷ lệ hiển thị thật; không tăng radius hay thêm outline theo cảm giác.

## Slider và thanh tiến trình

- Phân biệt slider tương tác (có handle) với progress/countdown chỉ hiển thị; không thêm núm kéo vào thanh hiển thị. Lần nguồn giá trị, min/max, hướng fill, easing, màu theo ngưỡng, trigger reset/pause.
- Tách track, viền/lip, bóng, vùng clip, fill, handle. Đo chiều cao, inset, bán kính hai đầu, độ dày viền ở scale runtime. Đầu fill giữa thanh có thể phẳng hoặc bo theo gốc; đầy phải khớp đầu còn lại, rỗng không để vệt màu.
- `Image.Type.Filled` cắt UV/geometry; border của sprite không giữ góc như `Sliced`. Khi cần góc cố định với phần trăm thay đổi, dùng khả năng hiện hữu của framework hoặc tách hình fill khỏi vùng clip theo cách vẽ gốc.
- Capture ở 0%, 50% và 100% (bắt buộc từ L2); thêm gần 0%, 25%, gần đầy và ngưỡng đổi màu **[L3]**. Slider tương tác: kéo hai đầu, chạm track, disabled. Countdown: giảm liên tục, pause/resume, reset, ẩn khi kết thúc.
