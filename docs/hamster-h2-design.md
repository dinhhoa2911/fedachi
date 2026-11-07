# H2.1 — Đề xuất ngoại hình và bố cục Itachi

Chờ chủ dự án duyệt; đây chưa phải bộ frame để chạy. Dùng đúng ảnh truy cập
được trong `samples/itachi.petpack → preview.png`, không dùng hamster mẫu.
Workspace không có ảnh gốc độc lập. Cần xác nhận preview hiện có đúng là
Itachi và đủ làm nguồn; nếu cần đối chiếu ảnh thật, chủ dự án gửi lại ảnh gốc.

Ảnh cá nhân giữ trong output local `build/hamster-h2-review/` (Git ignored),
không nhúng vào tài liệu được commit hoặc gói phân phối. Chưa xác minh quyền
phân phối; việc dùng để duyệt cá nhân theo yêu cầu không tự cấp quyền phát hành.

## Ngoại hình đề xuất

- Giữ màu lông vàng kem, bụng trắng, mắt đỏ nâu, tai tròn và thân mũm mĩm.
- Giữ chất lông mềm và tỷ lệ theo ảnh hiện có; không chuyển sang hamster
  mẫu, pixel art hoặc tạo một khuôn mặt mới khi chưa duyệt.
- Swatch dự kiến: lông `#E9C991`, bụng `#F8F2E8`, mắt `#5D2A26`, tai
  `#D8ABA3`; đạo cụ gỗ `#B9916D`, đệm olive `#737A58`. Đây là đề xuất để
  duyệt, chưa phải phép đo màu ảnh gốc hoặc khóa màu cho mọi frame.
- Supervisor đang chưa có áo/phụ kiện; cần chốt với chủ dự án, không tự
  suy trang phục từ các petpack nhân vật khác.
- Ảnh tham chiếu giữ nguyên byte/alpha. Viền và pixel màu còn sót ở ảnh hiện
  có không được coi là chuẩn alpha sạch cho H2; chưa chỉnh ảnh trong H2.1.

## Canvas và anchor

Đề xuất base **mới** và cả sáu clip dùng `size: [256,256]`,
`anchor: [128,224]`. X đặt giữa để lật ngang không cắt đạo cụ; anchor nằm ở
đường đặt chân/đệm, chừa 32 px phía dưới. Đạo cụ nằm trong lề an toàn 12 px,
không crop/resize theo silhouette từng frame. Mọi action mới phải khớp base.

Fixture H1.3 và gói Itachi hiện có vẫn là 180x180 / [90,154], giữ nguyên.
Không ghép clip 256 vào base 180: reader companion sẽ từ chối. Bộ mới có
base riêng cùng thông số; không migration, không sửa settings/profile cũ.
Window vẫn có thể hiển thị 120/180/240 theo fit của player hiện có.

## Frame plan dự kiến

Cập nhật 2026-11-07: bảng dưới là kế hoạch lịch sử H2.1. Bộ local được cung
cấp hiện có 8 frame/8 FPS mỗi action; Drink Break đổi thành `loop: true`,
3 vòng/3 giây theo hợp đồng cập nhật. Tiny Kiss vẫn một lượt/1 giây.
Không tái tạo ảnh hay sửa preview lịch sử cho thay đổi nhịp phát này.

| Clip | Frame | FPS | Loop | Thời lượng điều khiển |
| --- | ---: | ---: | --- | --- |
| Base idle | 16 | 8 | true | Theo behavior nền |
| Base walk | 12 | 12 | true | Theo behavior nền |
| Base sleep | 16 | 8 | true | Theo behavior nền |
| Base drag | 8 | 8 | true | Đến khi thả |
| Wheel Run | 12 | 12 | true | 6 giây, tại chỗ |
| Drink Break | 24 | 12 | false | 2 giây, một lượt |
| Nap Time | 16 | 8 | true | 8 giây |
| Pancake Pose | 16 | 8 | true | 5 giây |
| Tiny Kiss | 12 | 12 | false | 1 giây, một lượt |
| Desk Supervisor | 16 | 8 | true | 6 giây |

Tổng 148 frame và tối đa 7 preview riêng = **155 PNG**, khoảng
**40.632.320 byte / 38,75 MiB RGBA**, dưới 128 MiB. Không action nào quá
300 frame, FPS dưới 30, canvas dưới 1024, tổng file dưới 1000. Đặt mục tiêu
PNG tối đa 1 MiB/file và tổng không quá 155 MiB nén (giới hạn reader 8 MiB/file,
200 MiB tổng). Chỉ là budget thiết kế; byte nén, cache thực, alpha, loop và
native mask phải đo khi đã có frame, chưa được coi PASS từ tính toán này.

Loop/duration khớp danh mục H1, clip hữu hạn lấy frame/FPS. Không đổi
scheduler hoặc duration trong code để vừa artwork. 155 PNG tính cộng gộp
base và các thư mục action, không nhân budget riêng cho mỗi clip.

## Bố cục đạo cụ để duyệt

| Action | Bố trí | Phần chưa dựng |
| --- | --- | --- |
| Wheel Run | Bánh xe gỗ giữa canvas, vòng tâm [128,132], bán kính 94; chân đế dưới | Pose chạy, bước chân/nhịp bánh xe |
| Drink Break | Bình bên phải, vòi hướng vào vùng mõm, trụ không ra ngoài lề | Pose uống và tiếp xúc đầu vòi |
| Nap Time | Đệm oval olive giữa vùng chân, vòng đứt biểu diễn vùng cuộn | Tư thế cuộn ngủ và nhịp thở |
| Pancake Pose | Lót thấp rộng, vùng pose dẹt phía trên | Thân nằm bẹp, bụng/đầu nhất quán |
| Tiny Kiss | Không đạo cụ lớn; trái tim nhỏ là hiệu ứng dự kiến | Quay mặt và động tác hôn |
| Desk Supervisor | Bàn gỗ thấp và cốc nhỏ, không quan sát camera/công việc | Pose quan sát và quyết định trang phục |

Các ô dùng **cùng ảnh tham chiếu nguyên bản**, không phải sáu pose mới.
Nap/Pancake/Kiss dùng ảnh mờ để tránh giả vờ đã tạo tư thế. Vị trí/scale trong
sơ đồ chỉ để duyệt bố cục; khi dựng frame phải giữ cùng tỷ lệ nhân vật/base
và anchor, không dùng overlay này làm tài nguyên sản xuất.

## Cần chủ dự án duyệt trước H2.2–H2.5

- Ảnh đang hiển thị có đúng Itachi? Có cần ảnh gốc khác để đối chiếu không?
- Ngoại hình, chất lông và nhóm màu có phù hợp không?
- Chấp nhận canvas/anchor mới và kích thước hamster so với đạo cụ?
- Chấp nhận bánh xe gỗ, bình bên phải, đệm olive, lót thấp và bàn gỗ?
- Supervisor không mặc áo hay cần trang phục cụ thể/ảnh tham chiếu bổ sung?

Chưa gọi API AI, tạo animation frame, đổi player/mask hoặc định dạng ZIP.
H2 tiếp tục dùng companion local: thư viện/importer/backup v1 **không** tự
hỗ trợ phần mở rộng. Chỉ tiếp tục sau khi có duyệt; chưa làm H3/Keyboard Buddy.
