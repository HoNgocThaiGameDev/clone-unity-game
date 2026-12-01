# Mức nghiệm thu, hồ sơ đối chiếu và báo cáo

Đọc khi chốt phạm vi, lập hồ sơ một game, xác minh sai lệch hoặc viết báo cáo. Một hàng hồ sơ là một thành phần ở một trạng thái, hoặc một cơ chế dưới một bộ điều kiện.

## Mức nghiệm thu

Chốt mức với người dùng khi bắt đầu; nếu người dùng không nói, dùng **L2**. Ghi mức vào manifest. Mức quyết định bao nhiêu bằng chứng cần cho mỗi mục, không thay đổi quy tắc framework.

| Mức | Dùng khi | Bằng chứng cần cho mỗi mục |
|---|---|---|
| **L1 – Smoke** | Dựng thử, demo, kiểm tra nhanh một cụm | Chạy được qua entry point thật; một ảnh trạng thái chính mỗi màn; luồng điều hướng chính đúng đích. Không đo pixel hay timing. |
| **L2 – Parity chính** (mặc định) | Bản dựng full, sửa lỗi người dùng báo | Mọi trạng thái có thật trong danh mục; ảnh hai bản cùng viewport; giá trị binding và đích thao tác đúng; timing lớn (popup, chuyển cảnh) đo theo timecode; một cấu hình notch. |
| **L3 – Pixel parity** | Người dùng yêu cầu khớp chi tiết, hoặc mục đã được báo lỗi hình | Thêm crop 1:1 góc/viền/giao lớp, frame giữa animation, nhiều mức fill, kích thước nhỏ nhất, ngưỡng sai số px/ms. |

Ưu tiên trong mỗi mức: **P0** luồng chơi chính (Init → Menu → Game → kết quả → next/retry), **P1** popup và meta thường gặp, **P2** nhánh hiếm, trạng thái mở khóa sâu, chi tiết trang trí. Hết thời gian hoặc ngân sách thì bàn giao P0 đầy đủ trước khi mở rộng P1/P2, và báo rõ phần chưa làm.

## Quy tắc đóng mục

Đây là quy tắc duy nhất về việc khi nào một mục được đánh dấu đạt; các tài liệu khác trỏ về đây.

- Trạng thái mỗi hàng: **đạt**, **sai lệch**, **chưa xác minh**, **ngoài phạm vi** (kèm lý do).
- Một mục chỉ **đạt** khi mọi ca bắt buộc của nó ở mức đã chốt có bằng chứng khớp ở cả hai bản. Mục cha chỉ đạt khi mọi mục con bắt buộc đã đạt.
- Bằng chứng chỉ đóng đúng phần nó chứng minh: một ảnh đẹp không đóng hành vi; một nút bấm được không đóng hình; nạp được 100 level chỉ đóng khả năng nạp, còn thắng/thua, hiệu ứng, popup, save có ca riêng; asset đã trích xuất hay hàm đã decompile chỉ xác nhận nguồn, hàng nghiệm thu vẫn cần bằng chứng Unity.
- Placeholder, số hardcode, dữ liệu mẫu, dòng "offline/unavailable" hay một ảnh đầu không thay cho UI hoặc chức năng chưa dựng. Thiếu backend thì dựng phần có nguồn qua adapter và snapshot thử, đánh dấu **preview**, giữ phần tích hợp **chưa xác minh**.
- Fixture trong bộ nhớ, gọi method trực tiếp hoặc ép nhánh là ca kiểm nội bộ; đánh dấu parity chỉ sau khi tái hiện qua input thật trên level có sẵn.

## Hồ sơ gameplay

Lập từ tài liệu, dữ liệu và lượt chơi đại diện. Với đợt sửa hẹp, chỉ cập nhật phần liên quan. Ghi nguồn và mức xác minh cho trường ảnh hưởng luật hoặc cấu trúc level.

| Nhóm | Cần xác định |
|---|---|
| Vòng chơi và input | Tap, kéo, vuốt, thao tác kết hợp; input hợp lệ/bị từ chối; thời điểm khóa và mở input. |
| Cấu trúc level | Lưới, vật chứa có thứ tự, làn, danh sách đối tượng, nhiều vùng; ID, tọa độ/thứ tự, lớp đối tượng, giá trị mặc định. |
| Luật và trình tự | Điều kiện thao tác, thay đổi state, chuỗi xử lý, xử lý đồng thời, ngẫu nhiên, thời điểm cập nhật HUD. |
| Mục tiêu và tiến trình | Mục tiêu, giới hạn lượt/thời gian, thắng, thua, replay, mở khóa, tác động save. |
| Điều hướng UI | Tab mặc định, điều kiện mở, trang đích, trạng thái sau Back hoặc khi về từ gameplay. |

Với mỗi luật, tìm thao tác hợp lệ, bị chặn, điều kiện biên và tương tác với luật khác. Ví dụ theo dòng game:

| Dòng | Dữ liệu và vùng chỉnh sửa | Ca đại diện |
|---|---|---|
| Sort | Vật chứa có sức chứa, danh sách phần tử theo thứ tự | Chuyển hợp lệ, đích đầy, phần tử bị chặn, hoàn thành nhóm |
| Match | Lưới, tile, lớp cản, mục tiêu | Đổi chỗ hợp lệ/bị từ chối, xóa nhóm, rơi/lấp, combo, cập nhật mục tiêu |
| Jam | Lưới/làn, footprint, hướng, lối thoát | Lối thoát mở/bị chặn, chạm biên, trạng thái sau khi vật rời sân |
| Block placement | Lưới đặt, danh sách hình khối | Vừa khít, đè ô/vượt biên, xóa hàng/cột, hết vị trí |
| Merge | Lưới/khay, loại, cấp, giới hạn | Ghép hợp lệ, cấp không khớp, chuỗi ghép, khay đầy |

### Rà từng cơ chế

- Dùng danh mục GameObject ([gameplay-objects.md](gameplay-objects.md)) để tìm cơ chế theo component, cấu hình và nhánh chọn lúc chạy. Gắn nguyên liệu, obstacle, booster, tutorial, biến thể kết quả với level và input kích hoạt được.
- Mỗi cơ chế ghi chuỗi **input/collision → lọc → thay đổi đối tượng → luật và tiến trình → HUD/popup/VFX → mở lại input hoặc kết thúc**. Tách nhánh khác nhau về thứ tự va chạm, ngưỡng, giới hạn lượt, reward, animation, âm thanh, rung. Gameplay vật lý: ghi bước mô phỏng, thứ tự sự kiện, tiêu chí kết thúc; seed/vật lý thay đổi giữa lượt thì đo phạm vi hành vi.
- Đối chiếu HUD theo từng mốc của ca, kể cả khi state cuối giống nhau (ví dụ vuốt hụt giữ nguyên lượt nhưng vẫn vẽ trail).
- Thắng, thua, hết lượt, retry, next, thoát: trigger, độ trễ, đúng biến thể popup, đúng đích nút, input sau chuyển, save và thưởng.

## Mẫu hồ sơ và manifest

Template: [`templates/evidence-table.md`](../templates/evidence-table.md) và [`templates/manifest.schema.json`](../templates/manifest.schema.json).

| ID | Thành phần và trạng thái | Đầu vào và cách tái hiện | Asset gốc → Unity | Bằng chứng gốc, giá trị mong đợi | Bằng chứng Unity, kết quả đo | Trạng thái |
|---|---|---|---|---|---|---|

Mỗi bộ hồ sơ có một manifest: phiên bản bản gốc và bản Unity, framework, mức nghiệm thu, cấu hình capture, phạm vi, công cụ từ preflight. Gắn từng ca với trạng thái người chơi, level/biến thể, locale, viewport, FPS. Ghi seed nếu xác định được. Với so hình và timing, ghi đơn vị, vùng đo, mốc và ngưỡng sai số trước khi đánh giá; chưa có ngưỡng thì ghi giá trị đo để người dùng quyết định. Nhãn nguồn: **đọc trực tiếp**, **đo runtime**, **suy luận**.

## Thu runtime và so sánh

- Mọi lệnh ADB dùng đúng `-s <serial>` và package. Dùng [`scripts/adb_capture.sh`](../scripts/adb_capture.sh) cho screencap/screenrecord/logcat có giới hạn. Chọn cùng độ phân giải, viewport và trạng thái cho lượt Unity.
- Thao tác có thể tự lưu (Play, Next, Replay) chạy trên hồ sơ thử hoặc preview cô lập. Chưa có môi trường cô lập thì quan sát trạng thái hiện tại và ghi ca phụ thuộc save là chưa xác minh. Khi được phép đổi save/cấu hình emulator: sao lưu trước, phục hồi cả khi lỗi, kiểm tra lại. Nhảy level chỉ xác nhận ảnh và luật level đó; tiến trình cần Play/Next/Replay thực tế.
- Căn theo cùng sự kiện và cùng thời điểm animation. So anchor, pivot, kích thước, Safe Area, hitbox, sprite trim, thứ tự vẽ, material, alpha, khả năng nhận chạm; ghi riêng trigger, keyframe, easing, duration, stagger, loop, audio/haptic, hành vi khi pause/hủy.
- Crop bỏ khung giả lập và UI hệ thống, ghi lại vùng crop.
- Chạy EditMode cho dữ liệu, collider, mechanics, save; PlayMode từ `Init` cho loading, Menu, gameplay, popup, thắng/thua, replay, next. Phân biệt rõ: PlayMode, so ảnh Android gốc với Editor (**liên môi trường**) và đối chiếu hai APK trên Android.

## Ca chơi có thể chạy lại

1. **Trạng thái đầu và input:** ID ca, level/biến thể, board, tiến trình người chơi, chuỗi thao tác (đích/tọa độ, thời điểm tương đối), seed nếu biết. Chưa có seed thì lặp ca trên bản gốc để tách hành vi ổn định và phần ngẫu nhiên.
2. **Kết quả theo mốc có thật:** input nhận/từ chối, board đổi, từng bước dây chuyền, HUD cập nhật, input mở lại; kèm frame/timecode.
3. **Chạy lại trong PlayMode**, so theo thứ tự mốc, ghi mốc lệch đầu tiên. Sau khi sửa, chạy lại ca đó và các ca hồi quy liên quan.

## Gián đoạn và quay lại

Khi bản gốc có hành vi tương ứng, đặt ca ở mốc có thể đổi kết quả (input đang khóa, animation đang chạy, chuỗi xử lý chưa xong). Thử Back, pause, xuống nền rồi quay lại, replay, thoát và vào lại. Ghi board, input, HUD/popup, tiến trình trước gián đoạn, lúc quay lại và sau khi ổn định. Ghi rõ ca chạy trong PlayMode và ca vòng đời Android còn cần đối chiếu trên Android.

## Theo dõi từng lần cơ chế kích hoạt

- **Ca theo nhánh thực thi:** từ input/va chạm/timer/điều kiện level đến thay đổi state và phản hồi. Xét lần đầu và lặp lại, điều kiện chặn, nhiều sự kiện cùng lúc, pause/hủy, replay khi chúng đổi kết quả.
- **Quay trước, trong, sau sự kiện:** chọn `t=0` nhận diện được ở cả hai bản; lấy bắt đầu, đỉnh, kết thúc của mỗi lớp phản hồi (`ffprobe`/`ffmpeg`). Hiệu ứng ngắn hơn độ phân giải video thì quan sát thêm lượt hoặc đối chiếu clip/config.
- **Gameplay và từng lớp phản hồi:** state trước/sau; hình, vị trí, màu, chuyển động, VFX, camera, HUD, âm thanh, haptic; thời điểm dọn hiệu ứng, hành vi khi đối tượng được tái sử dụng.
- **Dựng và kiểm theo cùng mốc:** kích hoạt animation/VFX từ sự kiện gameplay tương ứng; so cả ca kích hoạt liên tiếp/chồng lấn để bắt hiệu ứng bị bỏ, phát hai lần hoặc sót sau replay.

## Độ bao phủ và báo cáo

Chốt danh sách mục theo ID và mức nghiệm thu trước khi tổng hợp. Bản dựng full đối soát theo [flow-coverage.md](flow-coverage.md) (mục "Đối soát trước bàn giao").

| Phần | Đơn vị kiểm chứng |
|---|---|
| Init và chuyển cảnh | Mỗi pha khởi động, mỗi ngữ cảnh chuyển cảnh, mốc mở input; cold start tách khỏi Home → Game. |
| Cấu trúc gameplay | Mỗi prefab, instance, component trong danh mục nguồn, sau load/bind. |
| Dữ liệu level | Mỗi level và biến thể trong phạm vi, so với catalog runtime sau import. |
| Luật và tiến trình | Mỗi nhánh có hành vi khác; ca chạy lại cho thao tác, chuyển trạng thái, gián đoạn, save. |
| UI và popup | Mỗi thành phần và chi tiết con theo danh mục UI: hình/layout/asset, dữ liệu/trạng thái, animation, callback. |
| Hiệu ứng | Mỗi lớp animation, VFX, audio, haptic theo trigger và mốc. |

Báo theo từng phần: số **đạt**, **sai lệch**, **chưa xác minh** trên tổng số mục, kèm mức nghiệm thu và mức ưu tiên đã làm. Ghi riêng mục ngoài phạm vi, ca chưa tái lập, phiên bản và môi trường từng bản. Mục chưa đạt ghi ID, phần đã xác nhận, phần hụt và bước còn thiếu. Chỉ kết luận **đạt 100% ở mức Lx trong phạm vi đã chốt** khi toàn bộ mục bắt buộc đạt theo mục "Quy tắc đóng mục" ở trên.
