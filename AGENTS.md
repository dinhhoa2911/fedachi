# Hướng dẫn phát triển Itachi Desktop Pet

## Định hướng sản phẩm

- Ứng dụng phục vụ chủ dự án sử dụng cá nhân trên Windows.
- Ưu tiên offline, đơn giản, ổn định và dễ bảo trì.
- Nhánh hamster-companion mở rộng nền desktop với hành động hamster và Keyboard Buddy.
- Không tự xây tài khoản, thanh toán, cửa hàng, backend dịch vụ hoặc Web Creator.
- Công cụ chuẩn bị tài nguyên ưu tiên chạy local.
- AI là tùy chọn; không gọi API trả phí mặc định.

## Nguyên tắc chung

- Đọc code hiện tại trước khi sửa; tận dụng chức năng đã có.
- Giữ thay đổi tập trung vào task được giao.
- Giữ domain độc lập với PySide6.
- Chỉ thêm dependency hoặc abstraction khi có nhu cầu thực tế.
- Đọc README.md để biết cách chạy và giới hạn hiện tại.
- Đọc docs/architecture.md khi thay đổi kiến trúc.
- Đọc docs/petpack-format.md khi thay đổi định dạng hoặc xử lý gói.
- Đọc docs/hamster-product.md khi sửa hành vi hamster.
- Nếu tài liệu và code khác nhau, đối chiếu bằng chứng và cập nhật phần sai; không âm thầm coi chức năng dự kiến là đã triển khai.
- Không thực thi code từ gói thú cưng.
- Không ghi bí mật hoặc dữ liệu cá nhân vào code, log hay truy vấn.

## Nhánh Git và phạm vi thực hiện

- Công việc hamster thực hiện trên nhánh hamster-companion.
- Kiểm tra nhánh Git và thay đổi chưa commit trước khi sửa.
- Không tự chuyển nhánh, reset hoặc ghi đè thay đổi có sẵn.
- TASKS.md là nguồn chính về mốc hiện tại, task, phụ thuộc và tiến độ.
- H1–H5 thuộc roadmap hamster.
- FIX-01 là mục sửa hồi quy vùng vẽ/mask, khác H1 của hamster.
- M5–M6 của roadmap chính tạm dừng.
- M4.2 giữ SKIPPED; không tự bổ sung khởi động cùng Windows.
- Giữ nguyên các kiểm tra còn chờ của M4 và FIX-01.
- Được tự thực hiện các task đủ điều kiện trong mốc hiện tại.
- Không cần xin xác nhận giữa các task đã thuộc phạm vi.
- Dừng ở ranh giới mốc được TASKS.md chỉ định.
- Không tự triển khai backlog của mốc tiếp theo.
- Nếu bị chặn, ghi nguyên nhân và tiếp tục task độc lập trong cùng phạm vi.
- Nếu lỗi mốc trước chặn công việc hiện tại, sửa tối thiểu cần thiết và bổ sung kiểm tra hồi quy.
- Hỏi khi thiếu quyết định sản phẩm ảnh hưởng đáng kể đến kết quả.
- Nếu TASKS.md yêu cầu xác nhận trước một bước, giữ điều kiện đó; không coi yêu cầu cập nhật tài liệu là xác nhận nghiệm thu.

## Nguồn tài liệu và tiến độ

- TASKS.md là bảng tiến độ duy nhất.
- Nếu có tasks/HAMSTER_TASKS.md, dùng làm mục lục dẫn về TASKS.md, không duy trì hai bảng trạng thái độc lập.
- docs/hamster-product.md mô tả trải nghiệm và quy tắc sản phẩm.
- docs/architecture.md mô tả kiến trúc thực tế.
- docs/petpack-format.md mô tả hợp đồng gói thực tế.
- AGENTS.md chứa quy tắc làm việc lâu dài, không chứa log tiến độ.
- Không sao chép toàn bộ bằng chứng giữa nhiều tài liệu; ghi tóm tắt và dẫn tới nguồn chính.

## Ràng buộc nền cần giữ

- Tái sử dụng manifest validator, importer, thư viện, AnimationPlayer và pipeline build hiện có.
- Giữ tương thích gói manifest v1 và settings cũ.
- Giữ hành vi --pet-dir theo tài liệu hiện tại.
- Không thay application/organization identity hoặc vị trí dữ liệu người dùng ngoài phạm vi được giao.
- Giữ bộ đọc metadata và logic domain độc lập với PySide6.
- Giữ fallback cho hoạt ảnh cơ bản bị thiếu và renderer code cuối cùng.
- Phát hoạt ảnh theo thời gian, không đọc ảnh từ đĩa trên mỗi frame.
- Giữ điểm neo ổn định khi đổi bộ, hành động hoặc kích thước.
- Giải phóng tài nguyên không còn dùng.
- Giữ kiểm tra đường dẫn, giới hạn archive, staging và rollback.
- Không ghi đè gói trùng ID ngoài chính sách đã chốt.
- Giữ widget và QPixmap ở GUI thread.
- Không đưa xử lý nặng vào GUI thread.
- Dùng profile, thư viện và thư mục tạm cho kiểm thử.
- Không sửa, xóa hoặc thay dữ liệu thật để làm test thành công.

## Render, alpha và window mask

- Giữ nguyên nguyên tắc bản sửa 0.4.1: chuẩn bị frame và cập nhật mask trước lượt vẽ.
- paintEvent chỉ vẽ hình đã chuẩn bị; không thay đổi mask trong paint.
- Bảo đảm repaint đầy đủ vùng hình mới khi đổi frame, hướng, hành động, bộ tài nguyên hoặc kích thước.
- Cache phải xét đủ các yếu tố làm thay đổi hình và vùng nhận chuột.
- Phân biệt alpha hiển thị với vùng nhận chuột.
- Không sửa alpha tài nguyên để che lỗi render hoặc window mask.
- Khi phát hiện lỗ trong suốt, kiểm tra cả PNG nguồn và đường render; không mặc định lỗi thuộc tài nguyên hoặc cache.
- Khi sửa renderer/cache/mask, chạy kiểm tra hồi quy vùng vẽ native phù hợp và bàn giao checklist trực quan Windows.
- Không rollback toàn bộ M3 để xử lý một lỗi cục bộ.
- Không đánh dấu FIX-01 hết lỗi nếu chưa có bằng chứng hoặc xác nhận theo tiêu chí trong TASKS.md.

## Ràng buộc desktop

- Kiểm kê menu, settings và hành vi hiện có trước khi bổ sung.
- Lấy quy tắc pause, ẩn/hiện và lưu cài đặt từ TASKS.md.
- Phân biệt trạng thái tạm thời và cài đặt lâu dài.
- Khi tiếp tục sau pause, ẩn, sleep hoặc lock, tránh cộng dồn thời gian gây nhảy frame hoặc vị trí.
- Luôn có cách hiện lại hoặc đưa nhân vật về vùng nhìn thấy.
- Không tự giành focus khi di chuyển hoặc cập nhật.
- Kiểm tra biên theo vùng làm việc và tọa độ màn hình thực tế.
- Giữ đúng hệ tọa độ Qt khi xử lý DPI; tránh nhân tỷ lệ hai lần.
- Đo CPU/RAM trước khi kết luận cần tối ưu.
- Không coi RAM chưa giảm ngay là bằng chứng đủ về rò rỉ.
- Ghi riêng trường hợp nhiều màn hình, mixed-DPI hoặc sleep/resume chưa có điều kiện kiểm tra.

## Hamster Companion

- Tái sử dụng nền desktop thay vì tạo ứng dụng thứ hai mặc định.
- Giữ nhân vật không phải hamster hoạt động như trước.
- Không suy ra loài hoặc khả năng chỉ từ tên/ID thú cưng.
- Chỉ bật tính năng theo khả năng gói được khai báo hoặc ánh xạ rõ.
- Chốt hợp đồng hành động mở rộng trong H1 trước khi tạo bộ ảnh cuối.
- Không mặc định validator manifest v1 nhận tên hành động mới.
- Nếu cần thay định dạng, trình bày phương án tương thích và cập nhật tài liệu trước khi áp dụng thay đổi phá tương thích.
- Chỉ hiển thị hoặc cho kích hoạt hành động có tài nguyên.
- Không dùng idle để báo rằng một hành động hamster chưa có tài nguyên đã phát thành công.
- Tên hành động, thời lượng, cooldown và quyền ngắt lấy từ TASKS.md và hợp đồng đã chốt.
- Logic scheduler và quyền ưu tiên độc lập với Qt.
- Dùng clock và nguồn ngẫu nhiên có thể kiểm soát trong test.
- Không cho hai scheduler đồng thời điều khiển cùng nhân vật.
- Bản đầu dùng đạo cụ được vẽ sẵn trong frame.
- Canvas và anchor phải tính cả bánh xe, bình nước, đệm hoặc trang phục.
- Không tự co giãn riêng từng frame gây rung hoặc thay đổi tỷ lệ.
- Wheel Run chạy tại chỗ; không dùng vận tốc đi ngang của walk.
- Nhấp đúp nhân vật không được phá thao tác kéo hoặc menu.
- Giữ nhấp đúp biểu tượng khay để hiện lại cửa sổ.

## Keyboard Buddy

- Chỉ triển khai khi thuộc phạm vi được TASKS.md cho phép.
- Mặc định tắt; chỉ theo dõi bàn phím khi người dùng bật chế độ.
- Domain chỉ nhận thời điểm và tần suất hoạt động đã chuẩn hóa.
- Không lưu hoặc log ký tự, keycode, nội dung gõ, tên cửa sổ, clipboard hoặc ảnh màn hình.
- Không gửi dữ liệu bàn phím ra mạng.
- Không chặn, sửa hoặc phát lại phím.
- Không giành focus và không tự yêu cầu quyền administrator.
- Chọn cơ chế Windows dựa trên tài liệu chính thức và kiểm chứng.
- Callback bàn phím phải ngắn, không thao tác trực tiếp với widget.
- Chuyển sự kiện qua cơ chế thread-safe và giới hạn hàng đợi.
- Gom sự kiện và giới hạn tần suất cập nhật.
- Không khởi động lại timeline sau mỗi lần nhấn phím.
- Pause, ẩn hoặc khóa máy phải tạm ngừng listener.
- Tắt chế độ, đổi sang pet không hỗ trợ hoặc thoát app phải giải phóng listener.
- Khi tiếp tục, đặt lại mốc thời gian và bỏ sự kiện cũ.
- Khi chế độ hoạt động, giữ vị trí và ngừng đi lang thang.
- Khi tắt, phục hồi lựa chọn tự động trước đó theo quy tắc đã chốt.
- Thiếu tài nguyên hoặc listener lỗi phải báo rõ; không làm sập chức năng desktop còn lại.
- Kiểm tra gõ tiếng Việt, phím tắt, giữ phím, gõ nhanh và bật/tắt nhiều lần trên Windows thực.
- Ghi rõ giới hạn với ứng dụng nâng quyền hoặc secure desktop; không hứa quan sát được mọi ứng dụng.

## Tài nguyên

- Kiểm tra tài nguyên có sẵn trong repository trước.
- Chỉ sử dụng tài nguyên có quyền sử dụng rõ ràng.
- Ảnh cá nhân dùng theo yêu cầu, không tự đưa vào gói phân phối.
- Không gọi công cụ AI trả phí khi chưa được cho phép.
- Có thể tạo frame đơn giản bằng renderer hiện có để kiểm thử.
- Ghi rõ fixture hoặc tài nguyên tạm; không coi đó là nghiệm thu hình ảnh cuối.
- Không thay tài nguyên cá nhân đang dùng bằng mẫu kiểm thử.
- Giữ nguyên tài nguyên nguồn, xuất kết quả sang thư mục mới.
- Kiểm tra alpha, canvas, anchor, frame order và giới hạn bộ nhớ.
- Tài nguyên phải được kiểm tra theo cả chuỗi hoạt ảnh, không chỉ từng hình riêng lẻ.

## Quy trình thực hiện task

- Đối chiếu TASKS.md với code trước khi bắt đầu.
- Chuyển task sang IN_PROGRESS khi thực hiện.
- Triển khai và chạy kiểm tra phù hợp với thay đổi.
- Chỉ đánh dấu DONE khi đạt tiêu chí nghiệm thu.
- Ghi bằng chứng ngắn: file liên quan, lệnh kiểm tra, kết quả và giới hạn chưa xác minh.
- Nếu chờ kiểm tra thủ công bắt buộc, ghi BLOCKED cùng phần đã hoàn thành và bước còn chờ.
- Tiếp tục task độc lập đủ điều kiện trong phạm vi hiện tại.
- Không bỏ qua hoặc hạ tiêu chí để đánh dấu hoàn thành.
- Không xóa bằng chứng lịch sử; ghi bổ sung kết quả mới.
- Phân biệt bằng chứng lịch sử và kiểm tra vừa thực hiện.
- Cập nhật tài liệu khi hành vi hoặc kiến trúc thực tế thay đổi.

## Kiểm tra

- Ưu tiên Python trong .venv của chính dự án.
- Trong PowerShell, chạy:

  ```powershell
  $env:PYTHONPATH = 'src'
  .\.venv\Scripts\python.exe -m unittest discover -s tests -v
  ```

- Chạy Qt smoke test khi có môi trường phù hợp:

  ```powershell
  .\.venv\Scripts\python.exe -m pet_app.main --smoke-test
  ```

- Bổ sung test có ý nghĩa cho hành vi vừa thay đổi.
- Giữ test domain và metadata chạy được không cần PySide6.
- Với scheduler, dùng clock/RNG giả thay vì chờ thời gian thật dài.
- Với Keyboard Buddy, test domain bằng nguồn sự kiện giả; kiểm tra listener thật được ghi riêng.
- Khi kết thúc mốc, chạy suite và smoke test phù hợp.
- Báo rõ PASS, FAIL, SKIP và nguyên nhân.
- Smoke test/offscreen không thay thế kiểm tra trực tiếp Windows.
- Không khẳng định độ mượt, focus, click-through, DPI, nhiều màn hình hoặc hiệu năng dài hạn khi chưa kiểm tra.
- Không lặp cài dependency thất bại nếu điều kiện chưa thay đổi.

## Build và dữ liệu

- Tái sử dụng pipeline portable hiện có khi cần build.
- Bản portable cũ không tự có code mới từ nhánh hamster.
- Ghi rõ phiên bản và đường dẫn output mới.
- Không ghi đè bản nền dùng để đối chiếu hoặc rollback.
- Giữ application identity và đường dẫn dữ liệu hiện có.
- Không đóng kèm settings, thư viện hoặc ảnh cá nhân mặc định.
- Kiểm tra bản nguồn trước, rồi kiểm tra bản đóng gói.
- Chỉ khẳng định chạy trên máy Windows sạch khi thực sự đã thử.
- Không tự bật startup, sửa registry hoặc tạo shortcut khởi động.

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
- Ghi bằng chứng vào tài liệu nghiệm thu được TASKS.md chỉ định.
- Với hamster, dùng docs/hamster-h1-validation.md đến docs/hamster-h5-validation.md tương ứng.
- Với FIX-01, giữ bằng chứng trong tài liệu hồi quy hiển thị.
- Nếu build portable, ghi rõ phiên bản và đường dẫn.
- Không tự đánh dấu buổi dùng thử hoặc duyệt hình ảnh của người dùng là PASS.
