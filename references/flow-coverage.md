# Quét toàn luồng từ mở app đến kết quả và chơi tiếp

Dùng khi người dùng yêu cầu dựng full hoặc audit độ bao phủ. Mỗi mục trong danh mục là một trạng thái, nhánh chuyển hoặc cơ chế có thể tái hiện. Dùng chung ID với [hồ sơ nghiệm thu](evidence-and-parity.md) (mục "Mẫu hồ sơ và manifest"). Với đợt sửa hẹp, áp dụng cho luồng bị ảnh hưởng và các ca dùng chung component.

## Hai lượt quét bổ sung nhau

1. **Quan sát runtime.** Bắt video từ trước khi mở app để thu pha ngắn và popup bật tự động. Đi từ loading qua màn đích, từng tab/page, Play, HUD, kết quả, next/retry và quay lại. Trong mỗi màn, ghi từng nút hoặc tương tác có tác dụng và trạng thái đi tới. Quan sát UI xuất hiện không do bấm như onboarding, hint, toast, reward, countdown và popup tự mở. Ghi bước mở lại, hủy, Back, tương tác lớp chồng và trạng thái mà người chơi được đưa về. Gắn ảnh/video, thao tác, timecode và trạng thái ban đầu.
2. **Đọc asset, cấu hình và đường gọi.** Lần từ bootstrap, registry/route của page và popup, serialized event, binding và callback đến prefab, child inactive, animator và asset. Đọc các đường mở qua điều kiện level, tiến trình, bộ đếm, lỗi tải hoặc sự kiện hệ thống khi có. Kiểm tra màn và popup được tạo bằng code, nạp từ bundle hoặc được kích hoạt sau khi bind. Dùng [quét hierarchy gameplay](gameplay-objects.md) (mục "Quét hierarchy và tham chiếu") để nối đối tượng và cơ chế với level, và [danh mục UI](ui-reconstruction.md) (mục "Danh mục từ bản gốc") để tách các chi tiết trong từng trạng thái.
3. **Gộp hai kết quả.** Một mục chỉ thấy trong asset hoặc code cần lần điều kiện để thử. Mục chỉ thấy runtime cần tìm nguồn hoặc ghi cách đo khi dữ liệu gốc chưa đọc được. Ghi liên kết chưa resolve, gói nội dung chưa có hoặc trigger chưa tái hiện. Một lượt chơi và cây view Android bình thường chỉ cho thấy những gì đã quan sát được, nên đối chiếu thêm ảnh/video và dữ liệu Unity khi có.

## Ma trận trạng thái và nhánh

Chọn các dòng có thật từ hai lượt quét. Một bối cảnh mới cần ca riêng khi nó đổi giao diện, điều kiện, hành vi, kết quả lưu hoặc đích điều hướng. Ưu tiên trạng thái ngay trước, tại và ngay sau mốc mở khóa hoặc đổi nhánh đã xác định. Gộp trạng thái tương đương và ghi tiêu chí gộp.

| Giai đoạn | Các trạng thái và nhánh cần tìm |
|---|---|
| Mở app và loading | Lần đầu, có save, resume, onboarding, chờ download hoặc lỗi/retry nếu xuất hiện. Ghi mốc sẵn sàng của save, catalog, màn đích và input. |
| Menu và meta | Mỗi tab, trang con, cuộn hoặc dữ liệu rỗng có thật, khóa/mở khóa, sự kiện hoặc biến thể phụ thuộc tiến trình, ngôn ngữ hoặc kết nối khi làm đổi nội dung. |
| Popup và lớp phủ | Tất cả nguồn mở đã phát hiện, gồm nút, tự kích hoạt, hết giờ, thiếu tài nguyên, kết quả, lỗi và thông báo. Ghi popup chồng, lần đầu/lần sau, ưu tiên hoặc hàng đợi nếu có, thao tác xác nhận, đóng/hủy/Back và màn đích. |
| Gameplay | Từng level và biến thể dữ liệu. Gắn mỗi mechanic, obstacle, booster, tutorial hoặc đối tượng sinh động với level có thể kích hoạt. Thử input hợp lệ, bị từ chối, ngưỡng, nhiều sự kiện cùng lúc và các trạng thái HUD sau xử lý. |
| Kết quả và quay lại | Thắng, thua theo từng nguyên nhân, hết lượt, thưởng, retry, next, thoát, mất tập trung và vào lại. Rà thao tác lưu và tiêu/thưởng một lần theo hành vi gốc. |

Mỗi hàng trong danh mục ghi **ID, trạng thái trước, thao tác hoặc trigger tự động, điều kiện mở, kết quả/màn đích, ID prefab hoặc cơ chế, bằng chứng gốc, bằng chứng Unity và trạng thái nghiệm thu**. Ví dụ tách `GAME-SETTINGS-RESUME` và `GAME-SETTINGS-EXIT-QUIT` nếu một nút quay lại lượt đang chơi và nút kia dẫn đến xác nhận mất tài nguyên. Liên kết từng popup với các thành phần [9-slice, layout và trạng thái nút](ui-reconstruction.md) tương ứng.

Khi kiểm kê mọi màn hình và thành phần UI, ghi [trigger, dữ liệu runtime, binding và kết quả hành vi](scroll-and-runtime-ui.md) (mục "Áp dụng cho mọi thành phần UI"), kể cả phần không cuộn. Với vùng cuộn, ghi thêm phần ngoài viewport ban đầu, đầu/giữa/cuối và các trang tải thêm có thể truy cập; với Leaderboard, ghi các tab con và popup từ từng kiểu item. Thiếu bằng chứng của phần nhìn, dữ liệu/trạng thái hoặc kết quả thao tác thì giữ mục tương ứng chưa hoàn tất.

## UI cần mở khóa

Ưu tiên [track runtime và kích hoạt event có mục tiêu](runtime-event-storage.md) bằng REA/Ghidra cùng debugger/instrumentation phù hợp. Thu state và bằng chứng vào storage để dựng; không mặc định chơi lần lượt đến mốc khóa khi đã lần được điều kiện và có môi trường thử.

1. **Lần route trong APK gốc.** Ghi màn khóa và điểm vào thật. Đi từ nút hoặc trigger qua controller, điều kiện, dữ liệu tiến trình, lịch hoặc cấu hình sự kiện, sang page, popup, prefab và các callback được kích hoạt sau khi mở. Gắn ID riêng cho trước mốc, đúng mốc, lần đầu mở và mở lại. Ghi nguồn đọc của từng điều kiện.
2. **Tái lập điều kiện tại chỗ trong bản gốc.** Dùng thiết bị đúng phiên bản và hồ sơ thử cô lập. Ưu tiên debug menu, save thử hoặc import trạng thái do dự án cung cấp. Đặt đầu vào cần thiết, chẳng hạn level thử, rồi đi vào từ tab hoặc trigger gốc để prefab và luồng gốc chạy. Nếu dùng fixture thay cho tiến trình tự nhiên, ghi rõ nguồn trạng thái. Ghi package, version/hash, môi trường, trạng thái trước/sau và ảnh/video.
3. **Quét phần vừa mở rồi dựng lại.** Đi hết các nút, trang con, popup tự xuất hiện, popup mở bằng nút, điều hướng Back, dữ liệu rỗng/có nội dung và animation theo phạm vi. Dựng lại trên Unity qua entry point tương ứng và kiểm tra mốc khóa cùng các nhánh con. Dùng preview Unity để cấp dữ liệu thử. Giữ dữ liệu thử và instrumentation ngoài bản phát hành.
4. **Giữ các nhánh chưa mở trong danh mục.** Nếu chưa có trạng thái thử hoặc dữ liệu dịch vụ hợp lệ, dùng bằng chứng tĩnh được phép để dựng phần có nguồn và ghi phần runtime chưa xác minh. Ca chạy từ fixture xác nhận trạng thái đã quan sát. Dùng tiến trình thực trong môi trường thử để xác nhận luật mở khóa và lưu.

## Đối soát trước bàn giao

- Kiểm kê riêng phạm vi đã quét và phạm vi đã tái hiện. Rà danh mục điều hướng và sự kiện để xác nhận mỗi mục từ runtime, registry, prefab hoặc cấu hình đều có hàng tương ứng. Ghi nguồn đã kiểm, nhánh nào đã dựng, đã thử hoặc chưa mở được. Nếu một prefab có dấu vết trong bản build nhưng chưa xác định có được mở hay không, giữ ID và ghi điều kiện còn thiếu. Mục ngoài phạm vi cần có lý do cụ thể.
- Với nhánh phụ thuộc tài khoản, tiến trình cao, gói nội dung, locale, flags hoặc thời điểm sự kiện, dùng môi trường thử sẵn có trong phạm vi. Nếu điều kiện chưa tái lập được, giữ mục **chưa xác minh**, ghi điều kiện và phần bằng chứng đã có. Phân biệt UI và nhánh cục bộ với dịch vụ ngoài phạm vi, như UI sau reward với SDK quảng cáo. Giữ tiến trình người dùng theo [quy tắc preview và lưu](evidence-and-parity.md) (mục "Thu runtime và so sánh").
- Chốt số nhánh phát hiện, số đã dựng, số đạt, sai lệch, chưa xác minh và ngoài phạm vi. Đính kèm các ID còn thiếu cùng lý do, ví dụ thiếu capture từ lúc mở app, chưa có save thử ở mốc mở khóa, hoặc chưa mở đúng popup theo trigger. Khi nguồn chưa quan sát đủ để biết tổng số nhánh, ghi rõ giới hạn danh mục. Một ảnh chuyển cảnh, một lần mở Settings hay một lượt nạp toàn bộ catalog level chỉ đóng các mục mà ca đó đã xác nhận.
