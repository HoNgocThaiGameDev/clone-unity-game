# Tích hợp GameFrameWorkPackage

Đọc khi tạo game mới trên framework, khi đổi luồng giữa các scene hoặc khi cần quyết định đặt code ở đâu. Đây là **nơi duy nhất** định nghĩa quy tắc framework và controller; các tài liệu khác chỉ trỏ về đây.

## Phiên bản

- Framework tham chiếu: [GameFrameWorkPackage](https://github.com/HoNgocThaiGameDev/GameFrameWorkPackage). Không dùng commit ghim sẵn trong skill. Đọc phiên bản thực tế của dự án: `git -C <framework> describe --tags`, `git rev-parse HEAD` và `ProjectSettings/ProjectVersion.txt`. Ghi tag, commit và Unity editor vào manifest.
- Dùng phiên bản người dùng chỉ định nếu có. Với dự án đã có core, giữ phiên bản đang dùng trong đợt sửa hiện tại trừ khi người dùng yêu cầu nâng cấp.
- Tên class trong tài liệu này (`UIController`, `UIPage`, `GameLoading`, `Initializer`, `InitModule`, `MenuController`, `GameController`, `Project Init Settings`) là tên thường gặp. Luôn xác nhận bằng mã của đúng phiên bản trong repo trước khi dựa vào chúng.

## Quy tắc cốt lõi

### R1. Dùng lại framework, hạn chế sửa core

- Framework là nền có sẵn để tích hợp, không phải phần cần viết lại. Ưu tiên API và cấu hình hiện hữu của Init, controller scene, UI/page/popup, observer/event bus, save, audio, tween, haptic và pool.
- Giữ dịch vụ tái sử dụng trong `Assets/NebulaSoft Core`. Đặt cấu hình title, luật, save model, board, prefab, presentation, Level Editor và schema riêng trong `Assets/Project Files`. Nối dịch vụ qua `Project Init Settings`/`InitModule`.
- Không thêm API core, extension, registry/filter, đổi bootstrap hay lifecycle dùng chung chỉ vì tiện. Chỉ sửa core khi đã xác nhận không có cách tích hợp qua khả năng hiện hữu; ghi chức năng thiếu, API/hook đã kiểm tra và diff tối thiểu, giữ tương thích.
- Trước mỗi cụm tích hợp và trước bàn giao, rà diff core so với phiên bản đã ghi. Gỡ thay đổi do mình tạo không còn cần; không reset hoặc ghi đè thay đổi của người dùng.

### R2. Dùng controller có sẵn, không tạo controller mới

- Ánh xạ từng trách nhiệm (bootstrap/loading, scene, menu, gameplay, UI/popup, input, save, audio, tween, observer) vào class, instance, API và callback đang có trước khi sửa. Thiếu một hàm thì bổ sung tối thiểu ngay trên controller đó.
- Không tạo `GameManager`, `UIManager`, coordinator, router, presenter, scene-flow override, singleton tổng hay lớp kế thừa thay controller để chuyển quyền điều phối ra ngoài controller hiện hữu. Không biến controller cũ thành vỏ rỗng chỉ forward sang hệ mới.
- **Được phép thêm:** dữ liệu, cấu hình, mechanics thuần, renderer/Graphic, item view, prefab nội dung. Chúng chỉ làm trách nhiệm cục bộ, không sở hữu chuyển scene, registry popup, vòng đời game hay event bus thay thế.
- Chỉ đổi kiến trúc khi người dùng yêu cầu rõ. Với dự án có lớp điều phối tự viết từ lượt trước: kiểm kê caller, state, subscription và serialized references, chuyển từng trách nhiệm về controller framework, xác minh rồi mới gỡ lớp dư; giữ GUID và dữ liệu.
- Nghiệm thu bằng đường gọi thực: thao tác người chơi → controller framework → module/service/model → cập nhật UI qua `UIController` và observer hiện hữu. Kiểm tra không có chủ sở hữu điều phối song song và không có listener/instance trùng sau khi mở lại hoặc chuyển scene.

### R3. Bảo toàn cấu trúc scene/prefab

- Đọc hierarchy, component, registry page/cache, prefab/variant, serialized binding và luồng Init/Show/Hide/Close trước khi chỉnh. Sửa hình, layout, animation và binding ngay trong page/popup, scene và prefab có sẵn.
- UI tĩnh phải hiện và chỉnh được trong Edit Mode bằng hierarchy/prefab và serialized references. Runtime chỉ bind dữ liệu, đăng ký sự kiện, đổi trạng thái và tạo item động từ prefab; không dựng lại cây UI tĩnh trong `Awake/Init/Start`.
- Không dùng công cụ setup để `NewScene` rồi ghi đè `Init/Menu/Game`, xóa root `UIController`, gộp mọi popup vào một page tự quản, xóa registry/cache hay bỏ liên kết prefab. Công cụ migration phải sửa đúng đối tượng hiện có, giữ GUID/fileID và chạy lại không nhân đôi hay làm mất đối tượng. Giữ `.meta` khi di chuyển asset.
- Quyền [gỡ UI dư](ui-reconstruction.md) (mục "Gỡ thành phần UI dư") chỉ áp dụng cho chi tiết hiển thị/binding thừa của title, không cho phép xóa hoặc thay cấu trúc framework.
- Nghiệm thu cả Edit Mode và Play Mode: hierarchy/prefab còn chỉnh được, `UIController` đăng ký đúng page, popup đi qua Show/Hide/Close hiện hữu, input/pause trả lại đúng, không có manager trùng, observer không đăng ký lặp. Ảnh runtime không đủ nếu scene ngoài Play chỉ là khung rỗng.

## Ba scene và ranh giới trách nhiệm

Thứ tự build: `Init.unity` → `Menu.unity` → `Game.unity`. Lượt chơi thông thường đi từ `Init`.

| Scene | Trách nhiệm | Sẵn sàng khi |
|---|---|---|
| `Init.unity` | `GameLoading`/`Initializer` khởi tạo core, khôi phục save, hiển thị UI loading riêng của framework. | Core và save sẵn sàng; loading, progress, thời gian tối thiểu và fade lấy từ bằng chứng bản gốc. |
| `Menu.unity` | Root UI chứa `UIController` và page/popup (mặc định, xem bên dưới). Controller menu khởi tạo UI ở lần vào đầu và gửi Play/chọn level qua controller framework. | UI bind xong, tiến trình hiển thị đúng. |
| `Game.unity` | Session sở hữu level, input, board, rules, mô phỏng, obstacle, booster. HUD/popup thuộc UI persistent. | Catalog/board và UI đã bind, animation vào màn đạt mốc mở input. |

- Controller gameplay/scene có sẵn điều phối chọn level, bắt đầu, replay, revive, next, về Menu, lưu và áp dụng kết quả (R2). UI gửi intent và hiển thị state; session của title cung cấp luật và kết quả.
- Mỗi lúc chỉ có một chủ sở hữu việc chuyển scene. Chuyển scene Single cho nội dung, giữ root UI và overlay; chờ scene báo sẵn sàng rồi reveal. Với startup vào thẳng Game, vào Menu dưới overlay và chuyển tiếp trước khi Menu hiện. Phục hồi input/overlay khi chuyển scene thất bại.

### Vị trí UIController (mặc định, có thể ghi đè)

**Mặc định:** một `UIController` persistent đặt trong `Menu.unity`, không ở `Init`. Nếu dự án hoặc người dùng đã chọn cách khác (ví dụ đặt ở Init), theo dự án và ghi lại lựa chọn trong manifest; các kiểm tra dưới đây đổi số lượng theo đó.

**Lưu ý về game mẫu của framework:** ở v1.9.3, `Assets/Project Files/Game/Scenes/Game.unity` của game mẫu có `UIController` riêng (mỗi scene một instance, không persistent). Cấu hình mặc định của skill vì vậy là một bước chuyển đổi chứ không phải trạng thái sẵn có. Trước khi chuyển: đọc `UIController.cs` của đúng phiên bản (instance tĩnh, `Init`/`InitPages`, `CachedPages`), kiểm tra code có giả định mỗi scene một controller hay không, và hỏi người dùng nếu dự án đang chạy ổn với mô hình mỗi scene một controller.

- Lần vào Menu đầu, `UIController` khởi tạo và giữ root bằng `DontDestroyOnLoad`. Game dùng lại instance này. Khi quay về Menu, bản trong scene bị nạp lại phải bị vô hiệu hóa và hủy trước khi hiển thị, đăng ký page hay nhận input.
- Khởi tạo registry và page một lần sau khi core/save sẵn sàng. Tách bind UI khỏi bắt đầu session: đăng ký HUD không tạo board khi còn ở Menu; vào Game tạo session mới, rời Game hủy session và phần tử động, giữ UI đã author.
- Khi đổi scene: đóng popup qua callback hiện hữu, nhả input/pause, hủy animation và subscription của session cũ, cập nhật camera/world projection và Safe Area. Không giữ reference tới camera, board hay actor của scene đã unload.
- Registry dùng type làm key: một page cho mỗi type. Settings có hai giao diện Menu/Game thì dùng hai content context trong cùng page hoặc hai type page rõ ràng; không thêm `UIController` thứ hai.
- Kiểm tra Init → Menu → Game → Menu → Game, retry/next và popup sau mỗi lần chuyển. Với cấu hình mặc định: scene asset Init **0**, Menu **1**, Game **0** `UIController`; runtime luôn đúng một instance persistent cùng ID sau lần vào Menu đầu. Kiểm tra object inactive, popup registry, `Time.timeScale` và references sau unload. Dùng [`templates/Editor/UIControllerSceneAudit.cs`](../templates/Editor/UIControllerSceneAudit.cs) để đếm trong scene asset.

## Kết quả và preview

- Một lượt hoàn tất chỉ áp dụng thưởng và ghi tiến trình một lần. Preview phục vụ đối chiếu dùng session riêng và không ghi đè tiến trình thật.
- Chỉ bật module ngoài phạm vi mặc định (quảng cáo, Firebase, tracking) khi người dùng yêu cầu. Dựng phản hồi và luồng game qua adapter framework cần thiết.
- Với pause, Back, xuống nền, replay hoặc vào lại level, kiểm tra theo [evidence-and-parity.md](evidence-and-parity.md) (mục "Gián đoạn và quay lại").
- Dùng catalog level và dữ liệu cơ chế của title. Nếu dự án có Level Editor hoặc workbook, nhập qua importer/catalog đang dùng để dữ liệu mới xuất hiện ở cả Editor và gameplay; xem [level-data-and-editor.md](level-data-and-editor.md).
