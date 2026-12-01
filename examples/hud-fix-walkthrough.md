# Ví dụ: sửa lỗi bộ đếm lượt trên HUD

Một lượt sửa lỗi hẹp, làm trọn từ yêu cầu đến báo cáo. Dùng làm mẫu về độ dài và mức chi tiết; tên file, ID và số liệu là minh họa.

## Yêu cầu

> Bản Unity trừ lượt ngay khi tile chạm ô, bản gốc trừ sau khi tile dừng hẳn. Sửa giúp. Ảnh và video đính kèm.

## 1. Preflight và phạm vi

- `scripts/preflight.sh`: có `adb`, `ffprobe`, Unity MCP; không có Ghidra (không cần cho ca này).
- Loại việc: **sửa lỗi cụ thể**. Mức nghiệm thu: **L2** (người dùng không nói). Phạm vi: HUD `Moves` trong `Game.unity` và mọi nơi dùng chung component đếm lượt.
- Ghi manifest: package, versionName của bản gốc trên thiết bị người dùng, Unity `6000.6.8f1`, framework `v1.9.3`, `acceptanceLevel: L2`, `taskType: bugfix`.

## 2. Tái hiện trên bản gốc

- Bắt đầu từ video người dùng gửi; chỉ quay thêm vì video gốc 30 fps không đủ thấy mốc dừng:
  `scripts/adb_capture.sh record <serial> Evidence/Storage/<pkg>/<ver>/moves/cap-001.mp4 10`
- `ffprobe` cho 60 fps. Lấy `t=0` tại frame tile chạm ô. Số lượt đổi 18→17 ở +0.38s, cùng frame tile hết nảy (**đo runtime**).
- Lặp 3 lần trên level L002: độ trễ 0.37–0.40s, luôn trùng mốc tile dừng. Không cần dịch ngược.

## 3. Tìm nguồn trong bản Unity

- Đọc `MoveCounter` (module của title trong `Project Files`) và controller gameplay của framework. Lượt bị trừ trong handler `OnInputAccepted`, trước khi animation chạy.
- Board đã phát sự kiện `BoardSettled` qua observer hiện có. Không cần controller mới (framework.md, R2): chuyển chỗ trừ lượt sang `BoardSettled` trong chính session của title.

## 4. Sửa và kiểm tra

- Diff gồm 1 file trong `Assets/Project Files/Game/Scripts/`, không sửa `NebulaSoft Core`.
- PlayMode từ `Init` → Menu → L002, đi đúng nước như bản gốc, quay Game View 60 fps: số đổi ở +0.39s.
- Hồi quy: thua do hết lượt vẫn mở popup thua sau nước cuối; booster "Undo" vẫn hoàn lượt đúng (dùng chung `MoveCounter`).

## 5. Hồ sơ và báo cáo

| ID | Ưu tiên | Thành phần và trạng thái | Bằng chứng gốc | Bằng chứng Unity | Trạng thái |
|---|---|---|---|---|---|
| GAME-HUD-MOVES | P0 | HUD số lượt sau nước đi hợp lệ | `cap-001.mp4` +0.38s (3 lượt: 0.37–0.40s) | `unity-001.mp4` +0.39s | đạt |
| GAME-LOSE-OUTOFMOVES | P0 | Popup thua khi hết lượt | video người dùng | PlayMode, popup sau nước cuối | đạt |
| GAME-BOOSTER-UNDO | P1 | Undo hoàn lượt | chưa quay trên bản gốc | PlayMode, hoàn 1 lượt | chưa xác minh |

Báo cáo gửi người dùng:

> Đã sửa: số lượt giờ chỉ giảm khi board dừng (Unity +0.39s, bản gốc +0.37–0.40s, đo trên video 60 fps). Thay đổi nằm trong 1 file của title, không đụng framework. Đã chạy lại ca thua do hết lượt (đạt). Undo chạy đúng trong PlayMode nhưng chưa đối chiếu với bản gốc, nên vẫn để chưa xác minh. So sánh là liên môi trường (Android gốc với Unity Editor). Chưa build APK.
