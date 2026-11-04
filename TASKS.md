# Kế hoạch phát triển Desktop Pet — Sử dụng cá nhân

## Mục tiêu
- Xây ứng dụng thú cưng desktop để chủ dự án tự sử dụng trên Windows.
- Thú cưng đã có tài nguyên phải hoạt động offline.
- Hỗ trợ nhập, chọn, xóa và tự chuẩn bị gói thú cưng.
- Ưu tiên dễ chạy, ổn định, ít tiêu tốn tài nguyên và dễ bảo trì.
- Cá nhân hóa bằng AI là phần tùy chọn sau khi desktop hoàn thiện.
- Không cần tài khoản, thanh toán, cửa hàng, backend dịch vụ
  hoặc website tạo thú cưng.

## Phạm vi hiện tại
- Mốc đang triển khai: M2 — Nhập và quản lý .petpack.
- M1 đã hoàn thành theo bằng chứng tự động được ghi bên dưới.
- Kiểm tra Windows trực quan còn lại được theo dõi trong
  docs/m1-validation.md; không tự đánh dấu đã kiểm tra.
- Được tự thực hiện các task M2 theo thứ tự phụ thuộc.
- Tái sử dụng manifest v1, validator và AnimationPlayer của M1.
- Nếu phát hiện lỗi M1 chặn M2, sửa trong phạm vi cần thiết
  và bổ sung kiểm tra hồi quy.
- Dừng sau khi hoàn thành và kiểm tra M2.
- M3–M6 là backlog, chưa triển khai.
- Không gọi API trả phí trong M2.

## Quy ước trạng thái
- TODO: chưa thực hiện.
- IN_PROGRESS: đang thực hiện.
- BLOCKED: không thể tiếp tục; phải ghi nguyên nhân.
- DONE: đáp ứng tiêu chí và có bằng chứng kiểm tra.
- SKIPPED: chủ dự án quyết định bỏ qua; phải ghi lý do.

## Quy tắc thực hiện
- Đọc AGENTS.md và đối chiếu code hiện tại trước khi triển khai.
- Không viết lại chức năng đã có và hoạt động đúng.
- Giữ domain độc lập với PySide6.
- Chỉ thêm module và dependency khi có nhu cầu thực tế.
- Cập nhật trạng thái, bằng chứng và giới hạn sau từng task.
- Không tự chuyển sang mốc tiếp theo ngoài phạm vi hiện tại.
- Kiểm tra tự động không thay thế nghiệm thu trực quan Windows.
- Không ghi mật khẩu, API key hoặc dữ liệu nhạy cảm vào repository.
- Không thực thi code từ gói thú cưng.
- Các task tương lai chưa có kết quả được mặc định là TODO.

## M1 — Phát hoạt ảnh từ tài nguyên thật

### M1.1 — Chốt manifest phiên bản đầu
- Trạng thái: DONE
- Phụ thuộc: không.
- Công việc:
  - Đọc docs/petpack-format.md hiện tại.
  - Chốt metadata, thông số hoạt ảnh và giá trị hợp lệ.
  - Quy định trường bắt buộc và fallback.
- Nghiệm thu:
  - Manifest mẫu nhất quán với tài liệu.
  - Có quy định cho idle, walk, sleep và drag.
- Bằng chứng:
  - docs/petpack-format.md.
  - src/pet_app/assets/sample-cat/manifest.json.
  - json.loads và assertions PASS: đủ ba trạng thái mẫu,
    cùng canvas và anchor.
- Ghi chú:
  - idle bắt buộc; walk/sleep/drag thiếu dùng idle.
  - Renderer code là fallback cuối.
  - Manifest v1 thay thế hợp đồng dự kiến cũ.

### M1.2 — Chuẩn bị thú cưng mẫu
- Trạng thái: DONE
- Phụ thuộc: M1.1.
- Công việc:
  - Chuẩn bị PNG trong suốt cho idle, walk, sleep.
  - Tạo manifest và ghi nguồn tài nguyên.
- Nghiệm thu:
  - Đủ tài nguyên kiểm thử.
  - Canvas và điểm neo nhất quán.
- Bằng chứng:
  - tools/generate_sample_pet.py tạo 36 PNG và preview.
  - Pillow giải mã toàn bộ PASS.
  - RGBA 180×180, alpha 0–255, đáy hình y=154.
  - Các hành động có nhiều frame khác nhau.
- Ghi chú:
  - Tài nguyên tạo bằng code.
  - CC0-1.0 theo SOURCE.md của bộ mẫu.
  - Chất lượng tạm, chưa nghiệm thu hình ảnh cuối cùng.

### M1.3 — Viết bộ đọc metadata
- Trạng thái: DONE
- Phụ thuộc: M1.1.
- Công việc:
  - Đọc và kiểm tra manifest độc lập với PySide6.
  - Kiểm tra trường, kiểu và phiên bản.
- Nghiệm thu:
  - Đọc được manifest hợp lệ.
  - Từ chối dữ liệu lỗi với thông báo rõ.
- Bằng chứng:
  - packages/manifest.py và tests/test_manifest.py.
  - Tại thời điểm thực hiện: 17 test, 16 PASS, 1 SKIP symlink.
  - Kiểm tra trường, kiểu, phiên bản, thứ tự, fallback,
    header/alpha/kích thước PNG, đường dẫn và giới hạn.
- Ghi chú:
  - Kiểm tra header không thay thế giải mã ảnh.
  - Kiểm tra symlink thực cần môi trường cho phép.

### M1.4 — Bộ phát PNG theo thời gian
- Trạng thái: DONE
- Phụ thuộc: M1.2, M1.3.
- Công việc:
  - Timeline độc lập Qt.
  - Nạp PNG một lần, giới hạn cache.
  - Thay bộ, giải phóng bộ cũ và fallback renderer code.
- Nghiệm thu:
  - Đúng thứ tự, FPS, loop/non-loop và fallback.
  - Bộ lỗi giữ bộ hợp lệ.
  - Không đọc đĩa khi phát.
- Bằng chứng:
  - domain/animation.py.
  - desktop/animation_player.py.
  - desktop/code_renderer.py.
  - Năm test Qt PASS với PySide6 6.12.0.
  - Suite cuối M1: 34 test, 33 PASS, 1 SKIP symlink.
  - Compileall PASS.
- Ghi chú:
  - Blocker thiếu Qt trước đây đã được gỡ.
  - Test offscreen chưa xác nhận trải nghiệm Windows trực tiếp.
  - Chi tiết trong docs/m1-validation.md.

### M1.5 — Tích hợp trạng thái, hướng và điểm neo
- Trạng thái: DONE
- Phụ thuộc: M1.4.
- Công việc:
  - Nạp thư mục local qua CLI.
  - Đồng bộ behavior, kéo, lật và anchor.
- Nghiệm thu:
  - Kiểm tra tích hợp Qt và smoke test mẫu/fallback.
- Bằng chứng:
  - desktop/window.py sử dụng AnimationPlayer.
  - main.py hỗ trợ --pet-dir.
  - Sáu test test_window_qt.py PASS.
  - Suite cuối: 34 test, 33 PASS, 1 SKIP symlink.
  - Ba smoke case đều exit 0.
- Ghi chú:
  - Đã sửa sai số anchor tích lũy khi resize.
  - Focus, click-through và nhiều màn hình cần thử trên Windows thật.

### M1.6 — Đối chiếu và kiểm tra cuối M1
- Trạng thái: DONE
- Phụ thuộc: M1.5.
- Công việc:
  - Cập nhật tài liệu, bằng chứng và checklist Windows.
- Nghiệm thu:
  - Trạng thái phản ánh kiểm tra thực tế.
- Bằng chứng:
  - Đã cập nhật README, architecture, folder-structure
    và docs/m1-validation.md.
  - Kiểm tra link local PASS.
  - Suite: 34 test, 33 PASS, 1 SKIP symlink.
  - Ba smoke subprocess exit 0; compileall PASS.
- Ghi chú:
  - Còn kiểm tra thủ công: độ mượt, anchor, focus/click-through,
    CPU/RAM dài hạn, nhiều màn hình và DPI.
  - Chưa có kết quả GitHub CI.
  - Bằng chứng này là lịch sử M1; các mốc sau ghi kết quả riêng.

## M2 — Nhập và quản lý .petpack

### M2.1 — Chốt định dạng gói và nơi lưu
- Trạng thái: DONE
- Phụ thuộc: M1.6.
- Công việc:
  - Chốt .petpack là ZIP có manifest.json tại thư mục gốc.
  - Tái sử dụng manifest v1.
  - Quy định giới hạn cụ thể về dung lượng, số file,
    số frame và kích thước ảnh.
  - Lưu thư viện trong thư mục dữ liệu người dùng.
  - Từ chối gói trùng pet ID; chưa hỗ trợ ghi đè.
  - Tạo gói mẫu từ tài nguyên M1.
- Nghiệm thu:
  - Tài liệu và gói mẫu nhất quán.
  - Giới hạn và chính sách trùng ID được ghi rõ.
- Bằng chứng: cập nhật docs/product.md, architecture.md, petpack-format.md và phạm vi AGENTS.md theo dùng cá nhân. tools/build_sample_petpack.py tạo samples/sample-cat.petpack và mochi-demo.petpack; zipfile.testzip PASS, mỗi gói 38 file, manifest ở gốc. Tài liệu chốt giới hạn, AppLocalDataLocation, UUID nội bộ và trùng ID case-insensitive.

### M2.2 — Kiểm tra và giải nén archive
- Trạng thái: DONE
- Phụ thuộc: M2.1.
- Công việc:
  - Tách xử lý archive khỏi widget.
  - Từ chối đường dẫn tuyệt đối, thoát thư mục và symlink.
  - Kiểm tra tên trùng và xung đột tên trên Windows.
  - Kiểm soát dung lượng thực đọc khi giải nén.
  - Từ chối archive mã hóa hoặc kiểu nén không hỗ trợ.
  - Giải nén vào staging và dọn khi thất bại.
- Nghiệm thu:
  - Nhận gói hợp lệ, từ chối gói lỗi hoặc vượt giới hạn.
  - Không ghi file ngoài staging.
  - Có unit test cho các trường hợp chính.
- Bằng chứng: packages/archive.py; `PYTHONPATH=src .venv/Scripts/python.exe -m unittest discover -s tests -p test_archive.py -q`: 7 test PASS (nhiều subtest path/case/NFC/device, symlink/FIFO, mã hóa/nén, giới hạn, hủy, dữ liệu thực và dọn stage). Test raw backslash được dựng đúng header ZIP trên Windows.

### M2.3 — Importer có rollback
- Trạng thái: DONE
- Phụ thuộc: M2.2.
- Công việc:
  - Tái sử dụng validator M1.
  - Giải mã ảnh đầy đủ để phát hiện ảnh hỏng.
  - Không tạo QPixmap trong worker thread.
  - Chỉ đưa gói vào thư viện sau khi kiểm tra thành công.
  - Dùng tên thư mục nội bộ an toàn.
  - Giữ nguyên thư viện khi nhập lỗi.
  - Dọn staging còn sót của ứng dụng.
- Nghiệm thu:
  - Nhập được gói mẫu.
  - Từ chối gói thiếu frame, PNG hỏng, manifest lỗi và ID trùng.
  - Lỗi giữa chừng không tạo gói dang dở trong thư viện.
- Bằng chứng: library.py, images.py; test_importer.py: 6 PASS, gồm commit, ID trùng/case/mẫu, thiếu frame/manifest/PNG dư, decoder lỗi, lỗi rename, hủy trước commit, dọn stage và lock. QImage giải mã thật nhận PNG hợp lệ/từ chối payload hỏng. Sửa lỗi QFile còn mở trên Windows gây WinError 32 khi rollback bằng đóng device trước khi ném lỗi; chạy lại PASS, không còn stage dang dở.

### M2.4 — Quản lý thư viện
- Trạng thái: DONE
- Phụ thuộc: M2.3.
- Công việc:
  - Liệt kê và tra cứu gói theo ID.
  - Cung cấp tên, phiên bản và preview.
  - Phân biệt mẫu đi kèm app và gói tự nhập.
  - Bỏ qua staging khi liệt kê.
  - Xử lý gói mất/hỏng mà không làm sập thư viện.
  - Chưa thêm database nếu chưa cần.
- Nghiệm thu:
  - Danh sách đúng sau khi nhập và khởi động lại.
  - Gói hỏng không ảnh hưởng gói hợp lệ.
  - Không giải mã toàn bộ hoạt ảnh chỉ để mở danh sách.
- Bằng chứng: Library.list_entries/get, PetEntry; test_library.py: 3 PASS. Nhập rồi tạo lại Library giữ danh sách/ID/version/preview đúng; gói hỏng và staging không che gói tốt; listing không cần Qt và không decode payload frame.

### M2.5 — Giao diện nhập và chọn
- Trạng thái: DONE
- Phụ thuộc: M2.4.
- Công việc:
  - Thêm menu nhập .petpack.
  - Tạo cửa sổ thư viện tối thiểu.
  - Hiển thị preview, tên và nút kích hoạt.
  - Hiển thị tiến độ và lỗi rõ ràng.
  - Chạy xử lý nặng ngoài GUI thread.
  - Chặn thao tác nhập chồng nhau.
  - Xử lý thoát ứng dụng khi đang nhập.
- Nghiệm thu:
  - Nhập và chọn thú cưng được bằng giao diện.
  - Hủy chọn file không thay đổi dữ liệu.
  - Giao diện không bị đứng.
  - Thoát app không gây ghi thư viện dang dở.
- Bằng chứng: desktop/library_dialog.py + jobs.py và menu trong window.py; 4 test_library_dialog_qt.py PASS. Hủy picker không đổi dữ liệu; nhập/ID trùng hiển thị đúng; chặn nhập chồng; GUI heartbeat còn chạy khi worker bận, callback về GUI thread; close app hủy import đang validate và đợi stage được dọn. Kích hoạt player/lưu ID được nối ở M2.6.

### M2.6 — Kích hoạt và lưu lựa chọn
- Trạng thái: DONE
- Phụ thuộc: M2.5.
- Công việc:
  - Kích hoạt gói bằng AnimationPlayer hiện có.
  - Chỉ đổi bộ sau khi nạp thành công.
  - Giải phóng tài nguyên bộ cũ.
  - Lưu ID thú cưng vào settings, tương thích settings cũ.
  - Khôi phục lựa chọn khi mở lại.
  - Fallback về mẫu nếu gói mất hoặc hỏng.
  - Giữ anchor và kích thước theo M1.
  - --pet-dir ưu tiên trong phiên hiện tại,
    không ghi đè lựa chọn thư viện đã lưu.
- Nghiệm thu:
  - Chuyển gói không cần khởi động lại.
  - Mở lại giữ lựa chọn hợp lệ.
  - Nạp lỗi giữ bộ cũ.
  - Có test settings cũ, CLI và fallback.
- Bằng chứng: settings.selected_pet_id tương thích cũ; prepare_pet và AnimationPlayer.adopt tách QImage worker và QPixmap GUI, giữ bộ cũ khi lỗi. test_activation_qt.py: 5 PASS tại thời điểm hoàn thành task: đổi/lưu/mở lại/nhả cache, PNG hỏng/khởi động fallback, settings cũ/CLI/mất ID, đổi anchor khác nhau giữ tọa độ và cấm adopt pixmap từ worker. Main dùng AppLocalDataLocation; smoke dùng thư viện temp riêng.

### M2.7 — Xóa gói
- Trạng thái: DONE
- Phụ thuộc: M2.6.
- Công việc:
  - Thêm thao tác xóa có xác nhận.
  - Không cho xóa mẫu đi kèm app.
  - Chuyển sang mẫu trước khi xóa thú cưng đang dùng.
  - Giải phóng tài nguyên trước khi xóa file.
  - Chỉ xóa trong thư viện do ứng dụng quản lý.
  - Cập nhật settings và giao diện theo kết quả thực tế.
- Nghiệm thu:
  - Xóa được gói đang dùng và không đang dùng.
  - Hủy xác nhận không thay đổi dữ liệu.
  - Xóa thất bại không làm app mất khả năng hoạt động.
- Bằng chứng: Library.delete kiểm tra root/UUID/reparse trước khi rename gói vào staging và dọn; window xác nhận, chuyển mẫu/nhả cache trước khi xóa gói đang dùng. test_delete.py: 4 PASS (bảo vệ mẫu/outside, rename lỗi, cleanup lỗi cách ly rồi dọn lại, từ chối reparse); 2 test xóa GUI trong test_activation_qt.py PASS (active/inactive, hủy, lỗi vẫn chạy). Settings/UI cập nhật theo commit thực tế; CLI không ghi đè lựa chọn khác đã lưu.

### M2.8 — Kiểm tra và bàn giao M2
- Trạng thái: DONE
- Phụ thuộc: M2.7.
- Công việc:
  - Chạy unit, Qt integration và smoke test phù hợp.
  - Kiểm tra nhập → chọn → mở lại → xóa.
  - Kiểm tra lỗi archive, ảnh, ID trùng và rollback.
  - Kiểm tra settings cũ, --pet-dir và fallback.
  - Cập nhật tài liệu và docs/m2-validation.md.
- Nghiệm thu:
  - Không còn lỗi chặn luồng chính.
  - Ghi riêng test SKIP và kiểm tra Windows chưa thực hiện.
  - Dừng trước M3.
- Bằng chứng: suite cuối trên .venv/PySide6 6.12.0: 70 test, 69 PASS, 1 SKIP symlink (27,746 s); compileall PASS. Ba smoke subprocess mặc định/CLI mẫu/CLI lỗi exit 0. Luồng GUI nhập → chọn → mở lại → xóa, archive lỗi/CRC/DEFLATE/PNG/ID/rollback/cancel/close, settings/CLI/fallback có kiểm tra. Module library/metadata chạy trên Python không Qt PASS; link local PASS; đã xem render docs/images/m2-library.png với Segoe UI local. README/product/architecture/folder-structure/petpack-format và docs/m2-validation.md cập nhật.
- Ghi chú: không tự xác nhận Windows trực quan, focus/click-through/multi-monitor/DPI hoặc hiệu năng dài hạn. Khóa ghi OS đã có test thực; lỗi xóa file bị chương trình khác giữ được mô phỏng, junction filesystem thực cần kiểm tra riêng. Checklist trong docs/m2-validation.md; chưa chạy GitHub CI. Dừng sau M2, M3–M6 giữ TODO.

## M3 — Hoàn thiện trải nghiệm sử dụng cá nhân

### M3.1 — Cài đặt sử dụng hằng ngày
- Trạng thái: TODO
- Phụ thuộc: M2.8.
- Công việc:
  - Tập hợp cài đặt kích thước, luôn nổi và hành vi tự động.
  - Thêm tạm dừng/tiếp tục và ẩn/hiện từ khay hệ thống.
  - Thêm đưa thú cưng về vùng nhìn thấy.
  - Lưu cài đặt và khôi phục khi mở lại.
- Nghiệm thu:
  - Thao tác được từ giao diện và giữ đúng sau khi khởi động lại.
- Bằng chứng: chưa có.

### M3.2 — Biên màn hình và DPI
- Trạng thái: TODO
- Phụ thuộc: M3.1.
- Công việc:
  - Dùng vùng làm việc để tránh taskbar.
  - Xử lý tọa độ âm và nhiều màn hình.
  - Đưa thú cưng về vùng hợp lệ khi rút màn hình.
  - Kiểm tra thay đổi DPI và độ phân giải.
- Nghiệm thu:
  - Thú cưng không bị mắc ngoài vùng có thể thao tác.
  - Trường hợp chưa có thiết bị thử được ghi rõ.
- Bằng chứng: chưa có.

### M3.3 — Focus, chuột và sleep/resume
- Trạng thái: TODO
- Phụ thuộc: M3.2.
- Công việc:
  - Kiểm tra không tự giành focus khi người dùng đang gõ.
  - Kiểm tra vùng trong suốt và kéo thả.
  - Xử lý thời gian sau sleep/resume để tránh nhảy vị trí.
  - Xác định hành vi khi khóa và mở khóa Windows.
- Nghiệm thu:
  - Có kết quả kiểm tra trực tiếp trên Windows.
  - Không làm gián đoạn thao tác thông thường.
- Bằng chứng: chưa có.

### M3.4 — Tối ưu tài nguyên và log
- Trạng thái: TODO
- Phụ thuộc: M3.3.
- Công việc:
  - Đo CPU/RAM khi idle, walk, đổi gói và chạy dài.
  - Kiểm tra bộ nhớ không tăng liên tục sau nhiều lần đổi gói.
  - Giảm cập nhật không cần thiết khi tạm dừng hoặc ẩn.
  - Thêm log lỗi có giới hạn dung lượng.
  - Ghi số liệu, điều kiện đo và các điều chỉnh.
- Nghiệm thu:
  - Có số liệu đo thực tế.
  - Không còn rò rỉ hoặc mức sử dụng bất thường đã xác định.
  - Log không tăng vô hạn.
- Bằng chứng: chưa có.

### M3.5 — Nghiệm thu sử dụng hằng ngày
- Trạng thái: TODO
- Phụ thuộc: M3.4.
- Công việc:
  - Dùng thử trong một buổi làm việc thực tế.
  - Ghi vấn đề về thao tác, hiển thị và tài nguyên.
  - Sửa lỗi ảnh hưởng trực tiếp đến việc sử dụng.
  - Cập nhật docs/m3-validation.md.
- Nghiệm thu:
  - Chủ dự án xác nhận trải nghiệm sử dụng chấp nhận được.
  - Agent không tự đánh dấu bước dùng thử thủ công là PASS.
- Bằng chứng: chưa có.

## M4 — Đóng gói và bảo quản bản dùng cá nhân

### M4.1 — Tạo bản chạy độc lập
- Trạng thái: TODO
- Phụ thuộc: M3.5.
- Công việc:
  - Chọn công cụ đóng gói và tạo bản Windows.
  - Đóng kèm icon, tài nguyên mẫu và metadata cần thiết.
  - Xử lý đúng đường dẫn tài nguyên sau khi đóng gói.
  - Ưu tiên bản portable đơn giản trước.
- Nghiệm thu:
  - Chạy được trên máy Windows không cài Python.
  - Nhập gói và lưu settings hoạt động đúng.
- Bằng chứng: chưa có.

### M4.2 — Khởi động cùng Windows, tùy chọn
- Trạng thái: TODO
- Phụ thuộc: M4.1.
- Công việc:
  - Thêm tùy chọn bật/tắt khởi động cùng Windows.
  - Mặc định tắt.
  - Tránh mở nhiều instance từ cùng một bản cài và hồ sơ dữ liệu.
  - Xử lý đường dẫn chương trình không còn tồn tại.
- Nghiệm thu:
  - Bật/tắt được và có thể hoàn tác.
  - Không tự thêm startup khi chưa có thao tác bật của người dùng.
- Bằng chứng: chưa có.

### M4.3 — Sao lưu và khôi phục
- Trạng thái: TODO
- Phụ thuộc: M4.1.
- Công việc:
  - Hướng dẫn sao lưu thư viện và settings.
  - Cung cấp script hoặc thao tác sao lưu local đơn giản nếu cần.
  - Kiểm tra bản sao lưu trước khi khôi phục.
  - Không ghi đè dữ liệu hiện tại âm thầm.
  - Không sao lưu API key cùng gói dữ liệu.
- Nghiệm thu:
  - Khôi phục được lựa chọn, cài đặt và gói thú cưng.
- Bằng chứng: chưa có.

### M4.4 — Bản desktop cá nhân hoàn chỉnh
- Trạng thái: TODO
- Phụ thuộc: M4.2, M4.3.
- Công việc:
  - Kiểm tra mở, nhập, đổi, xóa, thoát và mở lại bản đóng gói.
  - Thử thay bản chương trình mới mà vẫn giữ dữ liệu người dùng.
  - Ghi phiên bản, cách build và cách rollback.
  - Cập nhật docs/m4-validation.md.
- Nghiệm thu:
  - Có bản desktop đủ dùng hằng ngày.
  - Không cần server hoặc kết nối mạng để sử dụng thú cưng đã có.
- Bằng chứng: chưa có.
- Ghi chú:
  - Có thể dừng dự án ở mốc này nếu đã đáp ứng nhu cầu.
  - Không cần hệ thống tự cập nhật hoặc phát hành công khai.

## M5 — Công cụ chuẩn bị thú cưng local

### M5.1 — Nhập bộ frame từ thư mục
- Trạng thái: TODO
- Phụ thuộc: M4.4.
- Công việc:
  - Tạo công cụ local nhận các thư mục idle, walk và sleep.
  - Cho đặt tên, ID, FPS, canvas và anchor.
  - Dùng lại schema và validator hiện có.
- Nghiệm thu:
  - Tạo được manifest hợp lệ từ bộ frame cá nhân.
- Bằng chứng: chưa có.

### M5.2 — Chuẩn hóa tài nguyên
- Trạng thái: TODO
- Phụ thuộc: M5.1.
- Công việc:
  - Sắp xếp frame theo thứ tự rõ ràng.
  - Chuẩn hóa kích thước và định dạng RGBA.
  - Cho điều chỉnh điểm neo và khoảng trống.
  - Ghi kết quả sang thư mục mới, giữ nguyên bản gốc.
  - Thêm tách nền chỉ khi tài nguyên thực tế cần.
- Nghiệm thu:
  - Bộ frame có canvas và anchor nhất quán.
  - Không làm mất hoặc ghi đè tài nguyên nguồn.
- Bằng chứng: chưa có.

### M5.3 — Preview và xuất gói
- Trạng thái: TODO
- Phụ thuộc: M5.2.
- Công việc:
  - Preview trên nền sáng, tối và caro.
  - Cho xem từng hành động và chỉnh FPS.
  - Xuất .petpack bằng công cụ đóng gói hiện có.
  - Kiểm tra gói trước khi báo xuất thành công.
- Nghiệm thu:
  - Gói xuất ra nhập và chạy được trong app desktop.
  - Có thể tạo thú cưng mới mà không sửa mã nguồn.
- Bằng chứng: chưa có.
- Ghi chú:
  - Bắt đầu bằng CLI hoặc cửa sổ local tối giản.
  - Chưa cần web editor.

## M6 — Cá nhân hóa bằng AI, tùy chọn

### M6.1 — Thử nghiệm chất lượng và cách tạo
- Trạng thái: TODO
- Phụ thuộc: M5.3.
- Công việc:
  - Chọn một loài và một phong cách cho lần thử đầu.
  - Thử tạo hình chuẩn rồi tạo các hoạt ảnh.
  - Có thể dùng công cụ AI thủ công và tải kết quả về.
  - Ghi prompt, tham số, thời gian và chi phí thực tế.
  - Không mặc định phải tích hợp API vào ứng dụng.
- Nghiệm thu:
  - Có ít nhất một bộ tài nguyên đủ dùng sau chuẩn hóa.
  - Chủ dự án đánh giá chất lượng có đáp ứng nhu cầu không.
- Bằng chứng: chưa có.

### M6.2 — Chuẩn hóa đầu ra AI
- Trạng thái: TODO
- Phụ thuộc: M6.1.
- Công việc:
  - Chuyển video hoặc ảnh đầu ra thành frame nếu cần.
  - Tách nền khi cần và kiểm tra viền theo cả chuỗi.
  - Căn canvas, anchor và điểm nối vòng lặp.
  - Dùng công cụ M5 để xuất .petpack.
  - Lưu các bước trung gian để không phải tạo lại toàn bộ.
- Nghiệm thu:
  - Gói AI nhập và chạy đúng trong desktop.
  - Kiểm tra trực quan ngoại hình, rung viền và chuyển hành động.
- Bằng chứng: chưa có.

### M6.3 — Tự động hóa local nếu có nhu cầu
- Trạng thái: TODO
- Phụ thuộc: M6.2.
- Công việc:
  - Chỉ triển khai khi chủ dự án chọn tích hợp API hoặc model local.
  - Dùng script hoặc worker local, chưa cần backend dịch vụ.
  - Nếu dùng API, lưu khóa ngoài repository và ngoài .petpack.
  - Thông báo ảnh nào sẽ được gửi ra ngoài máy.
  - Đặt giới hạn số lần thử và ngân sách trước khi chạy trả phí.
  - Lưu checkpoint và cho chạy lại riêng hành động bị lỗi.
  - Hỗ trợ hủy, timeout và báo lỗi rõ.
- Nghiệm thu:
  - Luồng tạo không làm đứng desktop.
  - Không gọi API khi chỉ mở hoặc sử dụng thú cưng.
  - Retry không âm thầm phát sinh nhiều lần tạo ngoài giới hạn.
- Bằng chứng: chưa có.
- Ghi chú:
  - Có thể đánh dấu SKIPPED nếu tạo bằng công cụ bên ngoài đã đủ.
  - Model local cần đánh giá phần cứng trước khi triển khai.

### M6.4 — Bàn giao quy trình cá nhân hóa
- Trạng thái: TODO
- Phụ thuộc:
  - M6.2 hoàn thành.
  - M6.3 hoàn thành hoặc được chủ dự án quyết định SKIPPED.
- Công việc:
  - Viết hướng dẫn ảnh đầu vào → hoạt ảnh → .petpack → desktop.
  - Ghi cách lưu bản gốc, checkpoint và bản xuất cuối.
  - Ghi giới hạn chất lượng và chi phí nếu có.
- Nghiệm thu:
  - Chủ dự án có thể tự tạo thêm thú cưng theo hướng dẫn.
  - Thú cưng đã tạo chạy offline sau khi nhập.
- Bằng chứng: chưa có.

## Điều kiện hoàn thành dự án cá nhân
- M2–M4 hoàn thành và được thử trực tiếp trên Windows.
- Có bản chạy độc lập và cách sao lưu dữ liệu.
- Nhập, chọn, xóa và khôi phục thú cưng hoạt động ổn định.
- Không làm gián đoạn công việc thông thường.
- Không cần tài khoản hoặc server để sử dụng hằng ngày.
- M5–M6 chỉ thực hiện nếu muốn tự tạo thêm thú cưng.
