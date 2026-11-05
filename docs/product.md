# Sản phẩm và phạm vi

Ứng dụng dành cho chủ dự án sử dụng cá nhân trên Windows: có thú cưng nhỏ trên desktop trong khi làm việc. Ưu tiên offline, ít tài nguyên, dễ chạy và dễ bảo trì. Các chức năng M1 (PNG, hành vi, kéo thả, menu, khay, kích thước, luôn nổi và cài đặt) được giữ nguyên.

Nghiệm thu: nhìn thấy nhân vật trên nền trong suốt; kéo được; chọn đứng/đi/ngủ; tự đổi hành động; thoát được qua nhân vật và khay; khởi động lại giữ vị trí/kích thước/luôn nổi. Tự chuyển động không được chiếm focus bàn phím. Cần thử thực tế nhiều màn hình và DPI.

Phạm vi M2: nhập ZIP `.petpack` an toàn, lưu thư viện trong dữ liệu người dùng, hiển thị preview/tên, chọn thú cưng, nhớ lựa chọn và xóa có xác nhận. Không ghi đè ID đã có. Nhập lỗi giữ nguyên thư viện; gói mất/hỏng khi khởi động fallback về mẫu. Thư mục `--pet-dir` chỉ ưu tiên trong phiên hiện tại. Mẫu đi kèm luôn có sẵn và không được xóa.

M3 bổ sung cài đặt hằng ngày, pause/ẩn tạm thời, phục hồi vị trí theo work area, thời gian sau sleep/lock và log có giới hạn. Lưu chế độ tự động cùng cài đặt lâu dài; khởi động luôn hiện và không pause. Khi chưa có khay không được ẩn; nếu mất khay khi đang ẩn phải hiện lại. Phần kiểm tra Windows thực và buổi dùng thử cần chủ dự án xác nhận.

Chủ dự án đã chấp nhận M3 để chuyển M4; các trường hợp Windows chưa thử vẫn giữ riêng trong checklist. M4 có bản portable thư mục 0.4.0, sao lưu local và khôi phục vào profile mới. Giữ AppData/settings/thư viện hiện có, không tự bật startup. Bản đóng gói còn chờ nghiệm thu máy sạch và dùng trực tiếp theo docs/m4-validation.md.

Không xây tài khoản, thanh toán, cửa hàng, backend dịch vụ hoặc website. Công cụ chuẩn bị tài nguyên local M5 chưa triển khai. AI là tùy chọn, không tự gọi API trả phí. Phiên hiện tại dừng trước M5.
