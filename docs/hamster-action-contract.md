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
| drink_break | true | 3 × số frame / FPS, đúng ba vòng | idle |
| nap_time | true | 8 giây hoạt động | idle |
| pancake_pose | true | 5 giây hoạt động | idle |
| tiny_kiss | false | số frame / FPS, một lượt | idle |
| desk_supervisor | true | 6 giây hoạt động | idle |

H1 chưa bật scheduler; H3 bổ sung lịch và H4 bổ sung Keyboard Buddy theo
chính sách bên dưới. Thời gian chỉ tiến khi caller
cung cấp delta đang hoạt động, hữu hạn không âm; test dùng delta giả.
Loop phải khớp danh mục. Cùng request không khởi động lại timeline.
Drink Break H2 dùng 8 frame ở 8 FPS: mỗi vòng 1 giây, tổng 3 giây hoạt động.
Controller kết thúc sau ba vòng dù manifest dùng `loop: true`; Tiny Kiss
vẫn `loop: false`, kết thúc sau đúng một lượt theo frame/FPS thực tế.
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

## H3 — Chính sách tự động

H3 dùng `HamsterScheduler` độc lập Qt, nhận delta từ SessionClock và RNG có
thể thay trong test. Tùy chọn `automatic` hiện có điều khiển scheduler
hamster khi đã nạp companion; không thêm settings trùng hoặc đổi schema.
Khi companion tồn tại, không tick Behavior tự động nền. Gói v1 không có
companion giữ nguyên scheduler và lựa chọn cũ.

| Action tự động | Trọng số | Cooldown (giây hoạt động từ lúc bắt đầu) |
| --- | ---: | ---: |
| wheel_run | 3 | 30 |
| drink_break | 2 | 45 |
| nap_time | 1 | 90 |
| pancake_pose | 2 | 35 |
| desk_supervisor | 2 | 30 |

Tiny Kiss chỉ menu/nhấp đúp, không tự động. Chỉ xét clip đã nạp thành công.
Nếu có nhiều action tự động được hỗ trợ, không chọn liên tiếp cùng action;
nếu chỉ hỗ trợ một action, được chọn lại sau cooldown và khoảng nghỉ.
Drink Break có thể được chọn lại bằng menu ngay sau khi kết thúc, không
chịu cooldown thủ công; mỗi lần vẫn ba vòng. Chọn lại khi còn active giữ
elapsed theo hợp đồng H1, không khởi động lại từ frame đầu.

Khoảng nghỉ ngẫu nhiên 8–15 giây hoạt động sau nạp, bật tự động, hoàn thành
clip hoặc lệnh thủ công/kéo-thả. Khi clip hoàn thành và tự động bật,
scheduler chọn một trong ba trạng thái cơ bản `idle`/`walk`/`sleep` cho
khoảng nghỉ. Mỗi trạng thái giữ 4–9 giây hoạt động rồi có thể đổi sang
trạng thái cơ bản khác, không chọn liền cùng trạng thái. Đi dùng vận tốc/
biên nền hiện có, đứng và ngủ tại chỗ. Hết khoảng nghỉ chỉ chọn action
hamster đủ cooldown; nếu chưa có thì tiếp tục các động tác cơ bản.
Không cần xuất hiện đủ cả ba trong từng khoảng nghỉ ngắn. Chính scheduler
hamster chọn trạng thái cơ bản, không tick Behavior nền. Lệnh đứng/đi/ngủ
thủ công giữ đến hết khoảng nghỉ trước khi tự động chọn tiếp. Tự động tắt
thì không tự đổi trạng thái; clip hết về Idle. Cooldown bắt đầu cả khi người dùng chọn manual;
không chặn manual vì cooldown. Clip đang chạy giữ quyền đến hết hoặc bị
ngắt; scheduler không request khi controller còn active. Chọn manual cùng
clip tự động nâng ưu tiên và giữ tiến độ. Tắt tự động hủy clip AUTOMATIC,
về idle, giữ clip MANUAL đang chạy. Lệnh đứng/đi/ngủ được giữ ít nhất đến
hết khoảng nghỉ trước khi lịch tự động được quyền chọn lại.

Pause/ẩn/lock/sleep không cấp delta; không bù sau resume. Kéo đóng băng
thời gian scheduler, thả tạo khoảng nghỉ mới. Đổi companion tạo scheduler
mới; đổi pet v1/thoát giải phóng toàn bộ companion. Không lưu elapsed,
cooldown hoặc chuỗi lựa chọn vào settings.

Nhấp đúp trái đặt yêu cầu Tiny Kiss, chỉ phát lúc thả nút nếu không kéo
qua ngưỡng `QApplication.startDragDistance()`. Kéo lần thứ hai hủy yêu cầu;
không phát Kiss khi thiếu clip, pause/ẩn/khóa hoặc worker đang bận. Nhấp
phải/menu và nhấp đúp khay giữ hành vi cũ, không gọi focus từ timer.

## Cổng tích hợp

H4 bổ sung trường local tùy chọn `keyboard` trong companion version 1:
`{"keyboard": {"idle": "keyboard/idle", "type": "keyboard/type"}}`.
Hai clip phải cùng có mặt, mỗi manifest v1 chỉ dùng slot idle, `loop: true`,
canvas/anchor khớp base và cùng budget/path validation với sáu action.
Không thêm tên keyboard vào manifest v1/actions. Reader mới vẫn đọc nguyên
companion cũ; reader H1–H3 cũ từ chối rõ trường keyboard lạ. Không tự nâng
hoặc sửa gói cũ. Mapping này là nguồn capability Keyboard Buddy duy nhất.
Thiếu mapping thì không được bật mode; không dùng idle giả thay phản ứng gõ.

Mode mặc định tắt mỗi lần mở app, không lưu enabled. Giữ setting automatic
đã chọn và khóa điều khiển auto khi mode đang bật; tắt mode trả quyền theo
giá trị cũ. Khi bật, hủy action automatic, để action manual hoàn tất trước
khi nghe phím. Menu action manual tạm ngừng listener; hết clip mới nghe lại
với mailbox/timeline sạch. Chọn đứng/đi/ngủ từ menu tắt mode trước khi áp
dụng lệnh. Kéo ưu tiên cao hơn, thả xong nghe hoạt động mới tại vị trí mới.

Domain chỉ nhận delta/count chuẩn hóa, trả typing_started/active/stopped.
Sau 0,2 giây không có hoạt động hợp lệ về keyboard_idle; timeline không
reset mỗi sự kiện, tốc độ giới hạn 1–1,5 lần. Listener Raw Input kiểm tra
header rồi đọc tạm keyboard packet chỉ để lọc Flags/VKey: chỉ nhấn xuống,
bỏ nhả phím và Ctrl/Shift/Alt/Win (generic/trái/phải). Giữ phím thường có
repeat vẫn là hoạt động; shortcut Ctrl+C chỉ C có thể tạo nhịp, Ctrl không
tạo nhịp riêng. Không giải mã ký tự, không lưu trạng thái/danh sách phím.
Buffer packet giới hạn kích thước và xóa ngay cả khi lỗi; chỉ count tối đa
4096 và timestamp mới nhất ra khỏi listener. Sample cũ quá 0,2 s bị bỏ.
Pause/ẩn/lock/sleep/worker bận/kéo/manual ngừng đăng ký; resume bỏ sự kiện
cũ. Đổi pet không hỗ trợ/thoát tắt mode và giải phóng đăng ký. Không hook,
NOLEGACY, NOHOTKEYS, chặn/sửa/phát lại phím, giành focus hoặc nâng quyền.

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
