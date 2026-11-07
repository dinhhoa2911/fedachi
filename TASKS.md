# Kế hoạch phát triển Itachi — Nhánh hamster-companion

## Mục tiêu

- Phát triển ứng dụng hamster cá nhân trên nền desktop M4 0.4.1.
- Bổ sung sáu hành động hamster và chế độ Keyboard Buddy.
- Offline, không tài khoản/server/thanh toán và không gọi API trả phí mặc định.
- Giữ tương thích gói người/chibi, thư viện, settings và CLI hiện có.

## Phạm vi hiện tại

- Đang ở nhánh hamster-companion theo thông tin chủ dự án cung cấp; xác minh Git trước khi sửa.
- Mốc được triển khai: H4 — Keyboard Buddy, sau chủ dự án tạm duyệt H3.3 ngày 2026-11-07.
- Chủ dự án đã xác nhận lỗi thủng hình được sửa; FIX-01 hoàn tất cho quan sát này.
- H1.1–H1.4 DONE; chủ dự án đã dùng thử và chấp nhận chuyển H2.
- Xác nhận FIX-01 không đồng nghĩa các ca Windows khác đều PASS; giữ riêng các kiểm tra chưa thực hiện.
- Chủ dự án tạm duyệt H3.3 và yêu cầu tiếp tục H4. Dừng cuối H4; H5 chờ nghiệm thu H4.4. Giữ riêng lỗi native hit-test nền và giới hạn đo dài hạn chưa giải quyết.
- M5–M6 của roadmap chính tạm dừng; M4.1/M4.4 giữ nguyên các kiểm tra còn chờ; M4.2 SKIPPED.
- Không thay đổi settings/thư viện thật trong kiểm thử; không bật startup.

## Nguồn tiến độ và quy ước

- TASKS.md là nguồn duy nhất cho trạng thái và phụ thuộc.
- Nếu có tasks/HAMSTER_TASKS.md, chuyển thành mục lục dẫn về file này, giữ liên kết lịch sử cần thiết.
- docs/hamster-product.md mô tả hành vi sản phẩm, không là bảng tiến độ thứ hai.
- TODO: chưa thực hiện; IN_PROGRESS: đang làm; BLOCKED: thiếu điều kiện; DONE: có bằng chứng đạt; SKIPPED: chủ dự án bỏ qua có lý do.
- FIX-01 là tên mới của mục “H1 hồi quy vùng vẽ/mask” trước đây. H1–H5 từ đây chỉ dùng cho hamster.
- Bằng chứng M1–M6 ở cuối file là lịch sử báo cáo, không phải kết quả chạy lại phiên hiện tại.

## Quy tắc thực hiện

- Đọc AGENTS.md và code hiện tại; không xây lại phần đã có.
- Domain độc lập Qt; widget/QPixmap thuộc GUI thread, xử lý nặng ở worker.
- Giữ bản sửa vùng vẽ: paintEvent chỉ vẽ hình chuẩn bị sẵn; không đổi mask trong lúc paint.
- Không sửa alpha ảnh để che lỗi cửa sổ. Phân biệt vùng hiển thị và vùng nhận chuột.
- Không suy diễn tên loài từ pet ID; chỉ bật chức năng hamster theo khả năng gói đã khai báo/được ánh xạ rõ.
- Chốt hợp đồng mở rộng trước khi thêm tài nguyên; không mặc định validator v1 nhận tên hành động mới.
- Không thay đổi im lặng manifest v1. Giữ fixture gói cũ và kiểm tra tương thích.
- Chỉ đánh dấu DONE khi đạt nghiệm thu; ghi file, lệnh, kết quả, SKIP và giới hạn.
- Kiểm tra Windows thủ công chưa làm được thì ghi rõ; tiếp tục task độc lập trong phạm vi.
- Bảo toàn nguồn ảnh, profile và gói cá nhân. Chỉ dùng dữ liệu tạm cho test.

## Hành vi đích đã chọn cho bản đầu

- Tên hành động dự kiến: wheel_run, drink_break, nap_time, pancake_pose, tiny_kiss, desk_supervisor; idle/walk/sleep/drag của nền vẫn giữ.
- H1 chốt cách ánh xạ tên với manifest thực tế; danh sách trên chưa phải schema đã được triển khai.
- Bánh xe/bình/đệm/trang phục nằm trong frame. Canvas và anchor tính cả đạo cụ, không crop tự động theo từng frame.
- Tự động chọn chỉ từ hành động có tài nguyên. Không đủ tài nguyên thì ẩn/vô hiệu hóa lựa chọn, không báo phát thành công bằng idle.
- tiny_kiss ưu tiên menu hoặc nhấp đúp lên nhân vật; giữ nguyên nhấp đúp khay để hiện cửa sổ.
- Keyboard Buddy mặc định tắt, hamster đứng tại vị trí chọn; gõ thì phản ứng, nghỉ khoảng 0,2 giây thì idle; giữ riêng Ctrl/Shift/Alt/Win không tính là gõ (phản hồi H4 mới).
- Keyboard Buddy chỉ nhận thời điểm/tần suất, không lưu ký tự, tên app, nội dung clipboard hoặc ảnh màn hình.
- Ưu tiên điều khiển: thoát/đổi pet và pause/ẩn/khóa → kéo thủ công → hành động thủ công → Keyboard Buddy → lịch tự động.
- Khi tắt Keyboard Buddy, phục hồi lựa chọn tự động trước đó; khi đổi pet không hỗ trợ, tắt listener và chế độ.

## H1 — Nền tảng hành động hamster

### H1.1 — Kiểm kê nền và chốt hợp đồng

- **Trạng thái:** DONE
- **Phụ thuộc:** không; chỉ đọc/thiết kế, không chờ FIX-01.
- **Công việc:**
  - Đối chiếu nhánh, revision, renderer, behavior, manifest validator, limits và test hiện có.
  - Đối chiếu docs/hamster-product.md và roadmap cũ để thống nhất theo TASKS.md.
  - Chọn cách khai báo hành động/khả năng/loài có tương thích gói cũ.
  - Ghi rõ có cần schema mới hay chỉ sidecar/cấu hình; nếu phá tương thích, trình bày phương án trước khi áp dụng.

- **Nghiệm thu:** có tài liệu hợp đồng, trường hợp gói cũ/mới/không hỗ trợ, không tạo hai nguồn cấu hình mâu thuẫn.
- **Bằng chứng:** nhánh hamster-companion/ce22da5; kiểm kê validator v1, Behavior/Timeline, renderer/mask 0.4.1, importer. docs/hamster-action-contract.md chốt companion local gọi rõ, clip v1 riêng, ngân sách cộng gộp; không đổi ZIP v1 hoặc tự suy loài. Roadmap cũ chuyển thành mục lục; TASKS.md là nguồn duy nhất. H1.4 vẫn chờ FIX-01.

### H1.2 — Danh mục và trạng thái hành động

- **Trạng thái:** DONE
- **Phụ thuộc:** H1.1.
- **Công việc:**
  - Định nghĩa hành động, thời lượng, chế độ lặp, trạng thái kết thúc và khả năng ngắt.
  - Tách quyết định hành vi khỏi Qt; dùng đồng hồ và nguồn ngẫu nhiên có thể kiểm soát trong test.
  - Áp dụng thứ tự ưu tiên; không reset timeline liên tục từ cùng sự kiện.
  - Giữ hành vi nhân vật không có phần mở rộng như nền cũ.

- **Nghiệm thu:** test chuyển/hoàn thành/ngắt hành động, gói thiếu tài nguyên và gói cũ đạt; chưa bật lịch tự động nâng cao.
- **Bằng chứng:** domain/hamster_actions.py định nghĩa sáu action và thời lượng/loop theo docs/hamster-action-contract.md; controller độc lập Qt, delta kiểm soát được, ưu tiên manual/keyboard/automatic, giữ elapsed khi request lặp, pause/ẩn/lock/sleep độc lập, drag/cancel. 8 test domain PASS cả .venv thường và python -S không site-packages. Behavior gói cũ không đổi; chưa nối scheduler/GUI. Chi tiết docs/hamster-h1-validation.md.

### H1.3 — Fixture hành động và kiểm tra tài nguyên

- **Trạng thái:** DONE
- **Phụ thuộc:** H1.1.
- **Công việc:**
  - Chuẩn bị một hành động mới bằng frame kiểm thử rõ nguồn.
  - Kiểm tra giới hạn frame/cache/canvas/anchor, alpha và hành vi thiếu file.
  - Nếu dùng tài nguyên tạm, ghi rõ chưa đạt chất lượng Itachi cuối.

- **Nghiệm thu:** fixture hợp lệ theo hợp đồng và không làm thay đổi gói cá nhân; không cần gọi AI.
- **Bằng chứng:** packages/companion.py tái dùng validator v1, kiểm tra species/capability rõ, đường dẫn và budget cộng gộp. tools/build_hamster_fixture.py tạo output mới build/hamster-h1-fixture từ renderer CC0, bốn frame Wheel Run kỹ thuật, không ảnh cá nhân/AI. 8 test companion PASS (python -S: 7 PASS, 1 SKIP decoder); 41 PNG decode/alpha hợp lệ, 5.313.600 byte RGBA, model về idle sau 6 giây. docs/measurements/hamster-h1-fixture.json và docs/hamster-h1-validation.md. Chưa phải ảnh Itachi cuối hoặc ZIP hamster nhập được.

### H1.4 — Phát hành động thủ công và hồi quy desktop

- **Trạng thái:** DONE
- **Phụ thuộc:** H1.2, H1.3 và xác nhận trực quan FIX-01.
- **Công việc:**
  - Thêm menu hamster theo khả năng gói; phát một hành động mới rồi trở về idle.
  - Kiểm tra pause/ẩn/kéo/đổi pet/hướng/kích thước, alpha và hit-test.
  - Giữ sửa mask 0.4.1, không quay lại setMask trong paintEvent.
  - Cập nhật README/architecture và docs/hamster-h1-validation.md.

- **Nghiệm thu:** có test tự động, bằng chứng native phù hợp và checklist Windows; gói không phải hamster không hồi quy; dừng cuối H1.
- **Bằng chứng:** H1.2/H1.3 hoàn tất; thiếu xác nhận trực quan FIX-01 theo phụ thuộc, chưa tích hợp menu/player hoặc build portable hamster. Suite nền + H1: 113 test, 111 PASS/2 SKIP; native nền riêng 1 PASS (0 thiếu vùng, 0/1296 hit-test sai), smoke/compileall PASS. Không coi kết quả tự động là xác nhận FIX-01. Checklist và phần bàn giao chờ trong docs/hamster-h1-validation.md; dừng H1, không sang H2–H5/M5–M6.
- **Cập nhật 2026-11-05:** chủ dự án xác nhận “lỗi thủng hình đã được fix”; điều kiện FIX-01 được đáp ứng, H1.4 đủ điều kiện triển khai. Bằng chứng BLOCKED phía trên là lịch sử; phiên hiện tại chỉ ghi nhận và định dạng tài liệu.
- **Hoàn thành H1.4:** source hỗ trợ --companion-dir (loại trừ --pet-dir), nạp metadata/QImage ở worker, preload player GUI, menu theo capability; Wheel Run chạy tại chỗ 6 giây rồi về idle. Pause/ẩn/lock giữ tiến độ; kéo/lệnh cơ bản/đổi pet hủy đúng, đổi pet giải phóng clip và bỏ menu. Giữ v1/settings/identity và mask trước paint. Suite 123 test: 120 PASS/3 SKIP; native companion 10 PASS (81 lượt đầu đủ vùng, 144 điểm OS hit-test đúng), native nền 1 PASS; CLI smoke/compileall PASS. docs/hamster-h1-validation.md ghi lệnh chạy fixture chính xác, kết quả và checklist trực quan. Chưa có bộ hình H2, hook Keyboard Buddy hoặc portable mới; dừng cuối H1.

## H2 — Bộ hoạt ảnh Itachi

**Bằng chứng cập nhật chung 2026-11-07 (H2.1–H2.5):** bộ local được cung cấp
trong `samples/itachi-h2-companion/itachi-companion`, bản xuất Drink ba vòng
tại `build/itachi-h2-drink-3-loops`; sáu clip 8 frame/8 FPS kết thúc đúng,
67 PNG nguồn giữ nguyên. Chủ dự án đã duyệt H2.5 cho nhu cầu cá nhân và
yêu cầu H3; xem `docs/hamster-h2-validation.md`. Các dòng “chưa có/chờ duyệt”
trong bằng chứng cũ dưới đây là lịch sử, không phải trạng thái hiện tại.
Không suy duyệt này thành quyền phân phối ảnh hoặc PASS lỗi native hit-test nền.

### H2.1 — Chốt ngoại hình và thông số bộ ảnh

- **Trạng thái:** DONE — bộ H2 hiện có được chủ dự án chấp nhận qua duyệt H2.5 ngày 2026-11-07 cho sử dụng cá nhân; không cấp quyền phân phối.
- **Phụ thuộc:** H1.4.
- **Công việc:** dùng ảnh Itachi được chủ dự án cung cấp; chốt màu lông kem/vàng, bụng trắng, mắt đỏ nâu; canvas, anchor, FPS và giới hạn đã chốt H1; không mặc định dùng AI trả phí.
- **Nghiệm thu:** tài liệu/preview thiết kế và quyền nguồn rõ; ảnh thật chỉ dùng theo yêu cầu, không tự đóng vào gói phân phối.
- **Bằng chứng:** docs/hamster-h2-design.md và docs/hamster-h2-validation.md. Đã tìm/quan sát ảnh trong samples/itachi.petpack, không có ảnh gốc độc lập; dùng nguyên preview đó, chưa thay mẫu hoặc sửa alpha. Bản local build/hamster-h2-review/index.html và itachi-review-r1.png có portrait + sáu sơ đồ đạo cụ, chưa tạo pose/frame mới. Đề xuất base/clip mới 256x256, anchor [128,224], 8/12 FPS; 148 frame + tối đa 7 preview = 155 PNG, 38,75 MiB RGBA, giữ budget chung/loop catalog H1. Hash ảnh nguồn không đổi, SVG đã render/xem, HTML kiểm tra cấu trúc; không gọi API hoặc đổi player/mask/ZIP/importer. Cần xác nhận đúng ảnh Itachi, ngoại hình, đạo cụ, Supervisor có/không trang phục; H2.2–H2.5 còn TODO, dừng chờ duyệt.

### H2.2 — Wheel Run và Drink Break

- **Trạng thái:** DONE — bộ local đã kiểm tra kỹ thuật và được chấp nhận qua H2.5 ngày 2026-11-07; Drink Break ba vòng, được chọn lại sau lượt.
- **Phụ thuộc:** H2.1.
- **Công việc:** chuẩn bị hai chuỗi frame gồm đạo cụ; chạy bánh xe không làm cửa sổ di chuyển; uống nước có nhịp bắt đầu/lặp/kết thúc phù hợp.
- **Nghiệm thu:** không cắt đạo cụ, không rung anchor, chuyển về idle đúng; nguồn và chất lượng được ghi rõ.
- **Bằng chứng:** chưa có.

### H2.3 — Nap Time và Pancake Pose

- **Trạng thái:** DONE — bộ local được chấp nhận qua duyệt H2.5 ngày 2026-11-07; xem bằng chứng chung H2.
- **Phụ thuộc:** H2.1.
- **Công việc:** cuộn ngủ trên đệm và nằm bẹp; phân biệt sleep nền với nap_time; xử lý đổi silhouette và vùng nhận chuột.
- **Nghiệm thu:** nhịp thở/vòng lặp chấp nhận được, không có lỗ alpha ngoài ý muốn; canvas không nhảy.
- **Bằng chứng:** chưa có.

### H2.4 — Tiny Kiss và Desk Supervisor

- **Trạng thái:** DONE — bộ local được chấp nhận qua duyệt H2.5 ngày 2026-11-07; Tiny Kiss một lượt, xem bằng chứng chung H2.
- **Phụ thuộc:** H2.1.
- **Công việc:** động tác hôn hữu hạn, đứng quan sát; trang phục nằm trong frame; không tạo truy cập camera hoặc theo dõi công việc người dùng.
- **Nghiệm thu:** phát đúng một lượt/đúng thời lượng, không lặp hôn vô hạn và không giành focus.
- **Bằng chứng:** chưa có.

### H2.5 — Đóng gói và xem trước toàn bộ

- **Trạng thái:** DONE — chủ dự án duyệt H2.5 ngày 2026-11-07, cho phép tiếp tục H3.
- **Phụ thuộc:** H2.2, H2.3, H2.4.
- **Công việc:** validator/import vào profile tạm, preview nền sáng/tối/caro, đổi trạng thái/hướng/kích thước; cập nhật docs/hamster-h2-validation.md.
- **Nghiệm thu:** sáu hành động có tài nguyên thật, chủ dự án duyệt chất lượng; tài nguyên tạm chưa đủ để tự đánh dấu hình ảnh cuối DONE.
- **Bằng chứng:** chưa có.

## H3 — Lịch hành vi tự động

**Cập nhật 2026-11-07:** đã sửa Drink Break ba vòng theo frame/FPS, Tiny Kiss
giữ một lượt; bản thử tách tại `build/itachi-h2-drink-3-loops`, không sửa ảnh/gói
nguồn ngoài Git. Sáu clip H2 kiểm tra lập trình native đều kết thúc đúng về idle.
Chi tiết/lệnh chạy và giới hạn trong `docs/hamster-h2-validation.md`.
Ghi chú trên là lịch sử trước duyệt. Chủ dự án đã duyệt H2.5 trong yêu cầu
tiếp theo cùng ngày, chấp nhận bộ H2 hiện có cho sử dụng cá nhân và cho phép
H3; không coi đó là xác nhận riêng lỗi native hit-test nền hoặc quyền phân phối.

### H3.1 — Scheduler có cooldown

- **Trạng thái:** DONE
- **Phụ thuộc:** H2.5.
- **Công việc:** trọng số, cooldown, thời lượng; không chọn hành động thiếu; không lặp liên tục cùng hành động; dùng thời gian phiên loại trừ pause/ẩn/lock.
- **Nghiệm thu:** test bằng clock/RNG giả xác minh chuỗi và cooldown, không phải chờ thời gian thật dài.
- **Bằng chứng:** `domain/hamster_scheduler.py`, `tests/test_hamster_scheduler.py`: trọng số, cooldown, khoảng nghỉ 8–15 s, chọn đúng capability, không chọn liên tiếp cùng action khi có nhiều action; Drink Break được chọn lại sau cooldown. Domain 12 PASS cả Python `-S`; chính sách trong hợp đồng, chi tiết `docs/hamster-h3-validation.md`.

### H3.2 — Quyền ưu tiên và điều khiển

- **Trạng thái:** DONE — khoảng nghỉ dùng đứng/đi/ngủ theo phản hồi mới; menu vẫn đổi ngay.
- **Phụ thuộc:** H3.1.
- **Công việc:** bật/tắt tự động hamster; hành động menu giữ đến khi kết thúc hoặc hết thời lượng đã chốt; kéo/đổi pet ngắt an toàn; nhấp đúp Tiny Kiss không phá kéo hoặc menu.
- **Nghiệm thu:** thứ tự ưu tiên đúng, không bị scheduler giành lại ngay; settings mới tương thích settings cũ.
- **Bằng chứng:** `desktop/companion.py`, `desktop/window.py`: một scheduler khi companion hoạt động, dùng setting `automatic` cũ; giữ manual đến hết, kéo/thả trì hoãn lịch, tắt tự động chỉ hủy clip automatic. Nhấp đúp trái rồi thả phát Kiss nếu không kéo/thiếu clip/pause. Qt companion 14 PASS native, gồm pause/ẩn/lock, không tick Behavior nền, menu/kéo/đổi pet; xem tài liệu H3.

### H3.3 — Nghiệm thu hành vi

- **Trạng thái:** DONE — chủ dự án tạm duyệt ngày 2026-11-07, cho phép tiếp tục; không coi là PASS riêng các giới hạn Windows/hiệu năng còn chờ.
- **Phụ thuộc:** H3.2.
- **Công việc:** dùng thử luân phiên hành động, pause/ẩn/resume, đổi pet; cập nhật docs/hamster-h3-validation.md.
- **Nghiệm thu:** chủ dự án chấp nhận nhịp chuyển; CPU/RAM không tăng bất thường so với cùng bộ ảnh ở chế độ thủ công.
- **Bằng chứng:** suite native 133 test: 131 PASS, 1 FAIL OS hit-test nền (6/1296, đã thấy ở H2), 1 SKIP symlink. Smoke nền/companion, compileall PASS. Cùng bộ H2, 20 s/mode: CPU một lõi manual 5,078%, automatic 2,579%; private cuối cùng 52,195 MiB cả hai. Không coi đo ngắn là nghiệm thu dài hạn. Checklist và số liệu trong `docs/hamster-h3-validation.md`; dừng trước H4.

## H4 — Keyboard Buddy

**Cập nhật H3 chuyển trực tiếp (2026-11-07):** menu chuyển thẳng action A → B;
khi clip hoàn thành và tự động bật, chọn action kế tiếp đủ cooldown trong
cùng tick, không công bố frame Idle xen giữa. Nếu không có action đủ điều
kiện thì về Idle chờ; không bỏ cooldown hoặc kéo dài Drink/Tiny Kiss vô hạn.
Kiểm tra mới: domain 13 PASS, Qt native companion 15 PASS (75 lượt vẽ đầu
đầy đủ/144 hit-test đúng), smoke companion/compileall/diff-check PASS.
H3.3 vẫn chờ duyệt nhịp thực tế; số suite/CPU/RAM trước đó là bằng chứng lịch sử.

**Cập nhật H3 khoảng nghỉ cơ bản (2026-11-07, thay chính sách chuyển thẳng
tự động phía trên):** khôi phục nghỉ 8–15 s sau mỗi clip. Cùng scheduler
chọn ngẫu nhiên idle/walk/sleep trong khoảng chờ, đổi trạng thái cơ bản
mỗi 4–9 s và không lặp liền. Chưa có action đủ cooldown thì tiếp tục các
trạng thái cơ bản. Giữ thao tác menu đổi ngay và quyền manual/kéo/pause.
Domain 14 PASS (`-S`), Qt companion native 15 PASS, smoke companion,
compileall/diff-check PASS; bằng chứng chi tiết trong tài liệu H3.
H3.3 vẫn chờ dùng thử nhịp mới; không mở H4.

### H4.1 — Domain phản ứng theo nhịp gõ

- **Trạng thái:** DONE
- **Phụ thuộc:** H1.4; không cần chờ H2/H3 để phát triển logic độc lập.
- **Công việc:** nhận sự kiện typing_started/active/stopped, gom nhịp và giới hạn tốc độ; dừng gõ khoảng 0,2 giây về idle theo phản hồi mới; không đọc ký tự; xác định thời gian bằng clock có thể test.
- **Nghiệm thu:** gõ nhanh/giữ phím không reset frame liên tục; idle/pause/resume và tắt chế độ có test độc lập Qt.
- **Bằng chứng:** `domain/keyboard_buddy.py`, `tests/test_keyboard_buddy.py`: delta/count giới hạn, typing_started/active/stopped, nghỉ 2 s về idle, không reset timeline theo từng event, tốc độ 1–1,5x; 5 test domain/mailbox/header PASS cả `-S`. Chi tiết `docs/hamster-h4-validation.md`.

### H4.2 — Nguồn hoạt động bàn phím Windows

- **Trạng thái:** BLOCKED — đã sửa gõ dư/giữ Ctrl và qua hồi quy; chờ chủ dự án thử lại bản sửa với phím thật.
- **Phụ thuộc:** H4.1.
- **Công việc:**
  - Tra API chính thức và chọn cơ chế quan sát không chặn phím, không tự nâng quyền.
  - Chỉ truyền timestamp/count đã chuẩn hóa; bỏ ngay dữ liệu nhận diện phím không cần thiết.
  - Không lưu/gửi/log ký tự, keycode, tên cửa sổ hoặc văn bản.
  - Chỉ bật listener khi chế độ đang bật và app không pause/ẩn/khóa; giải phóng khi tắt/thoát.
  - Callback tối thiểu, chuyển dữ liệu qua cơ chế thread-safe; không thao tác widget từ callback.

- **Nghiệm thu:** thao tác gõ/phím tắt không bị thay đổi; lỗi listener không làm sập app; tài liệu hóa giới hạn ứng dụng nâng quyền/secure desktop, không hứa quan sát mọi nơi.
- **Bằng chứng:** `input/keyboard_activity.py`: Raw Input INPUTSINK vào HWND có sẵn, chỉ RID_HEADER, mailbox timestamp/count tối đa 4096; không đọc keycode/RAWKEYBOARD. Native bật/tắt đăng ký 5 lần PASS; lỗi listener hiển thị trong menu, domain/mock-header PASS. Chưa thử nhập liệu thật/IME/shortcut; giới hạn và nguồn Microsoft trong tài liệu H4.

- **Cập nhật theo phản hồi dùng thử (2026-11-07):** bằng chứng header-only/
  timeout 2 s ở trên là lịch sử. Chủ dự án đã gõ thử fixture, báo còn gõ
  dư và giữ Ctrl vẫn phản ứng. Đã đổi timeout/stale gate thành 0,2 s; lọc
  Flags/VKey tạm trong listener để bỏ key-up và Ctrl/Shift/Alt/Win, không
  giải mã ký tự, không lưu/log mã phím; xóa buffer packet ngay. Domain chỉ
  nhận timestamp/count. 6 test domain/mailbox/filter PASS cả `-S`; suite
  147 test: 145 PASS, 1 FAIL hit-test nền cũ, 1 SKIP symlink. Smoke fixture,
  compileall/diff-check PASS. Giữ H4.2/H4.4 BLOCKED chờ thử lại phím thật,
  không coi báo lỗi ban đầu là nghiệm thu bản sửa hoặc IME/shortcut PASS.

### H4.3 — Tài nguyên và UI Keyboard Buddy

- **Trạng thái:** BLOCKED — UI/loader/fixture đã có; chờ clip Itachi Keyboard Buddy được duyệt và kiểm tra listener thật của H4.2.
- **Phụ thuộc:** H4.2.
- **Công việc:** tạo frame keyboard_idle/keyboard_type theo hợp đồng H1; menu bật/tắt mặc định tắt; giữ vị trí; tắt tự đi khi đang dùng; khi tắt phục hồi tự động cũ; đổi pet không hỗ trợ thì tắt chế độ/listener.
- **Nghiệm thu:** gõ trong editor/trình duyệt có phản ứng, dừng về idle, pause/ẩn/lock không nhận sự kiện; thiếu tài nguyên hiển thị lý do thay vì giả vờ hoạt động.
- **Bằng chứng:** optional mapping `keyboard` theo hợp đồng local, validator/preload chung budget, UI mặc định tắt/giữ vị trí/tự động cũ; fake-source test pause/ẩn/lock/manual/kéo/đổi pet/lỗi listener PASS. `tools/build_keyboard_fixture.py` xuất riêng fixture CC0 180px để thử, không thay ảnh Itachi; chưa phải tài nguyên cuối. Qt companion native 19 PASS.

### H4.4 — Kiểm tra tiếng Việt và tài nguyên

- **Trạng thái:** BLOCKED — đã chuẩn bị smoke/suite/probe và checklist; chờ gõ tiếng Việt, shortcut, giữ phím, chuyển app thực trên Windows và duyệt tài nguyên.
- **Phụ thuộc:** H4.3.
- **Công việc:** thử bộ gõ tiếng Việt đang dùng, Ctrl/C/V/Z, giữ phím, gõ nhanh, chuyển app; kiểm tra focus/listener sau bật tắt nhiều lần; đo CPU khi không gõ và gõ; ghi docs/hamster-h4-validation.md.
- **Nghiệm thu:** không mất/nhân đôi phím, không giành focus, không có log nội dung gõ; kết quả Windows thực và giới hạn rõ.
- **Bằng chứng:** suite 146 test: 144 PASS, 1 FAIL native hit-test nền cũ (6/1296), 1 SKIP symlink; Qt companion sau chỉnh thông báo 19 PASS; domain/header/mailbox 5 PASS cả `-S`; smoke fixture/compileall PASS. Probe 5 s/mode với count giả: CPU một lõi tắt 2,184%, bật yên 1,247%, typing giả 1,563%; private cuối 40,789 MiB. Không thay gõ thật bằng count giả. Checklist, nguồn API, số liệu trong `docs/hamster-h4-validation.md`; chờ người dùng thử IME/shortcut/focus và duyệt tài nguyên. H5 chưa bắt đầu.

## H5 — Tích hợp và portable hamster

### H5.1 — Tích hợp hành vi và Keyboard Buddy

- **Trạng thái:** TODO
- **Phụ thuộc:** H3.3, H4.4.
- **Công việc:** kiểm tra thứ tự ưu tiên, hành động đang chạy khi bật chế độ, pause/kéo/ẩn/đổi pet/resume; không cho hai scheduler đồng thời điều khiển pet.
- **Nghiệm thu:** cùng sự kiện chỉ có một quyết định hành vi; gói cũ và pet người vẫn dùng được.
- **Bằng chứng:** chưa có.

### H5.2 — Build mới và kiểm tra dữ liệu

- **Trạng thái:** TODO
- **Phụ thuộc:** H5.1; tái sử dụng pipeline build M4 đã có, không coi máy sạch đã PASS.
- **Công việc:** chọn phiên bản mới rõ ràng, output tách khỏi 0.4.1; đóng kèm runtime/tài nguyên được phép; giữ AppData identity; backup/restore bằng profile tạm; không bật startup.
- **Nghiệm thu:** bản nguồn và EXE có hành vi tương ứng, chạy từ Explorer/CWD khác; dữ liệu cũ còn nguyên; ghi máy sạch chưa thử nếu không có điều kiện.
- **Bằng chứng:** chưa có.

### H5.3 — Dùng thử và bàn giao

- **Trạng thái:** TODO
- **Phụ thuộc:** H5.2.
- **Công việc:** chủ dự án dùng một buổi với Itachi/Keyboard Buddy; kiểm tra thủng hình/ghosting, focus, thao tác và CPU/RAM; cập nhật README và docs/hamster-h5-validation.md.
- **Nghiệm thu:** có xác nhận người dùng, danh sách giới hạn và cách rollback; không tự đánh dấu buổi dùng thử PASS; dừng, chưa tiếp tục M5/M6.
- **Bằng chứng:** chưa có.

## Điều kiện hoàn thành nhánh hamster

- FIX-01 có xác nhận trực quan cho nhu cầu sử dụng của chủ dự án.
- Sáu hành động có tài nguyên được duyệt, không chỉ fixture.
- Keyboard Buddy hoạt động có bật/tắt, không lưu nội dung gõ và không ảnh hưởng nhập liệu.
- Các gói hiện có, settings và thư viện tương thích.
- Có portable mới, kết quả test, hướng dẫn và giới hạn đã ghi rõ.
- Các kiểm tra máy sạch/mixed-DPI chưa làm vẫn được giữ đúng trạng thái; không sửa lịch sử thành PASS.

## Lịch sử nền và backlog chính

Các mục sau được giữ từ file chủ dự án cung cấp. Phạm vi thực hiện mới ở đầu file ưu tiên hơn câu “tiếp tục/dừng” lịch sử bên dưới. Không tự chạy M5/M6; các xác nhận thủ công chưa có vẫn giữ nguyên.

### FIX-01 — Hồi quy vùng vẽ/mask sau M3

- **Trạng thái:** DONE — chủ dự án đã xác nhận lỗi thủng hình được sửa.
- **Xác nhận 2026-11-05:** “lỗi thủng hình đã được fix”. Phạm vi xác nhận là lỗi hiển thị đã báo; không tự đánh dấu máy sạch, mixed-DPI, sleep/lock hoặc dùng dài hạn PASS. Giữ bằng chứng lịch sử bên dưới.
- Chủ dự án đã xác nhận chuẩn bị frame/mask trước lượt vẽ; paintEvent chỉ vẽ hình đã chuẩn bị, yêu cầu repaint đủ hình mới. Không rollback M3 hoặc sửa PNG để che lỗi.
- Kiểm thử bằng profile/thư viện tạm, kiểm tra Windows native và click-through, bản nguồn trước portable 0.4.1; không thay dữ liệu thật hoặc bật startup.
- **Bằng chứng:** window.py chuẩn bị cache/mask trước update toàn rect; paintEvent chỉ vẽ. Đối chứng code 0.4.0: 102 lượt vẽ đầu thiếu vùng, 32/1296 điểm hit-test sai. Source và runtime portable 0.4.1: 0 thiếu vùng, 0 đổi mask trong paint, 0/1296 hit-test sai. Source kiểm tra itachi/chibi và mẫu; kéo khi pause/resume PASS. Suite 97 test: 95 PASS, 2 SKIP; native regression riêng 1 PASS; smoke/compileall PASS. Bốn petpack có SHA-256 không đổi. Portable exe E2E PASS; docs/render-regression-0.4.1.md và docs/measurements/*0.4.1.json ghi chi tiết. Bản mới dist/FetiDachi-0.4.1/FetiDachi.exe; giữ bản cũ 0.4.0.
- **Giới hạn:** chưa có xác nhận trực quan hết lỗ/ghosting, máy Windows sạch, mixed-DPI và dùng dài hạn. M5 tiếp tục tạm dừng đến khi chủ dự án thử xong; không bật startup hoặc chạm dữ liệu thật.

### M1 — Phát hoạt ảnh từ tài nguyên thật

#### M1.1 — Chốt manifest phiên bản đầu

- **Trạng thái:** DONE
- **Phụ thuộc:** không.
- **Công việc:**
  - Đọc docs/petpack-format.md hiện tại.
  - Chốt metadata, thông số hoạt ảnh và giá trị hợp lệ.
  - Quy định trường bắt buộc và fallback.

- **Nghiệm thu:**
  - Manifest mẫu nhất quán với tài liệu.
  - Có quy định cho idle, walk, sleep và drag.

- **Bằng chứng:**
  - docs/petpack-format.md.
  - src/pet_app/assets/sample-cat/manifest.json.
  - json.loads và assertions PASS: đủ ba trạng thái mẫu,
    cùng canvas và anchor.

- Ghi chú:
  - idle bắt buộc; walk/sleep/drag thiếu dùng idle.
  - Renderer code là fallback cuối.
  - Manifest v1 thay thế hợp đồng dự kiến cũ.

#### M1.2 — Chuẩn bị thú cưng mẫu

- **Trạng thái:** DONE
- **Phụ thuộc:** M1.1.
- **Công việc:**
  - Chuẩn bị PNG trong suốt cho idle, walk, sleep.
  - Tạo manifest và ghi nguồn tài nguyên.

- **Nghiệm thu:**
  - Đủ tài nguyên kiểm thử.
  - Canvas và điểm neo nhất quán.

- **Bằng chứng:**
  - tools/generate_sample_pet.py tạo 36 PNG và preview.
  - Pillow giải mã toàn bộ PASS.
  - RGBA 180×180, alpha 0–255, đáy hình y=154.
  - Các hành động có nhiều frame khác nhau.

- Ghi chú:
  - Tài nguyên tạo bằng code.
  - CC0-1.0 theo SOURCE.md của bộ mẫu.
  - Chất lượng tạm, chưa nghiệm thu hình ảnh cuối cùng.

#### M1.3 — Viết bộ đọc metadata

- **Trạng thái:** DONE
- **Phụ thuộc:** M1.1.
- **Công việc:**
  - Đọc và kiểm tra manifest độc lập với PySide6.
  - Kiểm tra trường, kiểu và phiên bản.

- **Nghiệm thu:**
  - Đọc được manifest hợp lệ.
  - Từ chối dữ liệu lỗi với thông báo rõ.

- **Bằng chứng:**
  - packages/manifest.py và tests/test_manifest.py.
  - Tại thời điểm thực hiện: 17 test, 16 PASS, 1 SKIP symlink.
  - Kiểm tra trường, kiểu, phiên bản, thứ tự, fallback,
    header/alpha/kích thước PNG, đường dẫn và giới hạn.

- Ghi chú:
  - Kiểm tra header không thay thế giải mã ảnh.
  - Kiểm tra symlink thực cần môi trường cho phép.

#### M1.4 — Bộ phát PNG theo thời gian

- **Trạng thái:** DONE
- **Phụ thuộc:** M1.2, M1.3.
- **Công việc:**
  - Timeline độc lập Qt.
  - Nạp PNG một lần, giới hạn cache.
  - Thay bộ, giải phóng bộ cũ và fallback renderer code.

- **Nghiệm thu:**
  - Đúng thứ tự, FPS, loop/non-loop và fallback.
  - Bộ lỗi giữ bộ hợp lệ.
  - Không đọc đĩa khi phát.

- **Bằng chứng:**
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

#### M1.5 — Tích hợp trạng thái, hướng và điểm neo

- **Trạng thái:** DONE
- **Phụ thuộc:** M1.4.
- **Công việc:**
  - Nạp thư mục local qua CLI.
  - Đồng bộ behavior, kéo, lật và anchor.

- **Nghiệm thu:**
  - Kiểm tra tích hợp Qt và smoke test mẫu/fallback.

- **Bằng chứng:**
  - desktop/window.py sử dụng AnimationPlayer.
  - main.py hỗ trợ --pet-dir.
  - Sáu test test_window_qt.py PASS.
  - Suite cuối: 34 test, 33 PASS, 1 SKIP symlink.
  - Ba smoke case đều exit 0.

- Ghi chú:
  - Đã sửa sai số anchor tích lũy khi resize.
  - Focus, click-through và nhiều màn hình cần thử trên Windows thật.

#### M1.6 — Đối chiếu và kiểm tra cuối M1

- **Trạng thái:** DONE
- **Phụ thuộc:** M1.5.
- **Công việc:**
  - Cập nhật tài liệu, bằng chứng và checklist Windows.

- **Nghiệm thu:**
  - Trạng thái phản ánh kiểm tra thực tế.

- **Bằng chứng:**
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

### M2 — Nhập và quản lý .petpack

#### M2.1 — Chốt định dạng gói và nơi lưu

- **Trạng thái:** DONE
- **Phụ thuộc:** M1.6.
- **Công việc:**
  - Chốt .petpack là ZIP có manifest.json tại thư mục gốc.
  - Tái sử dụng manifest v1.
  - Quy định giới hạn cụ thể về dung lượng, số file,
    số frame và kích thước ảnh.
  - Lưu thư viện trong thư mục dữ liệu người dùng.
  - Từ chối gói trùng pet ID; chưa hỗ trợ ghi đè.
  - Tạo gói mẫu từ tài nguyên M1.

- **Nghiệm thu:**
  - Tài liệu và gói mẫu nhất quán.
  - Giới hạn và chính sách trùng ID được ghi rõ.

- **Bằng chứng:** cập nhật docs/product.md, architecture.md, petpack-format.md và phạm vi AGENTS.md theo dùng cá nhân. tools/build_sample_petpack.py tạo samples/sample-cat.petpack và mochi-demo.petpack; zipfile.testzip PASS, mỗi gói 38 file, manifest ở gốc. Tài liệu chốt giới hạn, AppLocalDataLocation, UUID nội bộ và trùng ID case-insensitive.

#### M2.2 — Kiểm tra và giải nén archive

- **Trạng thái:** DONE
- **Phụ thuộc:** M2.1.
- **Công việc:**
  - Tách xử lý archive khỏi widget.
  - Từ chối đường dẫn tuyệt đối, thoát thư mục và symlink.
  - Kiểm tra tên trùng và xung đột tên trên Windows.
  - Kiểm soát dung lượng thực đọc khi giải nén.
  - Từ chối archive mã hóa hoặc kiểu nén không hỗ trợ.
  - Giải nén vào staging và dọn khi thất bại.

- **Nghiệm thu:**
  - Nhận gói hợp lệ, từ chối gói lỗi hoặc vượt giới hạn.
  - Không ghi file ngoài staging.
  - Có unit test cho các trường hợp chính.

- **Bằng chứng:** packages/archive.py; PYTHONPATH=src .venv/Scripts/python.exe -m unittest discover -s tests -p test_archive.py -q: 7 test PASS (nhiều subtest path/case/NFC/device, symlink/FIFO, mã hóa/nén, giới hạn, hủy, dữ liệu thực và dọn stage). Test raw backslash được dựng đúng header ZIP trên Windows.

#### M2.3 — Importer có rollback

- **Trạng thái:** DONE
- **Phụ thuộc:** M2.2.
- **Công việc:**
  - Tái sử dụng validator M1.
  - Giải mã ảnh đầy đủ để phát hiện ảnh hỏng.
  - Không tạo QPixmap trong worker thread.
  - Chỉ đưa gói vào thư viện sau khi kiểm tra thành công.
  - Dùng tên thư mục nội bộ an toàn.
  - Giữ nguyên thư viện khi nhập lỗi.
  - Dọn staging còn sót của ứng dụng.

- **Nghiệm thu:**
  - Nhập được gói mẫu.
  - Từ chối gói thiếu frame, PNG hỏng, manifest lỗi và ID trùng.
  - Lỗi giữa chừng không tạo gói dang dở trong thư viện.

- **Bằng chứng:** library.py, images.py; test_importer.py: 6 PASS, gồm commit, ID trùng/case/mẫu, thiếu frame/manifest/PNG dư, decoder lỗi, lỗi rename, hủy trước commit, dọn stage và lock. QImage giải mã thật nhận PNG hợp lệ/từ chối payload hỏng. Sửa lỗi QFile còn mở trên Windows gây WinError 32 khi rollback bằng đóng device trước khi ném lỗi; chạy lại PASS, không còn stage dang dở.

#### M2.4 — Quản lý thư viện

- **Trạng thái:** DONE
- **Phụ thuộc:** M2.3.
- **Công việc:**
  - Liệt kê và tra cứu gói theo ID.
  - Cung cấp tên, phiên bản và preview.
  - Phân biệt mẫu đi kèm app và gói tự nhập.
  - Bỏ qua staging khi liệt kê.
  - Xử lý gói mất/hỏng mà không làm sập thư viện.
  - Chưa thêm database nếu chưa cần.

- **Nghiệm thu:**
  - Danh sách đúng sau khi nhập và khởi động lại.
  - Gói hỏng không ảnh hưởng gói hợp lệ.
  - Không giải mã toàn bộ hoạt ảnh chỉ để mở danh sách.

- **Bằng chứng:** Library.list_entries/get, PetEntry; test_library.py: 3 PASS. Nhập rồi tạo lại Library giữ danh sách/ID/version/preview đúng; gói hỏng và staging không che gói tốt; listing không cần Qt và không decode payload frame.

#### M2.5 — Giao diện nhập và chọn

- **Trạng thái:** DONE
- **Phụ thuộc:** M2.4.
- **Công việc:**
  - Thêm menu nhập .petpack.
  - Tạo cửa sổ thư viện tối thiểu.
  - Hiển thị preview, tên và nút kích hoạt.
  - Hiển thị tiến độ và lỗi rõ ràng.
  - Chạy xử lý nặng ngoài GUI thread.
  - Chặn thao tác nhập chồng nhau.
  - Xử lý thoát ứng dụng khi đang nhập.

- **Nghiệm thu:**
  - Nhập và chọn thú cưng được bằng giao diện.
  - Hủy chọn file không thay đổi dữ liệu.
  - Giao diện không bị đứng.
  - Thoát app không gây ghi thư viện dang dở.

- **Bằng chứng:** desktop/library_dialog.py + jobs.py và menu trong window.py; 4 test_library_dialog_qt.py PASS. Hủy picker không đổi dữ liệu; nhập/ID trùng hiển thị đúng; chặn nhập chồng; GUI heartbeat còn chạy khi worker bận, callback về GUI thread; close app hủy import đang validate và đợi stage được dọn. Kích hoạt player/lưu ID được nối ở M2.6.

#### M2.6 — Kích hoạt và lưu lựa chọn

- **Trạng thái:** DONE
- **Phụ thuộc:** M2.5.
- **Công việc:**
  - Kích hoạt gói bằng AnimationPlayer hiện có.
  - Chỉ đổi bộ sau khi nạp thành công.
  - Giải phóng tài nguyên bộ cũ.
  - Lưu ID thú cưng vào settings, tương thích settings cũ.
  - Khôi phục lựa chọn khi mở lại.
  - Fallback về mẫu nếu gói mất hoặc hỏng.
  - Giữ anchor và kích thước theo M1.
  - --pet-dir ưu tiên trong phiên hiện tại,
    không ghi đè lựa chọn thư viện đã lưu.

- **Nghiệm thu:**
  - Chuyển gói không cần khởi động lại.
  - Mở lại giữ lựa chọn hợp lệ.
  - Nạp lỗi giữ bộ cũ.
  - Có test settings cũ, CLI và fallback.

- **Bằng chứng:** settings.selected_pet_id tương thích cũ; prepare_pet và AnimationPlayer.adopt tách QImage worker và QPixmap GUI, giữ bộ cũ khi lỗi. test_activation_qt.py: 5 PASS tại thời điểm hoàn thành task: đổi/lưu/mở lại/nhả cache, PNG hỏng/khởi động fallback, settings cũ/CLI/mất ID, đổi anchor khác nhau giữ tọa độ và cấm adopt pixmap từ worker. Main dùng AppLocalDataLocation; smoke dùng thư viện temp riêng.

#### M2.7 — Xóa gói

- **Trạng thái:** DONE
- **Phụ thuộc:** M2.6.
- **Công việc:**
  - Thêm thao tác xóa có xác nhận.
  - Không cho xóa mẫu đi kèm app.
  - Chuyển sang mẫu trước khi xóa thú cưng đang dùng.
  - Giải phóng tài nguyên trước khi xóa file.
  - Chỉ xóa trong thư viện do ứng dụng quản lý.
  - Cập nhật settings và giao diện theo kết quả thực tế.

- **Nghiệm thu:**
  - Xóa được gói đang dùng và không đang dùng.
  - Hủy xác nhận không thay đổi dữ liệu.
  - Xóa thất bại không làm app mất khả năng hoạt động.

- **Bằng chứng:** Library.delete kiểm tra root/UUID/reparse trước khi rename gói vào staging và dọn; window xác nhận, chuyển mẫu/nhả cache trước khi xóa gói đang dùng. test_delete.py: 4 PASS (bảo vệ mẫu/outside, rename lỗi, cleanup lỗi cách ly rồi dọn lại, từ chối reparse); 2 test xóa GUI trong test_activation_qt.py PASS (active/inactive, hủy, lỗi vẫn chạy). Settings/UI cập nhật theo commit thực tế; CLI không ghi đè lựa chọn khác đã lưu.

#### M2.8 — Kiểm tra và bàn giao M2

- **Trạng thái:** DONE
- **Phụ thuộc:** M2.7.
- **Công việc:**
  - Chạy unit, Qt integration và smoke test phù hợp.
  - Kiểm tra nhập → chọn → mở lại → xóa.
  - Kiểm tra lỗi archive, ảnh, ID trùng và rollback.
  - Kiểm tra settings cũ, --pet-dir và fallback.
  - Cập nhật tài liệu và docs/m2-validation.md.

- **Nghiệm thu:**
  - Không còn lỗi chặn luồng chính.
  - Ghi riêng test SKIP và kiểm tra Windows chưa thực hiện.
  - Dừng trước M3.

- **Bằng chứng:** suite cuối trên .venv/PySide6 6.12.0: 70 test, 69 PASS, 1 SKIP symlink (27,746 s); compileall PASS. Ba smoke subprocess mặc định/CLI mẫu/CLI lỗi exit 0. Luồng GUI nhập → chọn → mở lại → xóa, archive lỗi/CRC/DEFLATE/PNG/ID/rollback/cancel/close, settings/CLI/fallback có kiểm tra. Module library/metadata chạy trên Python không Qt PASS; link local PASS; đã xem render docs/images/m2-library.png với Segoe UI local. README/product/architecture/folder-structure/petpack-format và docs/m2-validation.md cập nhật.
- Ghi chú: không tự xác nhận Windows trực quan, focus/click-through/multi-monitor/DPI hoặc hiệu năng dài hạn. Khóa ghi OS đã có test thực; lỗi xóa file bị chương trình khác giữ được mô phỏng, junction filesystem thực cần kiểm tra riêng. Checklist trong docs/m2-validation.md; chưa chạy GitHub CI. Dừng sau M2, M3–M6 giữ TODO.

### M3 — Hoàn thiện trải nghiệm sử dụng cá nhân

#### M3.1 — Cài đặt sử dụng hằng ngày

- **Trạng thái:** DONE
- **Phụ thuộc:** M2.8.
- **Công việc:**
  - Tập hợp cài đặt kích thước, luôn nổi và hành vi tự động.
  - Thêm tạm dừng/tiếp tục và ẩn/hiện từ khay hệ thống.
  - Thêm đưa thú cưng về vùng nhìn thấy.
  - Lưu cài đặt và khôi phục khi mở lại.
    - Kiểm kê menu và settings hiện có, không tạo chức năng trùng.
  - Tạm dừng: dừng di chuyển tự động, chuyển trạng thái tự động
    và timeline hoạt ảnh; vẫn cho mở menu và kéo thủ công.
  - Tiếp tục: đặt lại mốc thời gian để không nhảy frame hoặc vị trí.
  - Ẩn: ẩn cửa sổ thú cưng và tạm ngừng cập nhật không cần thiết;
    biểu tượng khay vẫn cho hiện lại hoặc thoát.
  - Hiện lại: phục hồi trạng thái tạm dừng trước khi ẩn.
  - Khởi động app luôn hiện thú cưng để tránh tưởng app không chạy.
  - Chỉ lưu cài đặt lâu dài: kích thước, luôn nổi, chế độ hành vi
    và các lựa chọn đã có; không lưu trạng thái ẩn/tạm dừng tạm thời.

- **Nghiệm thu:**
  - Cài đặt lâu dài được khôi phục sau khi khởi động lại.
  - Tạm dừng/tiếp tục và ẩn/hiện hoạt động đúng quy tắc trên.
  - Luôn có cách hiện lại thú cưng từ khay hệ thống.

- Bằng chứng bổ sung M3: kiểm kê trong docs/m3-validation.md; domain/runtime.py dùng đồng hồ phiên có pause/hidden/suspend, không ghi cờ tạm vào settings. Menu Cài đặt dùng lại size/on_top/automatic; thêm tạm dừng/hiện lại, watchdog khôi phục nếu mất khay; không cho ẩn nếu không có khay. test_runtime.py 3 PASS, test_daily_controls_qt.py 4 PASS: freeze/drag/rebase, ẩn/hiện giữ pause, khay mất/không có, lưu automatic và mở lại luôn hiện/chạy. Giữ tests Windows trực tiếp trong checklist.
- Hậu kiểm M3: cập nhật khả dụng khay khi mở menu để hiện lại thao tác ẩn sau khi Explorer trở lại; cuối phiên test_daily_controls_qt.py có 9 test PASS (thêm system events/focus flag/frame cache/tray recovery). Không ghi đè bằng chứng các lần chạy trước.

#### M3.2 — Biên màn hình và DPI

- **Trạng thái:** DONE
- **Phụ thuộc:** M3.1.
- **Công việc:**
  - Dùng vùng làm việc để tránh taskbar.
  - Xử lý tọa độ âm và nhiều màn hình.
  - Đưa thú cưng về vùng hợp lệ khi rút màn hình.
  - Kiểm tra thay đổi DPI và độ phân giải.

- **Nghiệm thu:**
  - Thú cưng không bị mắc ngoài vùng có thể thao tác.
  - Trường hợp chưa có thiết bị thử được ghi rõ.

- Bằng chứng bổ sung M3: domain/screens.py chọn vùng giao lớn nhất hoặc vùng gần nhất, clamp cả tọa độ âm/taskbar/gap, fit nếu work area nhỏ. Window theo dõi screenAdded/Removed, availableGeometry/geometry/logicalDPI và QWindow.screenChanged, gộp signal rồi reconcile. test_screens.py + test_screens_qt.py: 5 PASS, gồm màn hình âm/rút màn hình, resize work area, logicalDPI không nhân DPR hai lần. Chưa có phần cứng nhiều màn hình/mixed-DPI trong phiên này; checklist kiểm tra thực giữ riêng trong docs/m3-validation.md theo tiêu chí cho phép ghi rõ trường hợp chưa thử.

#### M3.3 — Focus, chuột và sleep/resume

- **Trạng thái:** BLOCKED
- **Phụ thuộc:** M3.2.
- **Công việc:**
  - Kiểm tra không tự giành focus khi người dùng đang gõ.
  - Kiểm tra vùng trong suốt và kéo thả.
  - Xử lý thời gian sau sleep/resume để tránh nhảy vị trí.
  - Xác định hành vi khi khóa và mở khóa Windows.

- **Nghiệm thu:**
  - Có kết quả kiểm tra trực tiếp trên Windows.
  - Không làm gián đoạn thao tác thông thường.

- Bằng chứng bổ sung M3: đã triển khai virtual-clock bỏ gap dài, WM_POWERBROADCAST và đăng ký WTS lock/unlock trên native Windows; giữ pause/hidden qua resume, không dùng application-inactive để tạm dừng khi người dùng sang editor. test_system_events.py 1 PASS; test_daily_controls_qt.py hiện 6 PASS, gồm lock/sleep kết hợp, rebase, NoFocus/ShowWithoutActivating và alpha mask, kéo khi pause.
- BLOCKED:
  - Xác nhận chủ dự án ngày 2026-11-05:
    - Đã test và chấp nhận hành vi sử dụng trên Windows hiện tại.
    - Cho phép chuyển sang M4.
  - Giới hạn:
    - Chưa có xác nhận riêng cho từng tình huống focus,
      click-through, sleep/resume và khóa/mở khóa.
    - Các mục chưa được xác nhận tiếp tục nằm trong
      docs/m3-validation.md, không đánh dấu PASS.
  - Kết luận: nghiệm thu có giới hạn cho nhu cầu dùng cá nhân.

#### M3.4 — Tối ưu tài nguyên và log

- **Trạng thái:** DONE
- **Phụ thuộc:** M3.1.
- Ghi chú:
  - Có thể triển khai log và đo hiệu năng trong khi chờ nghiệm thu
    thủ công M3.2/M3.3.
  - Chạy lại kiểm tra liên quan nếu các task đó thay đổi vòng lặp
    cập nhật hoặc quản lý cửa sổ.

- **Công việc:**
  - Đo CPU/RAM khi idle, walk, đổi gói và chạy dài.
  - Kiểm tra bộ nhớ không tăng liên tục sau nhiều lần đổi gói.
  - Giảm cập nhật không cần thiết khi tạm dừng hoặc ẩn.
  - Thêm log lỗi có giới hạn dung lượng.
  - Ghi số liệu, điều kiện đo và các điều chỉnh.

- **Nghiệm thu:**
  - Có số liệu đo thực tế.
  - Không còn rò rỉ hoặc mức sử dụng bất thường đã xác định.
  - Log không tăng vô hạn.

- Bằng chứng bổ sung M3: tools/measure_runtime.py đo process CPU/Working Set/Private Usage bằng API Windows, dữ liệu temp. Baseline m3-before.json; m3-after-stable.json (probe v2) đo 4 trạng thái × 5 s, idle 120 s và 30 lần thay bộ. Idle vẽ 107 → 60 lần/5 s; pause/hidden có 0 tick; CPU idle 5 s nhiễu, không khẳng định giảm theo tỷ lệ. Private idle dài 31,641–31,750 MiB; sau đổi bộ 31,742–32,586 MiB không tăng đơn điệu, weakref frame cũ còn sống = 0. Đã sửa overhead giữ ctypes type của bộ đo v1, giữ file đo v1 làm lịch sử, không dùng chúng kết luận RAM app.
- Bằng chứng kiểm tra: cache render/mask theo generation/state/frame/size/hướng, log xoay 256 KiB × 3 file chỉ event code/type (không lưu message/traceback/PII); test_diagnostics.py 2 PASS, test_daily_controls_qt.py hiện 8 PASS. Suite M1–M3: 89 test, 88 PASS, 1 SKIP symlink; 3 smoke exit 0, compileall PASS. Giới hạn: đo Windows process nhưng renderer offscreen, pet mẫu180px, chưa thay thế đo buổi làm việc với pet cá nhân.
- Kết quả cuối bổ sung: sau sửa recovery khay và hủy WTS trước thay HWND, suite 90 test, 89 PASS, 1 SKIP symlink (23,089 s), 3 smoke exit 0, compileall PASS; 10 test domain/diagnostics trên Python không Qt PASS. Các thay đổi này không đổi vòng render trong phép đo. Link local và giới hạn Windows xem docs/m3-validation.md.

#### M3.5 — Nghiệm thu sử dụng hằng ngày

- **Trạng thái:** DONE
- **Phụ thuộc:** M3.4.
- **Công việc:**
  - Dùng thử trong một buổi làm việc thực tế.
  - Ghi vấn đề về thao tác, hiển thị và tài nguyên.
  - Sửa lỗi ảnh hưởng trực tiếp đến việc sử dụng.
  - Cập nhật docs/m3-validation.md.

- **Nghiệm thu:**
  - Chủ dự án xác nhận trải nghiệm sử dụng chấp nhận được.
  - Agent không tự đánh dấu bước dùng thử thủ công là PASS.

- Bằng chứng bổ sung M3: đã có code/test/đo số liệu và checklist docs/m3-validation.md; giữ nguyên bằng chứng M1/M2. M3.1/M3.2/M3.4 DONE, không còn task code độc lập đủ điều kiện trong M3.
- BLOCKED:
  - Xác nhận chủ dự án ngày 2026-11-05:
    - Đã dùng thử trên Windows và báo ứng dụng hoạt động ổn.
    - Chấp nhận trải nghiệm hiện tại để chuyển sang M4.
    - Chưa có số liệu đo cho toàn bộ buổi dùng thử.
    - Không coi xác nhận chung là bằng chứng đã thử mọi mục checklist.

- Ghi nhận mới: chủ dự án xác nhận đã dùng thử M3 trên Windows, thấy ổn và chấp nhận chuyển M4. M3.5 DONE theo nghiệm thu có giới hạn này; trạng thái BLOCKED và bằng chứng cũ phía trên được giữ làm lịch sử. M3.3 và các ca chưa xác nhận riêng vẫn chưa được đánh dấu PASS.

### M4 — Đóng gói và bảo quản bản dùng cá nhân

#### M4.1 — Tạo bản chạy độc lập

- **Trạng thái:** BLOCKED
- **Phụ thuộc:** M3.5.
- **Công việc:**
  - Ưu tiên bản portable dạng thư mục: giải nén rồi chạy file .exe.
  - Giữ nguyên application/organization identity và vị trí dữ liệu để bản .exe đọc được thư viện và settings hiện có.
  - Chạy đúng khi mở từ Explorer hoặc thư mục làm việc khác; không phụ thuộc PYTHONPATH, .venv hoặc mã nguồn.
  - Chọn công cụ đóng gói và tạo bản Windows.
  - Đóng kèm icon, tài nguyên mẫu và metadata cần thiết.
  - Xử lý đúng đường dẫn tài nguyên sau khi đóng gói.
  - Ưu tiên bản portable đơn giản trước.

- **Nghiệm thu:**
  - Chạy được trên máy Windows không cài Python.
  - Nhập gói và lưu settings hoạt động đúng.

- **Bằng chứng:** build_portable.py + packaging/Launcher.cs tạo onedir local CPython/PySide6 (~76 MB), không cần tải/cài công cụ mới. PyInstaller pip không truy cập được; CUA tải qua Edge tự dừng vì không xác minh URL, không tiếp tục điều khiển browser. FetiDachi.exe chạy self-check từ CWD temp, PATH chỉ System32 và PYTHONHOME/PYTHONPATH sai: exit 0, import/decode/kích hoạt/lưu/mở lại/xóa/CLI pass; mọi Python/module/Qt plugin path nằm trong bundle, isolated=True. Giữ Itachi/DesktopPet và AppData, có icon/metadata/licenses; không đóng kèm gói cá nhân. Chưa có máy/VM sạch để kiểm tra độc lập mọi thành phần OS; ghi rõ Windows10/11 x64 + .NET Framework4.x của hệ điều hành.
- Cập nhật cuối M4: triển khai và kiểm tra tự động hoàn tất; giữ BLOCKED vì tiêu chí chạy trên máy Windows sạch không cài Python chưa được thử vật lý. docs/m4-portable-check.json PASS với runtime/DLL/plugin trong bundle và Python host bị vô hiệu hóa. Không coi mô phỏng môi trường là nghiệm thu máy sạch.

#### M4.2 — Khởi động cùng Windows, tùy chọn

- **Trạng thái:** SKIPPED
- **Phụ thuộc:** M4.1.
- **Công việc:**
  - Thêm tùy chọn bật/tắt khởi động cùng Windows.
  - Mặc định tắt.
  - Tránh mở nhiều instance từ cùng một bản cài và hồ sơ dữ liệu.
  - Xử lý đường dẫn chương trình không còn tồn tại.

- **Nghiệm thu:**
  - Bật/tắt được và có thể hoàn tác.
  - Không tự thêm startup khi chưa có thao tác bật của người dùng.

- **Bằng chứng:** TASKS.md đã SKIPPED theo phạm vi chủ dự án; không tạo startup/registry/shortcut trên máy thật, không cài single-instance toàn app trong task đã bỏ qua. Giữ khóa thư viện hiện có. Không bật startup trong kiểm thử M4.

#### M4.3 — Sao lưu và khôi phục

- **Trạng thái:** DONE
- **Phụ thuộc:** M4.1.
- **Công việc:**
  - Hướng dẫn sao lưu thư viện và settings.
  - Cung cấp script hoặc thao tác sao lưu local đơn giản nếu cần.
  - Kiểm tra bản sao lưu trước khi khôi phục.
  - Không ghi đè dữ liệu hiện tại âm thầm.
  - Không sao lưu API key cùng gói dữ liệu.

- **Nghiệm thu:**
  - Khôi phục được lựa chọn, cài đặt và gói thú cưng.

- **Bằng chứng:** backup.py, paths.py và CLI --backup-to/--restore-from/--profile-dir; 5 test backup PASS. Bản exe roundtrip lựa chọn/settings/tài nguyên, hash profile nguồn giữ nguyên; từ chối ghi đè profile đang tồn tại, rollback khi lỗi. Chỉ whitelist dữ liệu, không lấy API key/log/staging. Hướng dẫn và giới hạn ở docs/m4-validation.md.

#### M4.4 — Bản desktop cá nhân hoàn chỉnh

- **Trạng thái:** BLOCKED
- **Phụ thuộc:** M4.3.
- **Công việc:**
  - Kiểm tra mở, nhập, đổi, xóa, thoát và mở lại bản đóng gói.
  - Thử thay bản chương trình mới mà vẫn giữ dữ liệu người dùng.
  - Ghi phiên bản, cách build và cách rollback.
  - Cập nhật docs/m4-validation.md.

- **Nghiệm thu:**
  - Có bản desktop đủ dùng hằng ngày.
  - Không cần server hoặc kết nối mạng để sử dụng thú cưng đã có.

- **Bằng chứng:** đã thực hiện sau M4.3. Bản portable 0.4.0 và ZIP có icon/runtime/sample/licenses/checksums; docs/m4-portable-check.json PASS nhập/chọn/xóa/mở lại, backup/restore, thay thư mục chương trình cùng profile, CWD và đường dẫn Unicode/khoảng trắng; native Windows smoke PASS. Suite 95 test: 94 PASS, 1 SKIP (host không cho tạo symlink); compileall PASS. docs/m4-validation.md có build/rollback/checklist. Chờ chủ dự án thử Explorer trên Windows sạch và dùng trực tiếp bản đóng gói; không đánh dấu nghiệm thu hằng ngày bằng smoke test. Không bật startup, M5 chưa bắt đầu.
- Ghi chú:
  - Có thể dừng dự án ở mốc này nếu đã đáp ứng nhu cầu.
  - Không cần hệ thống tự cập nhật hoặc phát hành công khai.

### M5 — Công cụ chuẩn bị thú cưng local

#### M5.1 — Nhận bộ frame và cấu hình nhân vật

- **Trạng thái:** TODO
- **Phụ thuộc:** M2.8.
- **Công việc:**
  - Kiểm kê công cụ đóng gói và xử lý ảnh đã có trước khi viết mới.
  - Tạo công cụ local nhận thư mục PNG theo hành động:
    idle, walk, sleep và drag nếu có.
  - idle bắt buộc; hành động thiếu dùng fallback theo manifest v1.
  - Cho cấu hình ID, tên, FPS, loop, canvas và anchor.
  - Sắp xếp frame theo thứ tự số tự nhiên:
    1.png, 2.png, 10.png.
  - Báo rõ thứ tự được chọn trước khi xuất.
  - Kiểm tra ảnh hỏng, thư mục rỗng và giới hạn tài nguyên.
  - Không suy ra ID từ tên hiển thị một cách âm thầm.

- **Nghiệm thu:**
  - Đọc được bộ frame hợp lệ.
  - Bộ chỉ có idle vẫn được hỗ trợ theo hợp đồng hiện có.
  - Từ chối dữ liệu lỗi với thông báo rõ.
  - Logic cấu hình và thứ tự frame có kiểm thử.

- **Bằng chứng:** chưa có.

#### M5.2 — Chuẩn hóa tài nguyên

- **Trạng thái:** TODO
- **Phụ thuộc:** M5.1.
- **Công việc:**
  - Chuẩn hóa ảnh thành PNG RGBA trên canvas chung.
  - Giữ tỷ lệ hình; không kéo méo nhân vật.
  - Cho cấu hình tỷ lệ, vị trí và anchor.
  - Áp dụng cùng phép biến đổi cho chuỗi frame cùng hành động;
    tránh tự co giãn riêng từng frame gây rung hoặc đổi kích thước.
  - Không tự crop bỏ chuyển động của tay, chân hoặc tóc.
  - Giữ alpha hiện có.
  - Nếu ảnh có nền, thông báo rõ; chưa tự thêm model tách nền.
  - Ghi đầu ra sang thư mục mới.
  - Từ chối ghi đè dữ liệu nguồn hoặc đầu ra có sẵn.

- **Nghiệm thu:**
  - Canvas đúng kích thước, anchor nằm trong giới hạn.
  - Không méo hình hoặc mất bộ phận do crop ngoài ý muốn.
  - Hash tài nguyên nguồn không thay đổi sau xử lý.
  - Có kiểm thử ảnh khác kích thước, alpha và đường dẫn đầu ra.

- **Bằng chứng:** chưa có.

#### M5.3 — Preview và điều chỉnh

- **Trạng thái:** TODO
- **Phụ thuộc:** M5.2.
- **Công việc:**
  - Tạo cửa sổ preview local tối giản bằng PySide6.
  - Tái sử dụng bộ phát hoạt ảnh hiện có.
  - Cho chọn hành động, phát/tạm dừng và xem từng frame.
  - Cho thay FPS và xem ngay kết quả.
  - Có nền sáng, tối và caro để kiểm tra alpha.
  - Hiển thị canvas và điểm neo tùy chọn.
  - Không tự lưu thay đổi vào tài nguyên gốc.

- **Nghiệm thu:**
  - Xem được các hành động và fallback.
  - FPS, loop và thứ tự đúng với cấu hình xuất.
  - Thay đổi nền giúp kiểm tra viền và vùng trong suốt.
  - Có Qt test phù hợp; kiểm tra trực quan ghi riêng.

- **Bằng chứng:** chưa có.

#### M5.4 — Xuất .petpack

- **Trạng thái:** TODO
- **Phụ thuộc:** M5.3.
- **Công việc:**
  - Tạo manifest v1 và preview.png.
  - Dùng lại bộ đóng gói hiện có, mở rộng khi cần.
  - Đặt manifest.json tại gốc archive.
  - Kiểm tra bằng validator và giới hạn importer M2.
  - Xuất qua file tạm; chỉ công bố file cuối khi hoàn tất.
  - Không ghi đè gói đã có nếu chưa có lựa chọn rõ ràng.
  - Không tự nhập gói vào thư viện thật.

- **Nghiệm thu:**
  - Gói có CRC hợp lệ và đủ tài nguyên tham chiếu.
  - Nhập được vào thư viện thử nghiệm bằng importer M2.
  - Player nạp và phát được gói xuất ra.
  - Xuất lỗi không để lại file cuối dang dở.

- **Bằng chứng:** chưa có.

#### M5.5 — Kiểm tra và hướng dẫn sử dụng

- **Trạng thái:** TODO
- **Phụ thuộc:** M5.4.
- **Công việc:**
  - Chạy test phù hợp cho cấu hình, ảnh, preview và đóng gói.
  - Thử luồng thư mục frame → chuẩn hóa → preview
    → xuất gói → nhập vào profile thử → kích hoạt.
  - Dùng bộ mẫu hiện có làm fixture nếu phù hợp.
  - Hướng dẫn cách lấy frame từ spritesheet bằng công cụ bên ngoài;
    chưa bắt buộc xây chức năng tách spritesheet tự động.
  - Ghi lệnh khởi chạy và ví dụ cấu hình trong tài liệu.
  - Cập nhật docs/m5-validation.md và folder-structure.md.

- **Nghiệm thu:**
  - Tạo được nhân vật mới mà không sửa code ứng dụng.
  - Không thay đổi tài nguyên nguồn hoặc dữ liệu người dùng thật.
  - Có bằng chứng kiểm thử và checklist trực quan.
  - Công cụ chạy được từ môi trường phát triển.
  - Dừng trước M6.

- **Bằng chứng:** chưa có.
- Ghi chú:
  - Đóng gói lại công cụ vào bản EXE là công việc riêng nếu cần.
  - Không coi bản portable M4 cũ đã tự có tính năng M5.

### M6 — Cá nhân hóa bằng AI, tùy chọn

#### M6.1 — Thử nghiệm chất lượng và cách tạo

- **Trạng thái:** TODO
- **Phụ thuộc:** M5.5.
- **Công việc:**
  - Chọn một loài và một phong cách cho lần thử đầu.
  - Thử tạo hình chuẩn rồi tạo các hoạt ảnh.
  - Có thể dùng công cụ AI thủ công và tải kết quả về.
  - Ghi prompt, tham số, thời gian và chi phí thực tế.
  - Không mặc định phải tích hợp API vào ứng dụng.

- **Nghiệm thu:**
  - Có ít nhất một bộ tài nguyên đủ dùng sau chuẩn hóa.
  - Chủ dự án đánh giá chất lượng có đáp ứng nhu cầu không.

- **Bằng chứng:** chưa có.

#### M6.2 — Chuẩn hóa đầu ra AI

- **Trạng thái:** TODO
- **Phụ thuộc:** M6.1.
- **Công việc:**
  - Chuyển video hoặc ảnh đầu ra thành frame nếu cần.
  - Tách nền khi cần và kiểm tra viền theo cả chuỗi.
  - Căn canvas, anchor và điểm nối vòng lặp.
  - Dùng công cụ M5 để xuất .petpack.
  - Lưu các bước trung gian để không phải tạo lại toàn bộ.

- **Nghiệm thu:**
  - Gói AI nhập và chạy đúng trong desktop.
  - Kiểm tra trực quan ngoại hình, rung viền và chuyển hành động.

- **Bằng chứng:** chưa có.

#### M6.3 — Tự động hóa local nếu có nhu cầu

- **Trạng thái:** TODO
- **Phụ thuộc:** M6.2.
- **Công việc:**
  - Chỉ triển khai khi chủ dự án chọn tích hợp API hoặc model local.
  - Dùng script hoặc worker local, chưa cần backend dịch vụ.
  - Nếu dùng API, lưu khóa ngoài repository và ngoài .petpack.
  - Thông báo ảnh nào sẽ được gửi ra ngoài máy.
  - Đặt giới hạn số lần thử và ngân sách trước khi chạy trả phí.
  - Lưu checkpoint và cho chạy lại riêng hành động bị lỗi.
  - Hỗ trợ hủy, timeout và báo lỗi rõ.

- **Nghiệm thu:**
  - Luồng tạo không làm đứng desktop.
  - Không gọi API khi chỉ mở hoặc sử dụng thú cưng.
  - Retry không âm thầm phát sinh nhiều lần tạo ngoài giới hạn.

- **Bằng chứng:** chưa có.
- Ghi chú:
  - Có thể đánh dấu SKIPPED nếu tạo bằng công cụ bên ngoài đã đủ.
  - Model local cần đánh giá phần cứng trước khi triển khai.

#### M6.4 — Bàn giao quy trình cá nhân hóa

- **Trạng thái:** TODO
- **Phụ thuộc:**
  - M6.2 hoàn thành.
  - M6.3 hoàn thành hoặc được chủ dự án quyết định SKIPPED.

- **Công việc:**
  - Viết hướng dẫn ảnh đầu vào → hoạt ảnh → .petpack → desktop.
  - Ghi cách lưu bản gốc, checkpoint và bản xuất cuối.
  - Ghi giới hạn chất lượng và chi phí nếu có.

- **Nghiệm thu:**
  - Chủ dự án có thể tự tạo thêm thú cưng theo hướng dẫn.
  - Thú cưng đã tạo chạy offline sau khi nhập.

- **Bằng chứng:** chưa có.

## Điều kiện hoàn thành dự án cá nhân

- M2–M4 hoàn thành và được thử trực tiếp trên Windows.
- Có bản chạy độc lập và cách sao lưu dữ liệu.
- Nhập, chọn, xóa và khôi phục thú cưng hoạt động ổn định.
- Không làm gián đoạn công việc thông thường.
- Không cần tài khoản hoặc server để sử dụng hằng ngày.
- M5–M6 chỉ thực hiện nếu muốn tự tạo thêm thú cưng.
