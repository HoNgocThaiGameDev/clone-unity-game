# Hồ sơ đối chiếu: <Tên game> – <đợt làm việc>

- Manifest: `Evidence/Storage/<package>/<version-hash>/manifest.json`
- Mức nghiệm thu: L2 · Ưu tiên đã làm: P0
- Bản gốc: `<package>` `<versionName>` (`<versionCode>`) · thiết bị `<serial>` `<resolution>`
- Bản Unity: `<editorVersion>` · framework `<tag>` · commit `<projectCommit>`

Trạng thái: **đạt** · **sai lệch** · **chưa xác minh** · **ngoài phạm vi** (kèm lý do).
Nguồn giá trị: **đọc trực tiếp** · **đo runtime** · **suy luận**.

## Tổng hợp

| Phần | Đạt | Sai lệch | Chưa xác minh | Ngoài phạm vi | Tổng |
|---|---|---|---|---|---|
| Init và chuyển cảnh | | | | | |
| UI và popup | | | | | |
| Cấu trúc gameplay | | | | | |
| Dữ liệu level | | | | | |
| Luật và tiến trình | | | | | |
| Hiệu ứng | | | | | |

## Danh mục ca

| ID | Ưu tiên | Thành phần và trạng thái | Đầu vào và cách tái hiện | Asset gốc → Unity | Bằng chứng gốc, giá trị mong đợi | Bằng chứng Unity, kết quả đo | Trạng thái |
|---|---|---|---|---|---|---|---|
| MENU-PLAY-BTN | P0 | Menu → nút Play, normal/pressed | Save mới, 1080x2400, bấm Play | `ui_atlas:1234` → `Assets/Project Files/UI/Menu/PlayButton.prefab` | `cap-001.mp4` 00:03.20, sprite pressed scale 0.95, vào Game sau 0.4s (đo runtime) | `unity-001.mp4` 00:03.18, scale 0.95, 0.42s | đạt |
| GAME-HUD-MOVES | P0 | HUD → số lượt sau một nước đi hợp lệ | L002, nước đi o1→(1,0) | `font:88` → `HUD.prefab/Moves` | Giảm 18→17 sau khi tile dừng, không phải lúc chạm (đo runtime) | Giảm ngay lúc chạm | sai lệch |
| GAME-SETTINGS-FRAME | P1 | Game → Settings mở ổn định, khung 9-slice | Mở từ nút bánh răng trong Game | `path_id 5521` border (24,24,24,24) → `SettingsPopup.prefab/Frame` | crop góc trên-trái (đọc trực tiếp) | — | chưa xác minh |

## Ghi chú sai lệch đang mở

- `GAME-HUD-MOVES`: mốc lệch đầu tiên là lúc tile chạm ô; nguồn nghi ngờ là `MoveCounter` trừ lượt trong `OnInputAccepted` thay vì sau khi board ổn định.
