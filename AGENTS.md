# Hướng dẫn phát triển

## Định hướng sản phẩm
- Ứng dụng phục vụ chủ dự án sử dụng cá nhân trên Windows.
- Ưu tiên offline, đơn giản, ổn định và dễ bảo trì.
- Không tự xây tài khoản, thanh toán, cửa hàng, backend dịch vụ
  hoặc Web Creator.
- Công cụ chuẩn bị tài nguyên ưu tiên chạy local.
- AI là tùy chọn; không gọi API trả phí mặc định.

## Nguyên tắc chung
- Giữ domain độc lập với PySide6.
- Đọc code hiện tại trước khi sửa; tận dụng chức năng đã có.
- Giữ thay đổi tập trung vào task được giao.
- Đọc README.md và docs/architecture.md khi thay đổi kiến trúc.
- Chỉ thêm dependency hoặc abstraction khi có nhu cầu thực tế.
- Không thực thi code từ gói thú cưng.
- Không ghi bí mật hoặc dữ liệu cá nhân vào code, log hay truy vấn.

## Phạm vi thực hiện
- TASKS.md là nguồn chính về mốc hiện tại, task, phụ thuộc và tiến độ.
- Được tự thực hiện các task đủ điều kiện trong mốc hiện tại.
- Không cần xin xác nhận giữa các task đã thuộc phạm vi.
- Dừng ở ranh giới mốc được TASKS.md chỉ định.
- Không tự triển khai backlog của mốc tiếp theo.
- Nếu bị chặn, ghi rõ nguyên nhân và tiếp tục task độc lập.
- Nếu lỗi mốc trước chặn công việc hiện tại, sửa tối thiểu cần thiết
  và bổ sung kiểm tra hồi quy.
- Hỏi khi thiếu quyết định sản phẩm ảnh hưởng đáng kể đến kết quả.

## Ràng buộc M1 và M2 cần giữ
- Tái sử dụng manifest v1, validator, importer, thư viện
  và AnimationPlayer hiện có.
- Đọc docs/petpack-format.md khi thay đổi định dạng hoặc xử lý gói.
- Giữ kiểm tra metadata và logic domain độc lập với PySide6.
- Giữ fallback cho hoạt ảnh thiếu và renderer code cuối cùng.
- Phát hoạt ảnh theo thời gian; không đọc ảnh từ đĩa trên mỗi frame.
- Giữ điểm neo ổn định khi đổi bộ, hành động hoặc kích thước.
- Giải phóng tài nguyên không còn dùng.
- Giữ kiểm tra đường dẫn, giới hạn archive, staging và rollback.
- Không ghi đè gói trùng ID ngoài chính sách đã chốt.
- Giữ tương thích settings cũ và hành vi --pet-dir.
- Dùng dữ liệu tạm cho kiểm thử; không làm thay đổi thư viện
  và settings thật của người dùng.
- Giữ widget và QPixmap ở GUI thread.
- Không đưa xử lý nặng vào GUI thread.

## Hướng dẫn khi thực hiện M3
- Kiểm kê menu, settings và hành vi hiện có trước khi bổ sung.
- Lấy quy tắc tạm dừng, ẩn/hiện và lưu cài đặt từ TASKS.md.
- Phân biệt trạng thái tạm thời và cài đặt lâu dài.
- Khi tiếp tục sau tạm dừng hoặc sleep/resume, tránh cộng dồn
  thời gian gây nhảy frame hoặc vị trí.
- Luôn có cách hiện lại hoặc đưa thú cưng về vùng nhìn thấy.
- Không tự giành focus trong quá trình di chuyển hoặc cập nhật.
- Kiểm tra biên theo vùng làm việc và tọa độ màn hình thực tế.
- Giữ đúng hệ tọa độ Qt khi xử lý DPI; tránh nhân tỷ lệ hai lần.
- Đo CPU/RAM trước khi kết luận cần tối ưu.
- Không xem việc RAM chưa giảm ngay là bằng chứng đủ về rò rỉ.
- Ghi riêng trường hợp nhiều màn hình, DPI hoặc sleep/resume
  chưa có điều kiện kiểm tra.

## Tài nguyên
- Kiểm tra tài nguyên có sẵn trong repository trước.
- Chỉ sử dụng tài nguyên có quyền sử dụng rõ ràng.
- Có thể tạo frame đơn giản bằng renderer hiện có để kiểm thử.
- Ghi rõ tài nguyên kiểm thử, không coi đó là nghiệm thu hình ảnh.
- Không thay tài nguyên cá nhân đang dùng bằng mẫu kiểm thử.

## Quy trình thực hiện task
- Đối chiếu TASKS.md với code trước khi bắt đầu.
- Chuyển task sang IN_PROGRESS khi thực hiện.
- Triển khai và chạy kiểm tra phù hợp với thay đổi.
- Chỉ đánh dấu DONE khi đạt tiêu chí nghiệm thu.
- Ghi bằng chứng ngắn: file liên quan, lệnh kiểm tra,
  kết quả và giới hạn chưa xác minh.
- Nếu chờ kiểm tra thủ công bắt buộc, ghi BLOCKED cùng phần
  đã hoàn thành và bước còn chờ; tiếp tục task độc lập.
- Không bỏ qua hoặc hạ tiêu chí để đánh dấu hoàn thành.
- Không xóa bằng chứng lịch sử; ghi bổ sung kết quả mới.
- Cập nhật tài liệu khi hành vi hoặc kiến trúc thực tế thay đổi.

## Kiểm tra
- Ưu tiên Python trong .venv của chính dự án.
- Đặt PYTHONPATH=src rồi chạy kiểm thử:
  python -m unittest discover -s tests -v
- Chạy Qt smoke test khi có môi trường phù hợp:
  python -m pet_app.main --smoke-test
- Bổ sung test có ý nghĩa cho hành vi vừa thay đổi.
- Giữ test domain và metadata chạy được không cần PySide6.
- Khi kết thúc mốc, chạy suite và smoke test phù hợp.
- Báo rõ test PASS, FAIL, SKIP và nguyên nhân.
- Smoke test/offscreen không thay thế kiểm tra trực tiếp Windows.
- Không khẳng định độ mượt, focus, click-through, DPI,
  nhiều màn hình hoặc hiệu năng dài hạn khi chưa kiểm tra.
- Không lặp cài dependency thất bại nếu điều kiện chưa thay đổi.

## Tra cứu API
- Khi cần tra API hiện hành, dùng Context7 nếu có.
- Resolve thư viện trước khi truy vấn tài liệu.
- Không quá ba lệnh Context7 cho mỗi câu hỏi cụ thể.
- Không gửi bí mật trong truy vấn.
- Nếu Context7 không khả dụng, dùng tài liệu chính thức.

## Báo cáo cuối phiên
- Nêu task đã hoàn thành, task còn lại và blocker.
- Tóm tắt thay đổi chính.
- Liệt kê kiểm tra thực sự đã chạy và kết quả.
- Nêu bước cần người dùng thử trên Windows.
- Với M3, ghi bằng chứng và checklist vào docs/m3-validation.md.
- Không tự đánh dấu buổi dùng thử của người dùng là PASS.