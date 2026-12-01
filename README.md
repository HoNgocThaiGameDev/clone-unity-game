# Clone Unity Game

Skill tiếng Việt để dựng hoặc sửa game Unity casual puzzle từ bản Android của dự án bạn sở hữu hoặc được phép tái dựng. Quy trình bao gồm kiểm kê UI và gameplay, tích hợp scene và prefab trên [GameFrameWorkPackage](https://github.com/HoNgocThaiGameDev/GameFrameWorkPackage), phục hồi dữ liệu level và làm Level Editor có `Import Excel`. Dùng được với Claude Code và Codex.

## Cài đặt

Chạy ở thư mục gốc của dự án Unity. Thư mục đích phải chưa có bản skill cài sẵn.

**Claude Code** (theo dự án):

```bash
git clone https://github.com/HoNgocThaiGameDev/clone-unity-game.git .claude/skills/clone-unity-game
```

Dùng cho mọi dự án: clone vào `~/.claude/skills/clone-unity-game`.

**Codex** (theo dự án):

```bash
git clone https://github.com/HoNgocThaiGameDev/clone-unity-game.git .agents/skills/clone-unity-game
```

Dùng cho mọi dự án: clone vào `~/.agents/skills/clone-unity-game`. [Vị trí skill của Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## Cách dùng

Claude Code tự nạp skill khi yêu cầu khớp mô tả; có thể gọi thẳng bằng `/clone-unity-game`. Codex dùng `$clone-unity-game`.

```text
Dùng clone-unity-game để kiểm tra Init, Menu và HUD của bản Android nội bộ ở mức L2. Đối chiếu với dự án Unity hiện tại rồi sửa những mục lệch trong prefab và binding.
```

Nên nêu trong yêu cầu: phạm vi (màn/luồng/level), mức nghiệm thu (L1 smoke, L2 parity chính, L3 pixel parity), serial thiết bị ADB và package của bản gốc.

## Công cụ ngoài

Bắt buộc: Unity Editor đúng phiên bản dự án, `git`, `python3`. Tùy phạm vi: `adb`, `ffmpeg`/`ffprobe`, Python `UnityPy` và `Pillow`, Ghidra, Cpp2IL, JADX, MCP REA/angr, Unity MCP. Chạy `scripts/preflight.sh` để xem máy đang có gì; skill tự chọn phương án thay thế khi thiếu.

## Cấu trúc

| Đường dẫn | Nội dung |
|---|---|
| `SKILL.md` | Điểm vào: preflight, chọn loại việc, quy tắc bắt buộc, trình tự |
| `references/framework.md` | Quy tắc GameFrameWorkPackage, controller, ba scene, UIController |
| `references/tools.md` | Preflight, headless, trích xuất APK, dịch ngược |
| `references/evidence-and-parity.md` | Mức nghiệm thu L1–L3, quy tắc đóng mục, hồ sơ, báo cáo |
| `references/flow-coverage.md` | Quét toàn luồng, UI cần mở khóa, đối soát bàn giao |
| `references/ui-reconstruction.md` | Quy trình dựng và nghiệm thu UI |
| `references/ui-details.md` | Safe Area, tab, 9-slice, shape, thanh tiến trình |
| `references/scroll-and-runtime-ui.md` | Dữ liệu, binding, vùng cuộn, Leaderboard |
| `references/gameplay-objects.md` | Quét và tái dựng GameObject gameplay |
| `references/level-data-and-editor.md` | Dữ liệu level, Level Editor, Import Excel |
| `references/runtime-event-storage.md` | Track runtime, mở event, storage bằng chứng |
| `scripts/` | Preflight, ADB capture, trích xuất UnityPy, so ảnh, sinh workbook mẫu, kiểm tra link |
| `templates/` | Manifest schema, bảng hồ sơ, `.gitignore` bằng chứng, workbook mẫu, script Editor (đọc xlsx, đếm UIController) |
| `examples/` | Một lượt sửa lỗi trọn vẹn |
| `evals/evals.json` | Bộ prompt kiểm tra hành vi của skill |

## Bảo trì

Chạy `python3 scripts/check_skill_links.py` sau khi sửa tài liệu. Script báo link hỏng và link anchor (`file.md#...`), vì anchor tiếng Việt dễ gãy khi đổi tiêu đề; tham chiếu mục bằng tên file kèm `(mục "Tên mục")`.
