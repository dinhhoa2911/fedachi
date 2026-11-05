# Roadmap Hamster Companion — H1–H5

## Phạm vi được phép

- Nhánh: `hamster-companion`, nền M4 0.4.1 / `9deebab`.
- Đã được yêu cầu: tạo nhánh, tách phạm vi sản phẩm và roadmap.
- Mốc triển khai được chỉ định: **chưa có**. Không tự bắt đầu H1–H5.
- M5–M6 roadmap chính tạm dừng. Giữ các mục nghiệm thu M4/bản vá chưa thử.
- Đọc ../AGENTS.md, ../docs/hamster-product.md và ../docs/petpack-format.md
  trước khi sửa hợp đồng gói. Dùng thư viện/profile tạm khi test.
- H1–H5 trong file này là hamster, khác mục H1 hồi quy vùng vẽ trong TASKS.md.
- Chuyển IN_PROGRESS trước task; ghi file/lệnh/kết quả/giới hạn sau từng task.
  DONE chỉ khi đạt nghiệm thu; chờ tài nguyên hoặc thử Windows thì BLOCKED,
  tiếp tục task độc lập trong mốc đã được chỉ định. Không tự chuyển mốc.

## H1 — Nền tảng hành động hamster

Trạng thái: TODO. Phụ thuộc: chủ dự án chỉ định triển khai H1.

| Task | Phụ thuộc | Công việc và nghiệm thu | Trạng thái |
| --- | --- | --- | --- |
| H1.1 | Không | Kiểm kê renderer, state/timeline, manifest và UI. Ghi chính sách ngắt khi kéo/pause/ẩn và fallback; đối chiếu v1 chỉ nhận bốn tên hiện có. | TODO |
| H1.2 | H1.1 | Chốt đăng ký/capability hành động và hợp đồng metadata tối thiểu. Không tự tăng format_version; nếu cần mở rộng phải ghi lý do, tương thích và migration. Gói cũ vẫn đọc được. | TODO |
| H1.3 | H1.2 | Phát thủ công một hành động mới từ tài nguyên thử, kết thúc về idle; thiếu hoạt ảnh fallback. Menu không xuất hiện sai ở pet khác. | TODO |
| H1.4 | H1.3 | Kiểm tra timeline, alpha/mask native, ngắt hành động và gói cũ; cập nhật bằng chứng/checklist Windows. | TODO |

Bằng chứng: chỉ kiểm kê sơ bộ trong hamster-product.md; chưa triển khai task.

## H2 — Bộ hoạt ảnh Itachi

Trạng thái: TODO. Phụ thuộc: H1.

| Task | Phụ thuộc | Công việc và nghiệm thu | Trạng thái |
| --- | --- | --- | --- |
| H2.1 | H1 | Kiểm kê tài nguyên/quyền sử dụng, chốt ngoại hình từ ảnh tham chiếu được cung cấp. Không gọi API trả phí mặc định. | TODO |
| H2.2 | H2.1 | Chuẩn bị Wheel Run, Drink Break, Nap Time, Pancake Pose, Tiny Kiss và Desk Supervisor; giữ bản gốc, đạo cụ nằm trong canvas. | TODO |
| H2.3 | H2.2 | Kiểm tra alpha từng PNG, canvas/anchor, FPS, vòng lặp và biên khi đổi hướng/kích thước; không sửa ảnh để che lỗi render. | TODO |
| H2.4 | H2.3 | Đóng gói theo hợp đồng H1, validate/import trong profile tạm; sáu hành động phát đúng, chờ duyệt hình Windows nếu cần. | TODO |

Bằng chứng: chưa có. Gói Itachi hiện tại không tự tính là H2 hoàn tất.

## H3 — Hành vi tự động

Trạng thái: TODO. Phụ thuộc: H1 và H2.

| Task | Phụ thuộc | Công việc và nghiệm thu | Trạng thái |
| --- | --- | --- | --- |
| H3.1 | H1, H2 | Chốt thời lượng/trọng số/cooldown, chống lặp và ưu tiên thủ công; phân biệt đi ngang và chạy bánh xe tại chỗ. | TODO |
| H3.2 | H3.1 | Lịch hành động độc lập Qt, dùng clock/RNG kiểm thử được; không cắt ngang ngoài quy tắc. | TODO |
| H3.3 | H3.2 | Menu bật/tắt tự động, pause/ẩn/kéo/đổi pet và khôi phục chế độ; giữ settings cũ. | TODO |
| H3.4 | H3.3 | Test lịch bằng thời gian giả, tương thích nhân vật khác và thử native; ghi bằng chứng. | TODO |

Bằng chứng: chưa có.

## H4 — Keyboard Buddy

Trạng thái: TODO. Phụ thuộc: H3.

| Task | Phụ thuộc | Công việc và nghiệm thu | Trạng thái |
| --- | --- | --- | --- |
| H4.1 | H3 | Chốt contract typing_started/active/stopped, debounce/rate limit, timeout nghỉ, ưu tiên manual và giới hạn tốc độ. Test nguồn giả trước. | TODO |
| H4.2 | H4.1 | Nguồn hoạt động Windows chỉ phát nhịp/thời điểm, không lưu phím/văn bản, không chặn phím/focus; giải phóng hook khi tắt/thoát. | TODO |
| H4.3 | H4.1 | Hoạt ảnh phản ứng chân trước và idle hỗ trợ nhịp liên tục, không restart mỗi phím; fallback rõ khi thiếu tài nguyên. | TODO |
| H4.4 | H4.2, H4.3 | Bật/tắt (mặc định tắt), đứng tại chỗ, trả chế độ trước đó; pause/ẩn/lock/sleep/kéo bỏ nhịp cũ, resume không replay. | TODO |
| H4.5 | H4.4 | Gõ ở ứng dụng khác trên Windows, kiểm tra không cản phím, không mất focus; kiểm tra log/backup không có nội dung gõ. | TODO |

Bằng chứng: chưa có. Chưa cài hoặc chạy hook bàn phím ở bước tạo nhánh.

## H5 — Tích hợp và bản chạy riêng

Trạng thái: TODO. Phụ thuộc: H1–H4.

| Task | Phụ thuộc | Công việc và nghiệm thu | Trạng thái |
| --- | --- | --- | --- |
| H5.1 | H4 | Kiểm tra xung đột chế độ, đổi pet, worker, pause/ẩn/lock và thoát; hồi quy tính năng M2–M4 và native repaint/click-through. | TODO |
| H5.2 | H5.1 | Đo CPU/RAM khi nghỉ/gõ liên tục/đổi bộ, kiểm tra lifecycle hook; ghi điều kiện và số đo thật. | TODO |
| H5.3 | H5.2 | Build portable riêng với phiên bản/tên thư mục rõ, kiểm tra không phụ thuộc Python host, dùng profile tạm và bảo toàn dữ liệu cũ. | TODO |
| H5.4 | H5.3 | Bàn giao checklist dùng Windows, backup/rollback về M4; profile riêng nếu dữ liệu mới không tương thích. Chờ chủ dự án nghiệm thu hằng ngày. | TODO |

Bằng chứng: chưa có. Không tự phát hành hoặc bật startup.
