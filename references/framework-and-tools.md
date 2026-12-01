# Công cụ và tích hợp GameFrameWorkPackage

Đọc phần công cụ khi bắt đầu trích xuất hoặc điều tra thêm bản gốc. Đọc phần framework khi tạo game mới hoặc khi thay đổi luồng giữa các scene.

## Chạy headless

- Chạy bằng CLI, MCP qua `stdio` hoặc API cục bộ. Dùng ADB trên điện thoại hoặc instance BlueStacks đúng serial đã sẵn sàng để quan sát bản gốc. Trong lượt headless, dùng các công cụ nền để giữ desktop, chuột và bàn phím cho người dùng.
- Dùng bản xuất asset từ dự án hoặc công cụ trích xuất đã cấu hình. Nếu cần đọc thêm Unity asset ở lượt headless, dùng CLI của công cụ hoặc UnityPy qua Python trên bản sao dữ liệu đầu vào. Ghi tên và phiên bản công cụ thực tế. Dùng GUI khi người dùng yêu cầu.
- Với bản Unity, dùng MCP trên Editor đã kết nối khi công cụ hỗ trợ thao tác nền, hoặc chạy EditMode, PlayMode và validator tương thích qua batch mode. Dùng kết quả từ chế độ có render cho ca so hình. Ghi ca còn thiếu bằng chứng nếu môi trường headless hiện tại không tạo được khung hình tương ứng. Chỉ build khi người dùng yêu cầu.

## Dịch ngược logic native

Khi cần track hoặc mở event trên tiến trình đang chạy, dùng [quy trình runtime và storage](runtime-event-storage.md). Ghidra xác định đường gọi tĩnh; debugger/instrumentation quan sát và can thiệp runtime tại địa chỉ đã ánh xạ. Dùng đúng lớp thực thi khi gameplay thuộc managed hoặc JavaScript/WebView.

- Dùng REA với Ghidra headless để lần đường gọi, điều kiện và kiểu dữ liệu liên quan. Với IL2CPP, dùng metadata và binary cùng bản, đúng ABI. Tái sử dụng mapping class, field và method từ Cpp2IL khi có. Lưu công cụ, phiên bản binary, tên hàm nếu xác minh được, và cách quy đổi giữa file offset, RVA và địa chỉ được nạp.
- Khi có MCP `angr`, dùng API mà máy chủ công bố để nạp binary, lấy CFG và đọc mã giả của hàm cần kiểm tra. Với ELF IL2CPP lớn và đã biết phạm vi hàm, giới hạn vùng CFG bằng API phù hợp hoặc dùng Ghidra headless khi cần phân tích rộng hơn.
- Khi nhánh khó đọc và có cả hai decompiler, so kết quả mã giả để kiểm chứng. Khi chúng khác nhau, đối chiếu instruction, cấu hình serialized và runtime trước khi chốt hành vi. Dùng `ffprobe` để đọc timestamp và `ffmpeg` để lấy khung hình từ video ADB khi cần đo animation.

## Trích xuất từ bản gốc

1. Xác định đúng package và serial thiết bị. Dùng `adb devices -l` và `adb -s <serial> shell pm path <package>` để đối chiếu thiết bị và danh sách APK. Với bản gốc đã được phép phân tích, thu APK base và các split liên quan bằng ADB hoặc dùng bộ APK/XAPK người dùng đã cung cấp. Giữ từng file gốc cùng SHA-256, package, versionName/versionCode, ABI và nguồn thu. Ghi độ phân giải, mật độ, hướng màn hình, Safe Area nếu có, trạng thái level và thiết lập chất lượng của lượt quan sát.
2. Dùng bản xuất asset có sẵn hoặc đọc bổ sung qua UnityPy. Đặt đầu ra theo game và phiên bản. Giữ mapping đường dẫn nội bộ của container hoặc nhóm theo loại khi chỉ cần kiểm kê. Kiểm tra log, mapping và danh sách file đã xuất. Với gói nhiều split, ghi nguồn từng thành phần. Nếu parser lỗi, ghi phần thiếu và đổi công cụ cho định dạng tương ứng.
3. Dùng REA để kiểm kê manifest, engine, bundle, ABI và binary. Dùng angr và Ghidra headless theo phần dịch ngược logic native để tra call path và điều kiện từ startup/loading qua menu, gameplay, popup kết quả đến chuyển level. Với Unity IL2CPP, ghép binary đúng ABI với metadata cùng bản và ghi image base, địa chỉ hàm hoặc file offset theo cách ánh xạ đã xác nhận. Với Unity Mono, dùng assembly managed cho logic managed và Ghidra cho phần native liên quan. Lưu dấu vết hàm, cấu hình serialized và điều kiện biên. Nếu tên hàm hoặc luồng chỉ là suy luận, ghi như vậy.
4. Kiểm kê sprite, atlas, font, âm thanh, prefab/hierarchy, clip/keyframe, shader/material, particle, collider và level data. Giữ file archive hoặc bundle nguồn, file/path ID hay khóa tương đương, chế độ import, và đường dẫn asset Unity tương ứng. Xác minh asset thực sự được tham chiếu hoặc xuất hiện ở trạng thái cần dựng trước khi import. Giữ raw export tách khỏi asset runtime. Chỉ đưa asset được phép sử dụng vào dự án và tránh nhập khóa, thông tin ký hoặc cấu hình dịch vụ của bản gốc.

## Ghim framework và bảo toàn dự án

### Dùng lại framework đã chuẩn bị

Framework là nền có sẵn để tích hợp, không phải phần cần viết lại trong nhiệm vụ clone. Ưu tiên API và cấu hình hiện hữu của Init, controller scene, UI/page/popup, observer, save, audio, tween, haptic và pool. Tìm hook và binding trước khi sửa code; đặt dữ liệu, mechanics, renderer và authoring riêng trong `Assets/Project Files`.

Giữ nguyên `NebulaSoft Core` khi khả năng hiện hữu đủ dùng. Không tạo extension core, thêm registry/filter mới, đổi bootstrap hay lifecycle dùng chung chỉ vì cách đó thuận tiện. Khi thật sự thiếu chức năng, ghi chức năng thiếu cùng API/hook đã kiểm tra; sửa hẹp tại điểm phù hợp, giữ tương thích và kiểm ca ảnh hưởng. Mở rộng controller title có sẵn khi cần, giữ quyền điều phối ở chính controller đó; không dựng controller thay thế.

Trước mỗi cụm tích hợp và trước bàn giao, rà diff framework so với bản ghim. Gỡ các thay đổi do mình tạo không còn cần thiết; không reset hoặc ghi đè thay đổi của người dùng. Đánh giá kết quả bằng game chạy đúng trên nền framework, không bằng lượng code framework được sửa.

- Dùng [GameFrameWorkPackage](https://github.com/HoNgocThaiGameDev/GameFrameWorkPackage). Mặc định `v1.4.0`, commit `75734647bfd308b3dc8e9a344540b5c4d3fbd604`, Unity `6000.6.8f1`. Ghi tag, commit và Unity editor thực tế của dự án. Dùng phiên bản người dùng chỉ định nếu có. Với dự án đã có core, giữ phiên bản đang ghim trong đợt sửa hiện tại trừ khi người dùng yêu cầu nâng cấp.
- Giữ các service tái sử dụng trong `Assets/NebulaSoft Core`. Đặt cấu hình title, luật, save model, board, prefab và presentation riêng trong `Assets/Project Files`. Dùng `Project Init Settings` và `InitModule` để nối dịch vụ cần thiết. Tận dụng save, UI, Tween, Audio, Haptic và Pool. Giữ `.meta` khi di chuyển asset và kiểm tra reference sau khi import.
- Xem các tính năng trong game mẫu của framework như ví dụ tích hợp. Dùng catalog level và dữ liệu cơ chế của title. Nếu dự án có Level Editor hoặc workbook, đi qua importer và catalog đang dùng để dữ liệu nhập mới xuất hiện ở cả Editor và gameplay. Xem [dữ liệu level và Level Editor](level-data-and-editor.md) khi cần dịch ngược dữ liệu hoặc dựng công cụ authoring.

## Ba scene và ranh giới trách nhiệm

### Bảo toàn cấu trúc framework khi dựng title

- Đọc hierarchy, component, registry page/cache, prefab/variant, serialized binding và luồng Init/Show/Hide/Close của dự án hiện có trước khi chỉnh. Dùng đúng phiên bản framework đang ghim làm đối chiếu khi cấu trúc đã bị thay sai; không reset toàn dự án hay chép đè các thay đổi riêng của người dùng.
- Sửa hình, layout, animation và binding ngay trong các page/popup, scene và prefab có sẵn. Giữ `UIController`, `UIPage`, controller scene, Safe Area, cached pages và callback vòng đời. Tận dụng observer/event bus đang có để nối intent và dữ liệu. Component hiển thị, model, prefab/page nội dung hay module mechanics mới phải nằm dưới quyền điều phối của controller hiện hữu, tuân theo quy định bên dưới.
- UI tĩnh phải hiện và chỉnh được trong Edit Mode bằng hierarchy/prefab cùng serialized references. Runtime bind dữ liệu, đăng ký sự kiện, đổi trạng thái và tạo các item động từ prefab; không dựng lại toàn bộ cây UI tĩnh trong `Awake/Init/Start`. Khi cần preview, dùng cùng prefab và presenter của bản chạy.
- Không dùng công cụ setup để `NewScene` rồi ghi đè `Init/Menu/Game`, xóa root `UI Controller`, thay page mẫu bằng một page tổng tự quản lý mọi popup, xóa registry/cache hoặc bỏ liên kết prefab chỉ để dựng nhanh. Công cụ migration phải chỉnh đúng đối tượng hiện có, giữ GUID/fileID và thay đổi không liên quan; chạy lại không nhân đôi hoặc làm mất đối tượng.
- Quyền [gỡ UI dư](ui-reconstruction.md#gỡ-thành-phần-ui-dư) chỉ áp dụng cho chi tiết hiển thị/binding thừa đã xác minh của title. Quyền đó không cho phép xóa hoặc thay thế cấu trúc framework. Nếu phần mẫu không dùng cho game này, bỏ phần trình bày hoặc cấu hình tính năng ở title sau khi kiểm tra caller, giữ nền dịch vụ tái sử dụng.
- Nghiệm thu cả Edit Mode và Play Mode: hierarchy/prefab và binding còn chỉnh được, `UIController` đăng ký đúng page, popup đi qua Show/Hide/Close và callback hiện hữu, input/pause trả lại đúng, không có manager trùng và observer không đăng ký lặp sau mở lại. Không đánh dấu hoàn tất bằng ảnh runtime khi scene ngoài Play vẫn chỉ là khung rỗng.

Thứ tự scene trong danh sách project là `Init.unity` → `Menu.unity` → `Game.unity`. Dùng điểm vào `Init` cho lượt chơi thông thường.

### Dùng lại controller có sẵn

- **Không tự viết controller mới.** Đọc controller trong phiên bản framework của dự án và ánh xạ từng trách nhiệm vào class, instance, API và callback đang có: bootstrap/loading, scene, menu, gameplay, UI/popup, input, save, audio, tween và observer/event bus. Dùng tên và API thực tế của repository, không giả định mọi phiên bản có cùng class.
- Sửa hoặc mở rộng trực tiếp controller tương ứng và wiring của prefab/scene; giữ instance sở hữu, registry, serialized references, vòng đời Init/Show/Hide/Close, event và các caller. Không giữ controller cũ làm vỏ rỗng chỉ forward mọi việc sang hệ mới.
- Không lách quy định bằng tên `GameManager`, `UIManager`, coordinator, router, presenter, scene-flow override hay một singleton tổng mới có cùng quyền điều phối. Nếu framework đã có `MenuController`, `GameController`, `UIController` hoặc service tương ứng thì dùng lại chúng. Không tạo controller thứ hai hoặc lớp kế thừa thay controller chỉ để tránh sửa nền có sẵn.
- Phân biệt phần bổ sung của title với controller: có thể thêm dữ liệu, cấu hình, mechanics thuần, renderer/Graphic, item view và prefab nội dung cần để tái dựng game. Những phần này chỉ thực hiện trách nhiệm cục bộ; không sở hữu chuyển scene, registry popup, toàn bộ vòng đời game hay một event bus thay thế. Component renderer icon không trở thành controller navigation.
- Nếu controller đang thiếu chức năng, tìm hook/extension và bổ sung tối thiểu tại controller hiện hữu. Thiếu một hàm không phải lý do tự viết bộ điều khiển mới. Chỉ đổi kiến trúc này khi người dùng yêu cầu rõ; không tự suy quyền từ mục tiêu dựng giống game gốc.
- Với dự án đang có lớp điều phối tự viết từ lượt trước, kiểm kê caller, state, subscription và serialized references; chuyển từng trách nhiệm về controller framework rồi xác minh trước khi gỡ lớp dư. Giữ GUID, dữ liệu và thay đổi người dùng; không xóa hàng loạt để che vấn đề kiến trúc.
- Nghiệm thu bằng đường gọi và hierarchy thực: thao tác người chơi → controller framework → module/service/model → cập nhật UI qua `UIController` và observer/event hiện hữu. Kiểm tra không có chủ sở hữu điều phối song song hoặc controller mẫu bị vô hiệu hóa/bỏ qua, cùng ca mở lại/chuyển scene để phát hiện listener và instance trùng.

### Một UIController xuyên suốt các scene

- Với cấu hình người dùng yêu cầu, **root prefab UI chứa `UIController` và các page/popup nằm trong scene Menu; không chuyển nó vào Boot/Init**. Boot/Init giữ `GameLoading`, `Initializer` và UI loading riêng theo repository framework đã cung cấp. UI loading không cần UIController hay registry page của Menu để chạy. Chuyển và hợp nhất cấu trúc, prefab và binding hiện có, không dựng lại scene trắng hoặc thay hệ UI.
- Khi Menu được nạp lần đầu, UIController hiện hữu khởi tạo và giữ root bằng `DontDestroyOnLoad`. Game dùng lại instance này, không đặt bản riêng trong Game. Khi quay về Menu, prefab trong scene có thể được nạp lại: giữ instance persistent, vô hiệu hóa và hủy bản trùng trước khi nó hiển thị, đăng ký page hay nhận input; không khởi tạo thêm registry/listener.
- Khởi tạo registry và page một lần sau khi core/save sẵn sàng. Controller scene mượn UI persistent để Show/Hide page phù hợp. Tách khởi tạo/bind UI khỏi bắt đầu session: đăng ký HUD không được tạo board khi vẫn ở Menu; vào Game tạo session mới, rời Game hủy session và phần tử động, giữ UI đã author.
- Khi đổi scene, đóng popup qua callback hiện hữu, nhả input/pause, hủy animation và subscription gắn với session cũ, cập nhật camera/world projection và Safe Area. Tránh listener hoặc timer bị nhân đôi khi vào lại một page. Không giữ reference camera, board hay actor của scene đã unload trong UI persistent.
- Với registry dùng type làm key, chỉ đăng ký một page cho mỗi type. Nếu Settings có giao diện Menu và Game, giữ hai content context trong cùng page hoặc dùng hai type page rõ ràng; không đăng ký trùng type hay thêm một UIController để né xung đột.
- Kiểm tra Init → Menu → Game → Menu → Game, reload/retry/next và popup sau mỗi lần chuyển. Trong scene asset: Boot/Init có **0**, Menu có **1**, Game có **0** UIController. Trong runtime: Boot chạy loading khi UIController chưa tồn tại; sau lần vào Menu đầu, giữ đúng một instance persistent cùng ID, kể cả sau khi trở lại Menu và sau khi bản trùng đã được loại bỏ. Kiểm tra cả object inactive, listener/popup registry, Time.timeScale và references sau unload. Công cụ setup chạy lại không được đưa UIController về Boot hoặc nhân đôi nó.

| Scene | Trách nhiệm | Khi nào sẵn sàng |
|---|---|---|
| `Init.unity` | `GameLoading` và `Initializer` khởi tạo core, khôi phục save, hiển thị **UI loading riêng theo framework**; không chứa UIController của Menu. | Core và save sẵn sàng, scene đích báo trạng thái hiển thị. Loading, progress, thời gian tối thiểu và fade lấy từ bằng chứng. |
| `Menu.unity` | Chứa prefab UIController và các page/popup. MenuController khởi tạo UI ở lần vào đầu, giữ root persistent và dùng nó để mở menu/popup; gửi yêu cầu Play/chọn level qua controller framework hiện hữu. | UI bind xong, trạng thái tiến trình hiển thị đúng, hoặc controller hiện hữu đã chuyển tiếp dưới overlay nếu bản gốc vào thẳng gameplay. |
| `Game.unity` | Session sở hữu level, input, board, rules, mô phỏng, obstacle và booster. HUD/popup thuộc UI persistent. | Catalog/board và UI đã bind, animation vào màn đạt đúng mốc mở input. |

- Dùng controller gameplay/scene có sẵn để điều phối chọn level, bắt đầu, replay, revive, next, về Menu, lưu và áp dụng kết quả. Mở rộng điểm xử lý tương ứng ngay trên nền framework; không chuyển quyền này sang `GameManager` mới hoặc biến `GameController` thành adapter rỗng. UI gửi intent qua controller/observer hiện hữu và hiển thị state; module/session của title cung cấp kết quả và luật.
- Mỗi lúc chỉ có một chủ sở hữu việc chuyển scene và một instance `UIController` persistent. Chuyển scene Single cho nội dung Menu/Game, giữ root UI và overlay. Chờ scene báo sẵn sàng rồi reveal. Với startup trực tiếp vào Game, vào Menu dưới overlay và chuyển tiếp trước khi Menu hiện ra. Hoàn tất hoặc phục hồi input/overlay khi chuyển scene thất bại. Dựng phần nhìn và các mốc của title theo [ca Init và chuyển cảnh](ui-reconstruction.md#init-và-chuyển-cảnh).
## Bố trí Safe Area

Với từng màn hình hoặc prefab UI trong phạm vi, phân loại các thành phần theo việc người chơi cần đọc, chạm hay chỉ cần thấy lớp hình phủ tới mép. Ghi nhóm và lý do trong hồ sơ UI hoặc ca nghiệm thu trước khi chọn parent và anchor.

| Vùng bố trí | Thành phần điển hình | Cách đặt |
|---|---|---|
| Trong Safe Area | Label hiển thị số coin, icon coin đi kèm, điểm, mục tiêu, tiến trình, nút Back, booster, tab, chữ và nút trong popup. | Đặt nội dung và toàn bộ vùng chạm bên trong container Safe Area hiện có của framework. |
| Ngoài container Safe Area | Nền màn hình, nền thanh cần tràn mép, lớp làm tối sau popup, lớp fade chuyển cảnh. | Đặt dưới Canvas hoặc parent có kích thước bằng toàn bộ viewport của game. Lớp cần phủ toàn màn hình dùng anchor stretch bốn cạnh và offset bằng 0. |

Tách prefab khi một cụm có cả hai loại. Ví dụ, nền thanh HUD có thể kéo tới mép trên, còn icon và label số coin nằm trong Safe Area. Với popup, lớp mờ phủ hết viewport, còn nội dung và các nút nằm trong Safe Area. Xác định riêng thứ tự vẽ và raycast cho từng lớp. Lớp trang trí để input đi qua. Lớp chắn chạm của modal hoặc chuyển cảnh chỉ chặn trong thời gian cần thiết và phải nhả input khi kết thúc.

Khi kiểm tra trên màn hình chuẩn và cấu hình có notch hoặc vùng cử chỉ, xác nhận chữ đọc được, nút chạm được ở toàn bộ vùng bấm và lớp mờ/fade phủ hết bốn cạnh viewport. Kiểm tra trong lúc popup mở hoặc fade đang chạy. Ghi bằng chứng theo [mẫu nghiệm thu](evidence-and-parity.md).

## Tab navigation trong UI game

Khi game gốc có thanh tab, lập sơ đồ tab theo từng màn hình. Ghi vị trí trên/dưới, thứ tự và đích của tab, tab mặc định, tab được chọn, tab khóa và điều kiện mở, badge, cùng animation và âm thanh khi chuyển nếu có.

### Chi tiết hình và thứ tự lớp của thanh tab

1. **Quét từng lớp từ nguồn.** Lần hierarchy, prefab, sprite/atlas, material và animation đến từng lớp đang tạo nên thanh tab. Với các lớp có trong game gốc, ghi nền toàn thanh, mép trên/dưới, viền ngoài/trong, góc bo, bóng, highlight, vạch chia, khung tab thường, khung tab chọn, phần nhô sau icon, icon, label và badge. Xác định viền nằm trong sprite nào, được tạo bằng shader hay là đối tượng riêng. Rà cả child inactive, override và phần sinh hoặc đổi thứ tự khi chọn tab.
2. **Ghi thứ tự vẽ thực tế.** Với mỗi lớp, lưu ID nguồn, asset/mode render, parent, sibling index, Canvas và `overrideSorting/sortingOrder`, mask/clipping, alpha và trạng thái bật. Nếu nguồn dùng Spine, ghi skin, attachment, slot và draw order ở pose/trạng thái tương ứng. Ghi quan hệ che khuất tại chỗ giao nhau, chẳng hạn mép thanh chạy phía sau khung tab chọn, icon đè lên phần nhô và vạch chia nằm dưới khung. Truy animation hoặc code thay đổi hierarchy/sorting khi trạng thái đổi.
3. **Ánh xạ sang Unity và đọc lại instance.** Gắn mỗi lớp nguồn với GameObject/component, sprite, material và thứ tự vẽ ở bản dựng. Dùng đúng `Image.type`, border/PPU hoặc cách dựng mesh theo [9-slice](ui-reconstruction.md#9-slice-và-import-sprite). Kiểm tra alpha, trim/padding, kích thước góc và độ dày viền sau scale. Khi chuyển lớp Spine sang component Unity, giữ quan hệ chồng lớp và toàn bộ chi tiết nhìn thấy. Kiểm tra trường hợp viền đã có asset nhưng bị lớp nền, mask, canvas khác hoặc sibling che mất.
4. **Phát lại trạng thái từng tab.** Chọn lần lượt mọi tab và các trạng thái có thật như thường, nhấn, đang chọn, khóa, disabled và có badge. So vị trí, kích thước, scale, màu và thứ tự lớp ở tab vừa bỏ chọn và tab vừa được chọn. Với chuyển động, lấy frame trước thao tác, giữa animation và sau khi dừng. So riêng nhịp khung, viền, icon, label, badge và thanh nền. Dùng ca chuyển giữa các tab liền kề và các tab xa nhau khi hành vi khác nhau.
5. **Nghiệm thu vùng thanh tab.** Lưu ảnh toàn màn và crop nguyên thanh cùng crop góc/viền/vạch chia tại cùng viewport, Safe Area, trạng thái và mốc animation trên hai bản. So lớp viền mảnh ở độ phân giải gốc, phần nhô phía trên, đường nối tại tab chọn, góc hai đầu và phần sát mép màn. Ghi độ lệch vị trí, độ dày và vùng thiếu hoặc bị che. Thử cấu hình notch và kích thước thứ hai khi thanh co giãn. Chỉ đóng mục hình ảnh của thanh tab khi các lớp con đã được đối chiếu. Ca điều hướng chạy đúng chỉ đóng mục hành vi đã thử.

Ghi bảng ánh xạ trong hồ sơ UI của dự án, với các cột **ID chi tiết, tab/trạng thái, đường dẫn và asset nguồn, lớp trước/sau hoặc draw order, đối tượng/mode render đích, crop gốc, crop Unity và kết quả**. Nếu còn thiếu viền hay lớp chưa xác định, giữ ID đó ở trạng thái sai lệch hoặc chưa xác minh và tiếp tục xử lý trước khi chốt UI.

Dùng `UIController` và controller menu có sẵn để quản lý trang và trạng thái tab; không viết controller navigation thay thế. Xác minh hành vi chọn lại tab đang mở, nút Back, popup phủ tab, chạm nhanh nhiều tab và quay về từ gameplay. Theo bản gốc khi giữ hoặc đặt lại trang con, vị trí cuộn và tab được chọn. Khi một tab gửi yêu cầu bắt đầu hoặc đổi lượt chơi, chuyển yêu cầu qua controller gameplay/scene hiện hữu. Ghi ca và bằng chứng theo [mẫu nghiệm thu](evidence-and-parity.md).

Nội dung của tab có thể là một hoặc nhiều vùng cuộn và popup có cuộn. Đọc [quét scroll và dữ liệu runtime](scroll-and-runtime-ui.md) để đi hết nội dung có thể truy cập, lần model/binding và tái dựng chức năng. Với Leaderboard, làm cả bộ ca tab con, hàng thường/top/hàng của mình, cuộn/ghim/jump, tải/cập nhật và popup liên quan theo bằng chứng gốc; không coi placeholder offline là đã dựng xong.

## Kết quả và preview

- Cùng một lượt hoàn tất chỉ được áp dụng thưởng và ghi tiến trình một lần. Preview phục vụ đối chiếu dùng session riêng và tránh ghi đè tiến trình thật. Chỉ bật các module ngoài phạm vi mặc định khi người dùng đưa chúng vào yêu cầu. Với pause, Back, xuống nền, replay hoặc vào lại level, kiểm tra khôi phục state và tiến trình theo [ca gián đoạn và quay lại](evidence-and-parity.md#gián-đoạn-và-quay-lại).
