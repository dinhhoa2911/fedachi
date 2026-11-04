# Kiến trúc

Ứng dụng dùng cá nhân trên Windows, offline sau khi có tài nguyên. Chỉ sử dụng filesystem local và JSON; không cần database, dịch vụ backend, tài khoản, thanh toán, cửa hàng hoặc website. Giữ các chức năng M1. M2 bổ sung archive/importer/thư viện và giao diện tối thiểu; công cụ AI/local chuẩn bị tài nguyên là tùy chọn ở các mốc sau, không tự gọi API trả phí.

- `domain/behavior.py`: máy trạng thái, thời gian chờ và hướng đi; không import Qt.
- `desktop/window.py`: vòng lặp 30 FPS, tọa độ cửa sổ, kéo, menu, khay và mask nhận chuột.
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
- `settings.py`: JSON nguyên tử, cấu hình M1 và selected_pet_id; cài đặt cũ không có ID vẫn dùng mẫu.
- `main.py`: khởi tạo QApplication, đường dẫn cấu hình, chọn thư mục qua `--pet-dir` và smoke test không ghi đè cấu hình thật.

Dùng thời gian monotonic và giới hạn dt để tránh nhảy xa sau khi máy ngủ. Quyết định hành vi chạy local. Cửa sổ đi trên trục ngang tại độ cao hiện tại; người dùng kéo để đổi độ cao. Các màn hình được xử lý theo availableGeometry của màn hình chứa tâm cửa sổ.

Window khởi tạo player theo thứ tự: `--pet-dir` → ID thư viện đã lưu → mẫu. CLI không thay ID đã lưu; lựa chọn qua UI được lưu rõ ràng. Gói đã lưu mất/hỏng chuyển về mẫu; CLI không hợp lệ giữ fallback code của M1. Ảnh chỉ đọc khi load, không đọc trong paintEvent. Icon dùng preview đã cache, không khởi động timeline. Đóng app giải phóng cache.

M2 nhập qua worker: giữ khóa thư viện → dọn stage cũ → kiểm tra ZIP → extract có giới hạn → validator v1 → decode QImage → kiểm tra hủy → rename stage sang tên UUID trong pets. Chỉ commit khi mọi kiểm tra đạt; gói trùng ID không được ghi đè. Lỗi/hủy trước commit giữ thư viện cũ. List metadata/header không giải mã hoạt ảnh, staging không được liệt kê.

Kích hoạt qua worker chuẩn bị QImage, rồi GUI tạo QPixmap và đổi bộ nguyên tử. Nếu lỗi, giữ bộ/ID đang dùng. Thay thành công bỏ tham chiếu cache cũ, giữ kích thước và anchor, reset idle, lưu ID. Không dùng QPixmap trong worker (adopt có kiểm tra GUI thread).

Xóa phải xác nhận, mẫu được bảo vệ. Nếu đang dùng thì kích hoạt mẫu trước, đợi nhả cache rồi worker xóa. Root/UUID/reparse được kiểm tra trước mọi xóa đệ quy. Gói được chuyển vào staging trước khi dọn; lỗi rename giữ nguyên gói, lỗi dọn sau rename giữ dữ liệu cách ly và báo đúng kết quả. Khóa OS tự nhả khi tiến trình thoát; dọn stage không đụng stage đang dùng bởi tiến trình khác hoặc thư mục lạ.

Đóng app khi worker bận: bỏ qua close lần đầu, yêu cầu hủy, tiếp tục event loop cho tới thread kết thúc/cleanup rồi mới thoát. Không terminate thread. App tắt quit-on-last-window-closed để đóng cửa sổ thư viện không làm thoát thú cưng/khay. Smoke test dùng settings và thư viện temp riêng.

Resize giữ anchor toàn cục chính xác qua nhiều lần bằng cách lưu mục tiêu tọa độ thực và làm tròn vị trí cửa sổ; nếu đi/kéo đã đổi vị trí thì lấy anchor mới. Clamp vào vùng làm việc có thể dịch điểm neo ở biên. Cùng canvas/anchor giữa các hoạt ảnh bảo đảm đổi state không dịch điểm tham chiếu. Kiểm tra pixel/geometry và sự kiện chuột Qt đã pass offscreen; cần người dùng xác nhận trải nghiệm desktop thực.

Native window mask được tính từ renderer để bỏ vùng chuột ngoài nhân vật; cần đánh giá độ mượt và chi phí trên Windows thật. Chưa có single-instance guard hoặc tự khởi động cùng Windows.

Đường dẫn local: settings theo AppConfigLocation; thư viện theo AppLocalDataLocation/library với pets/, .staging/ và .library.lock. Không có database hoặc kết nối dịch vụ. Bằng chứng M1 và M2 được ghi riêng trong docs/m1-validation.md và docs/m2-validation.md; trải nghiệm Windows và đo tài nguyên dài hạn chưa được agent tự nghiệm thu.
