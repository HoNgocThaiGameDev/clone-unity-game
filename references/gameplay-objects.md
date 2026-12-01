# Quét và tái dựng GameObject gameplay

Đọc khi dựng gameplay từ game gốc hoặc sửa sai lệch liên quan prefab, layout, physics hoặc vòng đời đối tượng. Chốt phạm vi theo scene, level, cơ chế và biến thể. Với bản dựng full, quét toàn bộ cấu trúc gameplay có thể phục hồi trong phạm vi. Chọn ca đại diện cho thao tác runtime sau khi đã đối chiếu dữ liệu của từng level.

## Quét hierarchy và tham chiếu

1. Xác định scene chơi và đường nạp level. Bắt đầu từ game session, controller, catalog và cấu hình board. Lần tới scene roots, prefab level, nested prefab/variant, object pool, factory và asset phụ thuộc qua bundle, Addressables hoặc `Resources` khi game có dùng. Dùng [quy trình trích xuất](tools.md) (mục "Trích xuất từ bản gốc") cho toàn bộ artifact liên quan cùng phiên bản. Với asset chưa có hoặc parser hụt, ghi rõ file và nhánh bị thiếu.
2. Duyệt từ root xuống **từng GameObject**, kể cả node inactive, child trang trí, anchor, điểm spawn, collider, trigger và node vô hình. Ghi parent, thứ tự sibling, local position/rotation/scale và trạng thái active. Lưu ID của GameObject, Transform và từng component. Khi quét Unity serialized, định danh bằng file/bundle nguồn và path ID sau khi resolve `PPtr` theo file chứa tham chiếu và bảng external. Dùng đường dẫn hierarchy để tra cứu. Tên node có thể trùng. Giữ từng instance và override ngay cả khi chúng dùng chung một prefab.
3. Đọc từng component và thứ tự của chúng. Ghi trường có ảnh hưởng cùng asset hoặc node đích. Với Unity, phân biệt GameObject inactive và component disabled. Nếu bản build đã flatten hoặc strip quan hệ prefab, giữ hierarchy và giá trị instance đã đọc, ghi nguồn gốc prefab hoặc chuỗi override là chưa xác minh. Lần thêm tuyến nạp runtime để tìm node sinh động, thay asset sau khi bind và default ghi đè lúc khởi tạo.

| Nhóm | Giá trị cần đọc khi có |
|---|---|
| Render và presentation | Mesh/submesh, sprite, UV, material slot, shader/property, layer/sorting, shadow, particle/trail, animator, clip, camera và anchor của effect. |
| Physics | 2D/3D, collider shape/mesh, center, size, trigger, material ma sát/nảy, Rigidbody, mass, damping, gravity, kinematic, constraints, collision detection, joint, layer mask và collision matrix. |
| Script và liên kết | Assembly/namespace/class, field kiểu dữ liệu hoặc reference, thứ tự danh sách, UnityEvent nếu có, điều kiện tạo/hủy, dependency và đường gọi thay đổi state. |
| Dữ liệu instance | Giá trị prefab mặc định, override scene/level, dữ liệu catalog, giá trị sau bind, điều kiện spawn hoặc tái sử dụng. |

Lưu danh mục đủ để diff bằng công cụ cho nhiều level. Ghi một hàng cho mỗi node và giữ danh sách component/reference con, hoặc dùng bảng tương đương. Mỗi hàng có nguồn, level/instance, parent và thứ tự, transform, active, component + trạng thái, reference, đối tượng Unity đích và kết quả đối chiếu. Giữ type tree chưa đọc được, liên kết chưa resolve và node chỉ thấy lúc chạy trong danh mục để truy lại.

## Tái dựng bằng Unity

1. Tạo hierarchy, anchor và prefab tái sử dụng từ các root đã xác minh. Với node sinh từ dữ liệu, dùng schema catalog để tạo cùng cấu trúc qua loader thật của `Game.unity`. Ưu tiên component Unity tương ứng cho phần nhìn, physics và animation. Dùng lớp gameplay riêng của title cho luật, callback, pool, trạng thái và liên kết với framework. Ánh xạ từng component nguồn vào component Unity hoặc hành vi tương đương có thể kiểm tra.
2. Tạo node và component trước, gắn reference và áp override sau khi có đủ đích. Giữ local transform, sibling order và ngữ nghĩa active/enabled. Khi thứ tự init, bind, kích hoạt hoặc `OnEnable` ảnh hưởng hành vi, dựng và kiểm tra theo trình tự đó. Bảo toàn layer/collision mask hiệu dụng ở project đích kể cả khi index layer khác nguồn. Dùng [catalog chung của Level Editor](level-data-and-editor.md) (mục "Tích hợp công cụ") cho các instance được nạp từ level.
3. Với script gốc, dùng field, call path và runtime để tái lập luật và vòng đời. Kiểm tra lúc spawn, enable/disable, tạo mảnh, ghi state, despawn hoặc reset từ pool nếu cơ chế có các pha đó. Khi phải đổi cách dựng, như dùng collider đơn giản hóa để Unity cook được hoặc thay shader bằng shader tương đương, ghi nguồn, phần đã đổi và hành vi/hình cần đo lại trên level thật.

## Nghiệm thu GameObject và hành vi

- So danh mục nguồn với prefab/scene Unity và dump instance sau khi nạp level qua luồng chuẩn. Kiểm tra từng node, parent/sibling, transform, active/enabled, component, giá trị hiệu dụng và reference. Ghi ID cho node hoặc component thiếu/thừa, sai override, missing script hoặc reference unresolved. Đối chiếu tiếp tại mốc spawn và sau reset cho node sinh động có trong ca.
- Phát lại input trên level thật để kích hoạt từng nhánh đã lập danh mục. Ví dụ một mảnh trái cây sinh sau khi cắt cần kiểm mesh/material, collider, velocity, layer, luật đếm lượt và thời điểm hủy. Cùng một kiểm kê prefab chưa chứng minh các nhánh runtime đã khớp. Dùng [mốc đối chiếu mechanics](evidence-and-parity.md) (mục "Theo dõi từng lần cơ chế kích hoạt") và ghi riêng khác biệt cấu trúc, cấu hình và hành vi.
- Chốt độ bao phủ theo số prefab/instance, node và component đã quét hoặc chưa đọc được. Báo phần dựng và phần runtime đã xác minh theo [trạng thái nghiệm thu](evidence-and-parity.md) (mục "Độ bao phủ và báo cáo"). Một level nạp được chỉ xác nhận đường nạp của ca đó.
