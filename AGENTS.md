# Hướng dẫn phát triển

## Nguyên tắc chung
- MVP ưu tiên Windows và hoạt động offline.
- Không gọi API trả phí mặc định.
- Giữ domain độc lập với PySide6.
- Giữ thay đổi tập trung vào phạm vi được giao.
- Đọc code hiện tại trước khi sửa; tận dụng phần đã có.
- Đọc README.md và docs/architecture.md khi thay đổi kiến trúc.
- Không thực thi code từ gói thú cưng.

## Phạm vi hiện tại: M2 — Nhập và quản lý .petpack
- TASKS.md là nguồn chính về task, phụ thuộc và tiến độ.
- Được tự thực hiện các task M2 đủ điều kiện phụ thuộc.
- Không cần xin xác nhận giữa các task trong M2.
- Dừng sau khi hoàn thành M2 hoặc không còn task nào có thể tiếp tục.
- M3–M6 là backlog, chưa triển khai.

## Ràng buộc M1 cần giữ khi thực hiện M2
- Đọc docs/petpack-format.md trước khi thiết kế manifest và bộ đọc metadata.
- Chốt manifest phiên bản đầu và cập nhật tài liệu theo triển khai thực tế.
- Hỗ trợ chuỗi PNG trong suốt cho idle, walk và sleep.
- Quy định fallback rõ ràng cho trạng thái thiếu hoạt ảnh, gồm trạng thái kéo.
- Giữ bộ đọc và kiểm tra metadata độc lập với PySide6.
- Nâng cấp animation_player.py để phát frame theo thời gian đã trôi qua.
- Đồng bộ hoạt ảnh với trạng thái và hướng đi của behavior engine.
- Giữ điểm neo ổn định khi đổi hoạt ảnh hoặc kích thước.
- Tránh đọc ảnh từ đĩa trên mỗi frame.
- Giải phóng tài nguyên không còn dùng khi đổi bộ hoạt ảnh.
- Giữ renderer vẽ bằng code làm fallback khi chưa có tài nguyên hợp lệ.
- M1 đọc tài nguyên từ thư mục local; importer ZIP .petpack thuộc M2.

## Tài nguyên mẫu
- Kiểm tra tài nguyên có sẵn trong repository trước.
- Chỉ sử dụng tài nguyên có quyền sử dụng rõ ràng.
- Có thể tạo frame PNG đơn giản bằng renderer hiện tại để kiểm thử.
- Ghi rõ tài nguyên tạm được tạo bằng code; không coi đó là hoàn tất
  chất lượng hình ảnh của sản phẩm.
- Nếu thiếu tài nguyên cần người dùng cung cấp, ghi task bị chặn
  và tiếp tục các task độc lập.

## Quy trình thực hiện task
- Đối chiếu TASKS.md với code trước khi bắt đầu.
- Chuyển task sang IN_PROGRESS khi thực hiện.
- Triển khai và chạy kiểm tra phù hợp trước khi chuyển task tiếp theo.
- Chỉ đánh dấu DONE khi đạt tiêu chí nghiệm thu.
- Ghi bằng chứng ngắn vào TASKS.md: file liên quan, lệnh kiểm tra,
  kết quả và giới hạn chưa xác minh.
- Nếu bị chặn, ghi BLOCKED cùng nguyên nhân.
- Không bỏ qua hoặc tự hạ tiêu chí nghiệm thu để đánh dấu hoàn thành.
- Tự quyết định chi tiết kỹ thuật phù hợp kiến trúc hiện tại.
- Hỏi khi thiếu quyết định sản phẩm ảnh hưởng đáng kể đến kết quả.

## Kiểm tra
- Đặt PYTHONPATH=src rồi chạy:
  python -m unittest discover -s tests -v
- Sau khi cài PySide6, đặt PYTHONPATH=src rồi chạy:
  python -m pet_app.main --smoke-test
- Bổ sung kiểm thử cho metadata, thứ tự frame, thời gian phát,
  phát lặp và fallback khi phù hợp.
- Giữ kiểm thử domain và metadata chạy được không cần PySide6.
- Smoke test không thay thế kiểm tra trực quan trên Windows.
- Không khẳng định hoạt ảnh mượt, điểm neo đúng hoặc tương tác
  desktop đạt nếu chưa thực sự kiểm tra.
- Nếu không chạy được kiểm tra, báo rõ lý do và bước cần người dùng thử.

## Tra cứu API
- Khi cần tra API hiện hành, dùng Context7 nếu có.
- Chạy library trước docs; không quá ba lệnh mỗi câu hỏi.
- Không gửi bí mật trong truy vấn.
- Nếu Context7 không khả dụng, dùng tài liệu chính thức và báo rõ.

## Báo cáo cuối phiên
- Nêu các task thuộc mốc hiện tại đã hoàn thành và task còn lại.
- Tóm tắt thay đổi chính.
- Liệt kê kiểm tra thực sự đã chạy và kết quả.
- Nêu các giới hạn và bước cần thử thủ công trên Windows.
- Cập nhật tài liệu kiến trúc và cách chạy nếu có thay đổi.
## Định hướng sản phẩm
- Ứng dụng phục vụ chủ dự án sử dụng cá nhân trên Windows.
- Ưu tiên offline, đơn giản và dễ bảo trì.
- Phạm vi thực hiện hiện tại lấy từ TASKS.md.
- Không tự xây tài khoản, thanh toán, cửa hàng, backend dịch vụ
  hoặc Web Creator.
- Công cụ chuẩn bị tài nguyên ưu tiên chạy local.
- Tạo thú cưng bằng AI là tùy chọn; không đồng nghĩa với việc
  được tự gọi API trả phí.
- Giữ các kiểm tra gói, đường dẫn và dữ liệu dù chỉ dùng cá nhân.
