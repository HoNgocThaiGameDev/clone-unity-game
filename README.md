# Clone Unity Game

Skill Codex tiếng Việt để dựng hoặc sửa game Unity casual puzzle từ bản Android của dự án bạn sở hữu hoặc được phép tái dựng. Quy trình bao gồm kiểm kê UI và gameplay, tích hợp scene và prefab trên Unity, phục hồi dữ liệu level và làm Level Editor có `Import Excel`.

## Cài cho dự án Unity

Chạy ở thư mục gốc của dự án Git. Lệnh yêu cầu thư mục đích chưa có bản skill cài sẵn.

```bash
git clone https://github.com/HoNgocThaiGameDev/clone-unity-game.git .agents/skills/clone-unity-game
```

Để dùng trên nhiều dự án, clone vào thư mục `~/.agents/skills/clone-unity-game` của người dùng. [Tài liệu vị trí skill của Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## Dùng trong Codex

```text
Dùng $clone-unity-game để kiểm tra Init, Menu và HUD của bản Android nội bộ. Đối chiếu với dự án Unity hiện tại rồi sửa những mục lệch trong prefab và binding.
```

Bắt đầu từ [SKILL.md](SKILL.md). Hướng dẫn tích hợp framework, nghiệm thu UI, gameplay và dữ liệu level nằm trong [references](references/). [GameFrameWorkPackage](https://github.com/HoNgocThaiGameDev/GameFrameWorkPackage) là framework tham chiếu khi dùng quy trình Init → Menu → Game của repo này.
