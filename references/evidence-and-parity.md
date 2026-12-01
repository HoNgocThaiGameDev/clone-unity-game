# Hồ sơ đối chiếu và nghiệm thu

Đọc phần này khi lập hồ sơ một game hoặc khi xác minh một sai lệch. Một hàng đại diện cho một thành phần ở một trạng thái hoặc một cơ chế dưới một bộ điều kiện cụ thể.

## Hồ sơ gameplay

Lập hồ sơ từ tài liệu, dữ liệu và các lượt chơi đại diện của game đích. Với đợt sửa hẹp, cập nhật phần hồ sơ liên quan. Ghi nguồn và mức xác minh cho các trường ảnh hưởng đến luật hoặc cấu trúc level.

| Nhóm | Điều cần xác định |
|---|---|
| Vòng chơi và input | Tap, kéo, vuốt hoặc thao tác kết hợp. Input hợp lệ và bị từ chối. Thời điểm khóa hoặc nhận input mới. |
| Cấu trúc level | Lưới, vật chứa có thứ tự, làn, danh sách đối tượng, nhiều vùng hoặc cấu trúc khác trong dữ liệu. Xác định ID, tọa độ/thứ tự, lớp đối tượng và giá trị mặc định. |
| Luật và trình tự xử lý | Điều kiện cho phép một thao tác, thay đổi state, chuỗi xử lý tiếp theo, xử lý đồng thời, sinh ngẫu nhiên nếu có và thời điểm cập nhật HUD. |
| Mục tiêu và tiến trình | Mục tiêu, giới hạn lượt/thời gian nếu có, thắng, thua, replay, điều kiện mở khóa và tác động lên save. |
| Điều hướng UI | Khi có tab navigation, ghi tab mặc định, điều kiện mở, trang đích và trạng thái sau Back hoặc quay về từ gameplay. Lập ca cho từng hành vi khác nhau. |
| Thiết kế và nghiệm thu | Dùng các cấu trúc trên để chọn vùng chỉnh sửa, palette, sheet/cột Excel và ca kiểm thử. Gắn ID ca với luật, trạng thái hoặc biến thể level cần kiểm chứng. |

Chọn ca theo các nhánh thực sự có trong game. Với mỗi luật, tìm thao tác hợp lệ, thao tác bị chặn, điều kiện biên và tương tác với luật khác nếu có. Mỗi ca dùng cùng mẫu bên dưới, ghi trạng thái đầu, input, kết quả luật, hiệu ứng và bằng chứng. Có thể dùng các ví dụ sau để đối chiếu cách lập ca.

| Dòng puzzle | Dữ liệu và vùng chỉnh sửa có thể dùng | Ca đại diện để xác minh |
|---|---|---|
| Sort | Các vật chứa có sức chứa và danh sách phần tử theo thứ tự | Chuyển hợp lệ, đích đầy, loại phần tử bị chặn, hoàn thành một nhóm |
| Match | Lưới ô, tile, lớp cản và mục tiêu | Đổi chỗ hợp lệ hoặc bị từ chối, xóa nhóm, rơi/lấp ô, combo và cập nhật mục tiêu |
| Jam | Lưới hoặc làn với footprint, hướng và đường thoát | Lối thoát mở hoặc bị chặn, chạm biên, thay đổi trạng thái sau khi một vật rời sân |
| Block placement | Lưới đặt khối và danh sách hình khối | Vừa khít, đè ô hoặc vượt biên, xóa hàng/cột, hết vị trí hợp lệ |
| Merge | Lưới hoặc khay với loại, cấp và giới hạn ô | Ghép hợp lệ, cấp không khớp, chuỗi ghép hoặc khay đầy |

Dùng cấu trúc và hành vi đã xác minh để chọn trường và ca kiểm thử cho game hiện tại, kể cả game kết hợp nhiều cơ chế.

### Rà từng cơ chế và biến thể level

- Dùng [danh mục GameObject và prefab đã quét](gameplay-objects.md#quét-hierarchy-và-tham-chiếu) để tìm cơ chế theo component, cấu hình, lookup và nhánh được chọn lúc chạy. Gắn loại nguyên liệu, obstacle, booster, tutorial, biến thể kết quả hoặc state hiếm với level và input có thể kích hoạt. Đối chiếu các ứng viên chưa xuất hiện trong lượt chơi đầu với call path và dữ liệu. Chỉ gộp ca runtime khi dùng cùng nhánh, các tham số khác biệt không đổi hành vi đang nghiệm thu và lý do đại diện được ghi lại.
- Cho mỗi cơ chế, ghi chuỗi **input/collision → lọc → thay đổi đối tượng → thay đổi luật và tiến trình → HUD/popup/VFX → mở lại input hoặc kết thúc**. Tách các nhánh có khác biệt về thứ tự va chạm, collider, ngưỡng, giới hạn lượt, reward, biểu cảm, cut/mesh, animation, âm thanh hoặc rung. Với gameplay có vật lý, ghi bước mô phỏng khi đo được, thứ tự sự kiện quan trọng và tiêu chí kết thúc. Trường hợp seed hoặc vật lý thay đổi giữa lượt cần đo phạm vi hành vi quan sát được.
- Đối chiếu [HUD theo thời điểm](ui-reconstruction.md#bố-cục-text-và-trạng-thái-điều-khiển) của từng ca. Ví dụ một đường vuốt hụt giữ nguyên lượt và có thể vẫn vẽ trail, một lần cắt hợp lệ có thể đổi geometry trước khi trừ lượt, và lát chạm máy nghiền có thể đổi lượng nước và phát phản hồi sau đó. Ghi từng mốc kể cả khi state cuối nhìn giống nhau. Chọn các ví dụ thực sự có trong game đích.
- Với thắng, thua, hết lượt, retry, next và thoát, kiểm tra trigger, độ trễ, popup đúng biến thể, nút đúng đích, input sau khi chuyển, save và thưởng. Fixture dựng trong bộ nhớ, gọi method trực tiếp hoặc nạp 100 layout có ích để cô lập lỗi. Ghi chúng là ca kiểm nội bộ. Tái hiện thông qua input thật trên level có sẵn và so với gốc trước khi đánh dấu nhánh đó đạt parity.

## Tự phát hiện chi tiết cần đối chiếu

1. **Tự lập danh sách từ game tham chiếu.** Trong phạm vi đã chốt, quan sát các luồng chơi đại diện và ghi các màn hình, thành phần UI, trạng thái và sự kiện gameplay xuất hiện. Đối chiếu video với dữ liệu level, asset, cấu hình và đường gọi sẵn có để tìm điều kiện kích hoạt hoặc biến thể chưa xuất hiện trong lượt đầu. Dùng ảnh và mô tả của người dùng làm điểm bắt đầu cho ca đã báo.
2. **Tách mỗi phát hiện thành ca kiểm chứng.** Từ một thao tác hoặc sự kiện, lần theo chuỗi điều kiện → thay đổi trạng thái → phản hồi trên board, HUD và các lớp hiệu ứng → trạng thái cuối. Chọn các ca có khác biệt về dữ liệu level, input, trình tự sự kiện, trạng thái UI hoặc kích thước màn hình khi chúng làm đổi kết quả. Gắn ID và bằng chứng cho từng phát hiện, kể cả chi tiết thoáng qua hoặc chỉ xuất hiện trong một nhánh.
3. **Rà độ bao phủ trước khi bàn giao.** Đối chiếu danh sách phát hiện với các ca đã tái hiện trên bản gốc và bản Unity. Chủ động bổ sung ca khi quan sát hoặc đọc dữ liệu thấy một nhánh mới. Nếu còn mục thiếu bằng chứng, thử nguồn hoặc cách tái hiện phù hợp trong phạm vi rồi ghi rõ phần chưa xác minh và nguyên nhân.

## Mẫu hồ sơ

| ID | Thành phần và trạng thái | Dữ liệu đầu vào và cách tái hiện | Asset gốc → asset Unity | Bằng chứng gốc và giá trị mong đợi | Bằng chứng Unity và kết quả đo | Trạng thái |
|---|---|---|---|---|---|---|
| ID ca | Thành phần, nhánh hoặc trạng thái cần kiểm chứng | Level, trạng thái đầu, môi trường và thao tác | ID nguồn → ID hoặc GUID Unity nếu có | Nguồn, frame/timecode và kết quả mong đợi | Bằng chứng cùng điều kiện và kết quả thực tế | Chưa xác minh |

Đính kèm cho mỗi bộ hồ sơ một manifest phiên bản của bản gốc, bản Unity, cấu hình capture và phạm vi. Gắn từng ca với cấu hình thực tế, gồm trạng thái người chơi, level/biến thể, locale, viewport và FPS của game hoặc video khi liên quan. Ghi seed nếu xác định được. Chốt giá trị phải khớp như số lượt, mục tiêu hoặc thứ tự sự kiện. Với so hình và timing, ghi đơn vị, vùng đo, mốc sự kiện và ngưỡng sai số đã thống nhất trước khi đánh giá. Gắn nhãn nguồn theo loại **đọc trực tiếp** từ config/serialized data/disassembly, **đo runtime** từ ảnh/video hoặc **suy luận**. Lưu link hoặc đường dẫn đến ảnh, video, frame/timecode, hàm/địa chỉ Ghidra và artifact hash tương ứng.

Trạng thái mỗi hàng là **đạt**, **sai lệch**, **chưa xác minh** hoặc **ngoài phạm vi**. Một asset đã trích xuất hay một hàm đã decompile chỉ xác nhận nguồn dữ liệu tương ứng. Hàng nghiệm thu vẫn cần bằng chứng Unity. Với [giai đoạn dựng UI trước gameplay](ui-reconstruction.md#dựng-ui-trước-gameplay), ghi nguồn trạng thái là preview hay session thật. Khi một ID cần cả hai, dùng bằng chứng preview cho phần UI đã thử và bằng chứng qua session để đóng ca tích hợp.

## Thu runtime và so sánh

- Dùng đúng serial và package ở mỗi lệnh ADB. Ghi chuỗi thao tác và timestamp hoặc mốc sự kiện, cùng điều kiện trước khi bắt đầu. Dùng `adb -s <serial> exec-out screencap -p` qua phương thức lưu stdout dạng bytes cho ảnh. Dùng `screenrecord` và log có giới hạn cho luồng động khi cần. Chọn cùng độ phân giải, viewport và trạng thái cho lượt Unity đối chiếu.
- Khi cần giữ tiến trình người chơi trên bản gốc và bản dựng, dùng save thử được hỗ trợ hoặc preview cô lập cho thao tác có thể tự lưu, kể cả Play, Next và Replay. Nếu chưa có môi trường cô lập, quan sát trạng thái hiện tại và ghi ca phụ thuộc ghi save là chưa xác minh. Khi ca đã được phép thay đổi save hay cấu hình emulator, sao lưu trước, phục hồi cả khi thao tác lỗi, rồi kiểm tra lại trạng thái. Nhảy đến level chỉ xác nhận ảnh và luật của level đó. Dùng lượt Play, Next, Replay hoặc mở khóa thực tế để xác nhận tiến trình.
- Căn theo cùng sự kiện và cùng thời điểm trong animation. So anchor, pivot, kích thước, tọa độ, Safe Area, collider/hitbox, sprite trim, thứ tự vẽ, vật liệu, alpha và khả năng nhận chạm. Ghi riêng trigger, keyframe, easing, duration, stagger, loop, hiệu ứng, audio/haptic và hành vi khi pause/hủy. Với mechanics, kiểm tra va chạm, ưu tiên xử lý input, điều kiện thắng/thua, vật cản theo thời gian và số lượng tài nguyên trước/sau thao tác.
- So hình tại cùng kích thước và vùng nội dung. Ghi phần crop loại bỏ khung trình giả lập hoặc UI hệ thống. Khi hai bản không thể tái lập cùng trạng thái ngẫu nhiên hay cùng môi trường render, ghi rõ phần chưa xác minh. Dùng ngưỡng sai số của dự án nếu có. Khi chưa có ngưỡng, ghi giá trị đo được và sai lệch quan sát được để người dùng quyết định.
- Chạy EditMode cho dữ liệu, collider, mechanics và save khi có bộ kiểm tra. Chạy PlayMode từ `Init` cho loading, Menu, gameplay, input, popup, thắng/thua, replay và next theo phạm vi. Khi HUD/layout phụ thuộc viewport hoặc Safe Area, kiểm tra ít nhất một tỷ lệ dọc chuẩn và một cấu hình có notch. Ưu tiên ảnh Game View hoặc màn hình Android ổn định, ghi thay đổi capture có thể làm khác scale/sorting. Phân biệt PlayMode, so ảnh giữa Android gốc và Editor, và đối chiếu hai APK trên Android. Dùng thiết bị thật hoặc giả lập phù hợp với từng ca, cùng điều kiện quan sát và quyền cài đặt khi cần.

## Ca chơi có thể chạy lại

1. **Lưu trạng thái đầu và input.** Ghi ID ca, ID level và biến thể, trạng thái board, tiến trình người chơi và chuỗi thao tác. Với mỗi thao tác, lưu đích hoặc tọa độ, thời điểm tương đối hoặc điều kiện bắt đầu. Ghi seed gốc khi có thể xác định. Nếu chưa xác định được seed, lặp lại ca trên bản gốc để ghi hành vi ổn định và phần thay đổi theo lượt. Chỉ đánh dấu đạt các thuộc tính có đủ bằng chứng.
2. **Ghi kết quả theo từng mốc xử lý.** Chọn các mốc có thật trong game, như input được nhận hoặc bị từ chối, board đổi, mỗi bước xử lý dây chuyền, mục tiêu/HUD cập nhật và input mở lại. Ở mỗi mốc, ghi thứ tự sự kiện, trạng thái quan sát được và frame hoặc timecode tham chiếu. Ghi rõ nguồn nếu một giá trị lấy từ dữ liệu hay đường gọi thay vì nhìn thấy trong lúc chơi.
3. **Chạy lại qua luồng gameplay trong PlayMode.** Tái lập trạng thái đầu, phát lại chuỗi input bằng bộ kiểm thử hiện có hoặc các bước thao tác đã ghi, rồi so trạng thái theo thứ tự mốc. So hình ảnh và hiệu ứng theo cùng sự kiện. Ghi mốc lệch đầu tiên, giá trị gốc, giá trị Unity và bằng chứng. Sau khi sửa, chạy lại toàn bộ ca cùng các ca hồi quy chịu ảnh hưởng.

## Gián đoạn và quay lại

Khi có hành vi tương ứng trong bản gốc, đặt ca ở các mốc có thể đổi kết quả, như lúc input đang khóa, animation đang chạy hoặc chuỗi xử lý chưa kết thúc. Thử Back, pause, đưa ứng dụng xuống nền rồi quay lại, replay hoặc thoát và vào lại level theo các nhánh có thật. Ghi board, input, HUD/popup, animation và tiến trình trước khi gián đoạn, lúc quay lại và sau khi lượt chơi ổn định. Xác nhận trạng thái được tiếp tục, khởi tạo lại hoặc lưu đúng như bản gốc, kể cả thưởng và ghi tiến trình nếu liên quan. Dùng hồ sơ thử cô lập. Ghi rõ ca nào đã chạy trong PlayMode và ca vòng đời Android nào còn cần đối chiếu trên Android.

## Theo dõi từng lần cơ chế kích hoạt

- **Lập ca theo nhánh thực thi.** Với từng cơ chế trong phạm vi, lần từ input, va chạm, timer hoặc điều kiện level đến thay đổi state và các phản hồi được gọi. Dùng cấu hình, [mã giả và đường gọi](framework-and-tools.md#dịch-ngược-logic-native) khi có APK, cùng lượt chơi quan sát qua ADB để tìm nhánh cần tái hiện. Xét lần đầu và lặp lại, điều kiện kích hoạt và điều kiện chặn, va chạm trực diện và sượt cạnh, nhiều sự kiện cùng lúc, pause/hủy và replay khi chúng có thể làm đổi kết quả. Ghi mỗi biến thể có khác biệt thành một ca riêng.
- **Quay đủ trước, trong và sau sự kiện.** Ghi level, loại đối tượng, trạng thái ban đầu, chuỗi thao tác và tốc độ khung hình của video. Chọn mốc t=0 tại sự kiện có thể nhận diện trên cả hai bản, như lúc input được xử lý hoặc lúc trạng thái đổi. Rà từng khung hình quanh mốc đó để lấy thời điểm bắt đầu, đỉnh và kết thúc của mỗi lớp phản hồi. Ghi độ trễ, thứ tự giữa các lớp và frame/timecode làm bằng chứng. Với hiệu ứng quá ngắn so với video hoặc ngẫu nhiên, ghi độ phân giải thời gian, quan sát thêm lượt hoặc đối chiếu clip/config. Đánh dấu phần còn thiếu là chưa xác minh.
- **Kiểm tra cả gameplay và từng lớp phản hồi.** Ghi trạng thái gameplay và giá trị liên quan trước/sau sự kiện. Rà từng lớp hiển thị, gồm thay đổi hình dáng, vị trí, màu, độ sáng, chuyển động, VFX, camera và HUD. Ghi âm thanh và haptic nếu có. Ghi transform, kích thước, màu/alpha, lớp vẽ, keyframe, easing, thời lượng, thời điểm dọn hiệu ứng và hành vi khi đối tượng được tái sử dụng. Ghi rõ ca mà bản gốc không phát hiệu ứng.
- **Dựng và kiểm tra theo cùng mốc.** Kích hoạt animation/VFX từ sự kiện gameplay tương ứng. Chạy lại cùng ca trong PlayMode, căn hai video theo t=0 và so kết quả mechanics cùng thứ tự, hình dáng và timing của các lớp phản hồi. So cả các ca kích hoạt liên tiếp hoặc chồng lấn để phát hiện hiệu ứng bị bỏ qua, phát hai lần hay còn sót sau replay. Ghi vào hồ sơ ID ca, trigger, state trước/sau, lớp phản hồi và mốc xuất hiện/kết thúc, bằng chứng của hai bản và trạng thái. Đánh dấu đạt sau khi cả kết quả mechanics và các lớp phản hồi đã đối chiếu khớp.

## Độ bao phủ và báo cáo

Chốt danh sách mục cần đạt theo ID cùng cấu hình áp dụng trước khi tổng hợp. Bổ sung mục mới tìm được trong phạm vi và ghi lý do với mục ngoài phạm vi. Với bản dựng full, đối soát theo [hai lượt quét](flow-coverage.md#đối-soát-trước-bàn-giao). Liên kết từng mục với các ca và bằng chứng trên cả hai bản.

| Phần | Đơn vị kiểm chứng |
|---|---|
| Init và chuyển cảnh | Mỗi pha khởi động, mỗi ngữ cảnh chuyển cảnh và mốc bàn giao input. Tách cold start với chuyển Home → Game. |
| Cấu trúc gameplay | Mỗi prefab, instance và component trong [danh mục nguồn](gameplay-objects.md#nghiệm-thu-gameobject-và-hành-vi). Đối chiếu cấu trúc và giá trị sau load/bind. |
| Dữ liệu level | Mỗi level và biến thể dữ liệu trong phạm vi. Đối chiếu trường, giá trị và tham chiếu của catalog runtime sau import. |
| Luật và tiến trình | Mỗi nhánh và biến thể có hành vi khác nhau. Gắn ca chạy lại cho thao tác, chuyển trạng thái, gián đoạn và save khi có. |
| UI và popup | Mỗi thành phần và chi tiết con theo [danh mục UI](ui-reconstruction.md#danh-mục-từ-bản-gốc), [chi tiết/thứ tự lớp](ui-reconstruction.md#chi-tiết-và-thứ-tự-lớp-trên-mọi-thành-phần-ui) và [capture, binding, hành vi runtime](scroll-and-runtime-ui.md#áp-dụng-cho-mọi-thành-phần-ui). Gắn ca hình/layout/asset/9-slice, trigger, dữ liệu/trạng thái, animation và callback/kết quả trên mọi nhóm, có hoặc không có scroll. |
| Hiệu ứng | Mỗi lớp animation, VFX, audio và haptic theo trigger và mốc của ca có hiệu ứng. |

Báo theo từng phần số mục **đạt**, **sai lệch** và **chưa xác minh** trên tổng số mục trong phạm vi. Ghi riêng các mục ngoài phạm vi, các ca chưa tái lập, phiên bản và môi trường của từng bản. Một mục chỉ đạt khi các ca bắt buộc của nó có bằng chứng khớp. Ví dụ nạp đủ 100 layout xác nhận khả năng nạp level, còn thắng/thua, hiệu ứng, popup và Save có bộ ca riêng. Khi chưa khớp hoặc thiếu bằng chứng, ghi ID, phần đã xác nhận, phần hụt và bước đối chiếu còn thiếu. Chỉ kết luận **đạt 100% trong phạm vi đã chốt** khi toàn bộ mục bắt buộc đạt theo tiêu chí và môi trường đã ghi.
