# H1 — Hợp đồng companion local 1

## Quyết định tương thích

Không đổi manifest v1 hoặc importer ZIP. H1 dùng cấu hình **local riêng**
`companion.json`, chỉ đọc khi gọi rõ `load_companion(directory)`. Desktop
H1.4 nạp qua `--companion-dir`; `--pet-dir`, thư viện và backup không tự nạp
cấu hình này. Hai cờ chọn nguồn không được dùng đồng thời.
Không suy ra hamster từ ID/tên; phải khai báo `species: "hamster"`.
Gói v1 thiếu companion tiếp tục chạy như trước, không được cấp hành động mới.

```json
{
  "companion_version": 1,
  "species": "hamster",
  "base": "base",
  "actions": {"wheel_run": "actions/wheel_run"}
}
```

`base` và mỗi giá trị actions là đường dẫn thư mục tương đối nằm trong cùng
root, chứa manifest v1 + PNG. Từ chối đường dẫn thoát root, symlink/junction,
JSON trùng/trường lạ, species/version sai, tên hành động lạ và trùng thư mục.
Không có trường capabilities thứ hai: tập khóa actions đã validate là
nguồn duy nhất của khả năng. Action khai báo nhưng thiếu file là lỗi,
không fallback idle và báo thành công.

Mỗi thư mục action chỉ khai báo `idle` trong manifest v1; đây là **slot chứa
clip**, không có nghĩa hành động hamster trở thành trạng thái idle.
Slot idle của actions/wheel_run chứa frame bánh xe. Domain trả tên wheel_run;
cầu nối H1.4 chọn player đã preload clip đó. Base giữ fallback cơ bản như cũ.
Canvas/anchor action phải khớp base, tính cả đạo cụ; không crop từng frame.

Frame order, FPS 1–30, 1–300 frame, 1–1024 px, PNG alpha 8-bit và giới hạn
từng file giữ từ validator v1. Toàn bộ base + actions cộng gộp tối đa 1000
PNG duy nhất, 200 MiB PNG nén và 128 MiB RGBA. Companion JSON tối đa 1 MiB.
Đầy đủ PNG phải được decoder hiện có kiểm tra trước khi dùng; header không đủ.

Đây là hợp đồng fixture/local, **chưa phải ZIP .petpack hamster**.
Không thêm companion.json vào ZIP hoặc backup v1: importer từ chối file lạ.
H1.4 dùng thư mục companion ngoài thư viện cho một phiên chạy, không lưu
capability/path companion vào settings hoặc backup. H2 tiếp tục tạo tài
nguyên theo bố cục local này; ZIP companion/quản lý/backup riêng chưa triển
khai, cần quyết định rõ trước khi phân phối ở H5. Không strip sidecar,
nâng version hoặc migration im lặng.

## Danh mục và vòng đời (nguồn trong domain/hamster_actions.py)

| Tên | Clip loop | Thời lượng | Kết thúc |
| --- | --- | --- | --- |
| wheel_run | true | 6 giây hoạt động | idle, tại chỗ |
| drink_break | false | số frame / FPS, một lượt | idle |
| nap_time | true | 8 giây hoạt động | idle |
| pancake_pose | true | 5 giây hoạt động | idle |
| tiny_kiss | false | số frame / FPS, một lượt | idle |
| desk_supervisor | true | 6 giây hoạt động | idle |

Không tự bật scheduler hoặc Keyboard Buddy. Thời gian chỉ tiến khi caller
cung cấp delta đang hoạt động, hữu hạn không âm; test dùng delta giả.
Loop phải khớp danh mục. Cùng request không khởi động lại timeline.
Manual > keyboard > automatic; request thấp hơn bị từ chối, cùng mức được
chọn action khác. Action thiếu bị từ chối, không đổi action đang chạy.
Khi action chạy, controller giữ quyền và Behavior nền không tick/di chuyển.
Kết thúc về idle và trả quyền cho Behavior nền, giữ lựa chọn tự động đã có.
Lệnh cơ bản đứng/đi/ngủ hủy action đang chạy trước khi áp dụng lệnh mới.

Pause/ẩn/lock/sleep giữ action và elapsed, chặn request, bỏ delta lúc dừng;
resume không bù. Các cờ độc lập. Kéo hủy action, ưu tiên drag, thả về idle;
không tự chạy lại action đã hủy. Đổi pet/thoát gọi cancel và bỏ controller cũ.
Tất cả action cho phép ngắt bằng kéo/đổi pet hoặc request ưu tiên đủ cao.
Bộ hành vi gói không hỗ trợ không bị sửa.

## Cổng tích hợp

FIX-01 đã được chủ dự án xác nhận. H1.4 nạp metadata/QImage ở worker qua
pipeline có hủy; GUI tạo QPixmap bằng AnimationPlayer hiện có. Chỉ công bố
capability sau khi nạp thành công, lỗi giữ bộ trước và hiện trạng thái trong
cửa sổ thư viện. Clip/frame/mask được chuẩn bị trước paint, kể cả khi đổi
action/hướng/kích thước; paintEvent chỉ vẽ pixmap đã chuẩn bị.

Chọn pet v1 từ thư viện hủy companion và giải phóng các clip, lưu lựa chọn
v1 theo quy tắc cũ. Companion CLI giữ ID v1 đã lưu. Menu ẩn khi không có
action, vô hiệu khi pause/ẩn/lock/kéo hoặc worker bận. Không có hook bàn
phím, scheduler hamster tự động hoặc portable mới trong H1.4.
TASKS.md là tiến độ và phạm vi hiện tại duy nhất. Hợp đồng này không tự cho
phép sinh tài nguyên, đổi ZIP hoặc triển khai các mốc tiếp theo.
