# Kiến trúc

Ứng dụng dùng cá nhân trên Windows, offline sau khi có tài nguyên. Chỉ sử dụng filesystem local và JSON; không cần database, dịch vụ backend, tài khoản, thanh toán, cửa hàng hoặc website. Giữ các chức năng M1. M2 bổ sung archive/importer/thư viện và giao diện tối thiểu; công cụ AI/local chuẩn bị tài nguyên là tùy chọn ở các mốc sau, không tự gọi API trả phí.

- `domain/behavior.py`: máy trạng thái, thời gian chờ và hướng đi; không import Qt.
- `domain/hamster_actions.py`: danh mục sáu action và vòng đời theo delta hoạt động, ưu tiên/suspension/drag, độc lập Qt; Drink Break ba vòng theo thời lượng clip. Action active nắm quyền đến khi về idle hoặc hủy.
- `domain/hamster_scheduler.py`: H3 chọn theo trọng số/cooldown và khoảng nghỉ 8–15 giây hoạt động, RNG kiểm soát được; Tiny Kiss chỉ manual. Khi companion đã nạp, Window không tick Behavior nền; dùng settings `automatic` hiện có. Manual/kéo và action active ngăn scheduler giành quyền. Đổi pet giải phóng scheduler cùng clip; không lưu cooldown.
  Trong khoảng nghỉ, cùng scheduler chọn idle/walk/sleep theo nhịp 4–9 giây,
  không lặp liền cùng trạng thái cơ bản. Window áp dụng trạng thái và chỉ
  di chuyển khi walk; Behavior nền không tự quyết định song song.
- `packages/companion.py`: đọc companion local khai báo species rõ và tham chiếu thư mục base/clip v1, kiểm tra tổng budget/canvas/anchor/loop. Không thay schema/importer v1 hoặc tự phát hiện từ ID; xem docs/hamster-action-contract.md.
- `desktop/companion.py`: worker chuẩn bị QImage từ các manifest đã kiểm tra budget chung; GUI tạo sẵn AnimationPlayer cho từng clip. Window chọn nguồn render theo action, preload một lần, không đọc đĩa mỗi frame. Menu chỉ có capability đã nạp; đổi pet v1/thoát giải phóng clip. CLI `--companion-dir` là override phiên riêng, không lưu path/capability vào settings; `--pet-dir` vẫn giữ nguyên nghĩa và loại trừ cờ companion.
- `domain/runtime.py`: SessionClock tích lũy elapsed đang chạy, cờ pause/hidden/suspended chỉ trong phiên; bỏ gap >2 s, cap dt0,1 s, không bù thời gian khi tiếp tục.
- `domain/screens.py`: chọn/clamp/fit work area có giao lớn nhất hoặc gần nhất, hỗ trợ tọa độ âm/gap; chỉ dùng logical coordinates, không import Qt.
- `domain/system_events.py`: ánh xạ mã power/session Windows sang sleep/wake/lock/unlock, không gọi API nền tảng.
- `domain/keyboard_buddy.py`: H4 nhận delta/count chuẩn hóa, idle/type,
  typing_started/active/stopped; nghỉ 0,2 s về idle, tốc độ tối đa 1,5x,
  timeline không reset theo từng sự kiện. Không Qt hoặc định danh phím.
- `input/keyboard_activity.py`: đăng ký Raw Input INPUTSINK vào HWND pet
  khi opt-in. Native callback đọc header rồi keyboard packet giới hạn để
  lọc nhả phím/modifier bằng Flags/VKey; xóa buffer ngay, không giải mã ký
  tự hoặc lưu/log keycode. Mailbox thread-safe chỉ có timestamp/count tối
  đa 4096. GUI drain theo tick 33 ms và bỏ mẫu cũ quá 0,2 s. Không worker/hook mới; callback không
  gọi widget. NativeEvent trả về Qt để xử lý mặc định/cleanup WM_INPUT.
- Companion có optional `keyboard` mapping hai clip loop, dùng chung
  validator/budget/preload. Keyboard players tách khỏi menu action hamster.
  Mode mặc định tắt theo phiên; setting automatic không bị sửa. Khi mode
  nắm quyền, scheduler và walk không tick; manual/drag/pause/ẩn/lock có
  ưu tiên, ngừng listener và reset sự kiện/timeline trước khi tiếp tục.
  Đổi HWND đăng ký lại, đổi pet/thoát hủy đăng ký và giải phóng keyboard clip.
- `desktop/window.py`: timer mục tiêu 33 ms (tần số thực phụ thuộc Qt/OS), chỉ render khi hình đổi; tọa độ cửa sổ, kéo, menu, khay và mask nhận chuột.
- `packages/manifest.py`: đọc manifest v1 từ thư mục local, kiểm tra kiểu, đường dẫn, header PNG và giới hạn; không import Qt.
- `packages/archive.py`: kiểm tra ZIP/tên Windows, đọc chunk có giới hạn vào stage riêng, xác minh đường dẫn trước khi xóa; không import Qt.
- `packages/library.py`: thư viện filesystem, metadata, khóa OS liên tiến trình, import/commit bằng rename, dọn staging và xóa/cách ly. Không phụ thuộc widget; decoder Qt được nạp lười khi cần nhập.
- `packages/images.py`: đọc PNG thành QImage, giải mã đầy đủ, đóng QFile trước khi ném lỗi để Windows dọn được stage. Có thể validate từng ảnh rồi bỏ hoặc chuẩn bị cả bộ trong giới hạn cache. Không tạo QPixmap.
- `domain/animation.py`: chọn chỉ số frame theo thời gian đã trôi qua, loop/non-loop, reset khi đổi state và toán điểm neo; không import Qt.
- `desktop/animation_player.py`: AnimationPlayer nạp trước pixmap, thay bộ theo cách giữ bộ cũ nếu lỗi, lật quanh anchor và fallback renderer code. Đã kiểm tra Qt offscreen trên PySide6 6.12.0.
- `desktop/code_renderer.py`: renderer mèo placeholder cũ, dùng khi không nạp được bộ PNG hợp lệ.
- `desktop/library_dialog.py`: cửa sổ local danh sách/preview, nhập/chọn/xóa, tiến độ, trạng thái và chặn thao tác chồng nhau; chỉ decode preview khi liệt kê.
- `desktop/jobs.py`: QThread chạy importer/chuẩn bị ảnh/xóa; cancel Event và kết quả/tiến độ qua signal về GUI. Không chạm widget hoặc tạo QPixmap trong run().
- `assets/sample-cat/`: manifest, 36 frame RGBA và preview tạo bằng code; nguồn và quyền sử dụng trong SOURCE.md. Tạo lại bằng tools/generate_sample_pet.py.
- `settings.py`: JSON nguyên tử, cấu hình M1/M2 và automatic; tương thích settings cũ. Không lưu pause/hidden/suspended.
- `diagnostics.py`: log xoay vòng code/type-only, 256 KiB + 2 bản cũ; không lưu exception message/path/traceback, lỗi thư mục log không làm app sập.
- `main.py`: khởi tạo QApplication, đường dẫn cấu hình, chọn thư mục qua `--pet-dir` và smoke test không ghi đè cấu hình thật.

Dùng SessionClock trên monotonic thay vì wall elapsed trực tiếp vào paint. Quyết định hành vi chạy local. Cửa sổ đi trên trục ngang tại độ cao hiện tại; người dùng kéo để đổi độ cao. Chọn work area thực theo giao/độ gần, không dùng bounding rectangle ảo có thể gồm khoảng trống giữa màn hình.

Window khởi tạo player theo thứ tự: `--pet-dir` → ID thư viện đã lưu → mẫu. CLI không thay ID đã lưu; lựa chọn qua UI được lưu rõ ràng. Gói đã lưu mất/hỏng chuyển về mẫu; CLI không hợp lệ giữ fallback code của M1. Ảnh chỉ đọc khi load, không đọc trong paintEvent. Icon dùng preview đã cache, không khởi động timeline. Đóng app giải phóng cache.

M2 nhập qua worker: giữ khóa thư viện → dọn stage cũ → kiểm tra ZIP → extract có giới hạn → validator v1 → decode QImage → kiểm tra hủy → rename stage sang tên UUID trong pets. Chỉ commit khi mọi kiểm tra đạt; gói trùng ID không được ghi đè. Lỗi/hủy trước commit giữ thư viện cũ. List metadata/header không giải mã hoạt ảnh, staging không được liệt kê.

Kích hoạt qua worker chuẩn bị QImage, rồi GUI tạo QPixmap và đổi bộ nguyên tử. Nếu lỗi, giữ bộ/ID đang dùng. Thay thành công bỏ tham chiếu cache cũ, giữ kích thước và anchor, reset idle, lưu ID. Không dùng QPixmap trong worker (adopt có kiểm tra GUI thread).

Xóa phải xác nhận, mẫu được bảo vệ. Nếu đang dùng thì kích hoạt mẫu trước, đợi nhả cache rồi worker xóa. Root/UUID/reparse được kiểm tra trước mọi xóa đệ quy. Gói được chuyển vào staging trước khi dọn; lỗi rename giữ nguyên gói, lỗi dọn sau rename giữ dữ liệu cách ly và báo đúng kết quả. Khóa OS tự nhả khi tiến trình thoát; dọn stage không đụng stage đang dùng bởi tiến trình khác hoặc thư mục lạ.

Đóng app khi worker bận: bỏ qua close lần đầu, yêu cầu hủy, tiếp tục event loop cho tới thread kết thúc/cleanup rồi mới thoát. Không terminate thread. App tắt quit-on-last-window-closed để đóng cửa sổ thư viện không làm thoát thú cưng/khay. Smoke test dùng settings và thư viện temp riêng.

Resize giữ anchor toàn cục chính xác qua nhiều lần bằng cách lưu mục tiêu tọa độ thực và làm tròn vị trí cửa sổ; nếu đi/kéo đã đổi vị trí thì lấy anchor mới. Clamp vào vùng làm việc có thể dịch điểm neo ở biên. Cùng canvas/anchor giữa các hoạt ảnh bảo đảm đổi state không dịch điểm tham chiếu. Kiểm tra pixel/geometry và sự kiện chuột Qt đã pass offscreen; cần người dùng xác nhận trải nghiệm desktop thực.

Native window mask được tính từ renderer để bỏ vùng chuột ngoài nhân vật; cần đánh giá độ mượt và chi phí trên Windows thật. Chưa có single-instance guard hoặc tự khởi động cùng Windows.

M3 nhóm lại cài đặt đã có, không tạo UI chức năng trùng. Animation timer dừng khi pause/hidden/system-suspended; watchdog khay 5 s chỉ bật khi ẩn. Không cho ẩn nếu không có khay; nếu mất khay thì hiện lại, giữ pause. Mở app mới không khôi phục cờ tạm. Menu, worker M2 và kéo thủ công tiếp tục hoạt động khi pause. Đổi luôn nổi lúc đang ẩn không tự hiện widget.

Theo dõi QScreen topology/geometry/availableGeometry/logicalDPI và QWindow.screenChanged; timer single-shot gộp thay đổi rồi reconcile. Không dùng DPR để nhân tọa độ. Mask/render cache vẫn theo canvas logical; mức sắc nét và mixed-DPI phải thử trên máy thật. Nếu work area nhỏ hơn canvas, fit để vẫn thao tác được.

Native Windows đăng ký WTS cho HWND khi hiện, hủy đăng ký khi đổi HWND/đóng. WM_POWERBROADCAST và WM_WTSSESSION_CHANGE giữ riêng cờ sleep và lock: wake không tự bỏ khóa; unlock không bỏ pause người dùng. Không dùng việc app mất focus như lock. Nếu native notification không khả dụng, long-gap guard vẫn tránh bù thời gian sau gián đoạn event loop; khả năng lock/resume và focus native chưa được nghiệm thu.

Sau khi đo baseline, M3.4 thêm render/mask cache một ảnh và key generation/state/frame/size/hướng. Tick chỉ yêu cầu update khi hình thay đổi; di chuyển vẫn theo behavior, paint không đọc đĩa. Thay bộ/đổi hướng/resize tự làm mất hiệu lực cache. Kết quả đo không chứng minh CPU luôn giảm theo tỷ lệ, nhưng số lần render dư và timer khi không cần đã được loại bỏ. Log và dữ liệu đo nằm ngoài thư viện petpack.

Đường dẫn local: settings theo AppConfigLocation; thư viện theo AppLocalDataLocation/library với pets/, .staging/ và .library.lock; logs/ cùng data root. Không có database hoặc kết nối dịch vụ. Bằng chứng ghi riêng trong docs/m*-validation.md. Chủ dự án đã chấp nhận M3.5 để sang M4; M3.3 và các trường hợp chưa thử vẫn giữ giới hạn lịch sử.

M4 đóng gói onedir CPython 3.11/PySide6 local, launcher C# GUI gọi pythonw isolated (-I, ._pth), đường dẫn app/plugin theo thư mục exe. Build không dùng mạng. Bộ chạy Windows x64 đi kèm runtime, mẫu, icon, license và checksum; yêu cầu .NET Framework 4.x của Windows cho launcher. Giữ identity Itachi/DesktopPet; ProfilePaths mặc định dùng đúng Qt AppData cũ, --profile-dir chỉ chọn profile riêng rõ ràng.

H1/0.4.1: frame cache và native mask được chuẩn bị trước khi yêu cầu repaint toàn rect; paintEvent chỉ vẽ pixmap đã chuẩn bị. Không đổi native mask trong lượt paint vì clip region đã được Qt tính từ mask cũ. Mask vẫn ảnh hưởng cả hình hiển thị và vùng nhận chuột, khác với alpha của PNG. Giữ tối ưu cache và các chức năng M3; kiểm tra Windows native bằng tools/check_native_render.py và checklist trong docs/render-regression-0.4.1.md. M5 tạm dừng đến khi chủ dự án thử xong.

backup.py chỉ xuất settings theo schema và petpack được quản lý dưới khóa thư viện; không lấy file tùy ý/log/khóa API. Restore xác minh schema/hash/giới hạn/PNG qua importer M2, staging rồi rename nguyên tử vào profile chưa tồn tại. Không có phục hồi ghi đè profile đang dùng. Backup là thao tác CLI riêng sau khi thoát app; không làm việc nặng trên event loop desktop đang chạy. portable_check và validate_portable chỉ dùng dữ liệu tạm. M4.2 startup/single-instance giữ SKIPPED; không tạo đăng ký Windows. Chi tiết và giới hạn nghiệm thu trong docs/m4-validation.md.
