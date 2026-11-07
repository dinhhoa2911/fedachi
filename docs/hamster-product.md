# Hamster Companion

Nhánh `hamster-companion` xuất phát từ nền M4 0.4.1, commit `9deebab`.
Giữ ứng dụng desktop offline làm nền, bổ sung hành vi riêng cho Itachi.
Không viết lại cửa sổ, thư viện, settings, bộ phát hoặc xử lý alpha/mask.
Tài nguyên Itachi/chibi nguồn được giữ nguyên. Chủ dự án đã duyệt bộ sáu
hoạt ảnh local ở H2.5 ngày 2026-11-07 để tiếp tục H3; quyền phân phối ảnh
không được suy từ duyệt cá nhân này.

## Trải nghiệm

| Hành động | Hành vi | Kích hoạt |
| --- | --- | --- |
| Wheel Run | Chạy trong bánh xe nhỏ, tại chỗ | Tự động hoặc menu |
| Drink Break | Dừng uống nước | Sau một khoảng hoạt động hoặc menu |
| Nap Time | Cuộn người ngủ trên đệm | Ít tương tác hoặc menu |
| Pancake Pose | Nằm bẹp thư giãn | Tự động hoặc menu |
| Tiny Kiss | Quay về phía người dùng, làm động tác hôn | Menu hoặc nhấp đúp |
| Desk Supervisor | Đứng quan sát, trang phục nếu có tài nguyên | Tự động hoặc menu |
| Keyboard Buddy | Ngồi ở vị trí đã chọn, phản ứng theo nhịp gõ | Bật/tắt rõ ràng |

Đạo cụ có thể nằm trong frame ở bản đầu, cùng canvas và anchor. Wheel Run
không dùng vận tốc di chuyển ngang của walk. Không yêu cầu hệ thống đạo cụ
riêng. Chỉ hiện hành động được gói hỗ trợ; gói khác vẫn dùng hành vi cũ.
Thiếu hoạt ảnh cơ bản giữ fallback nền; thiếu action hamster thì từ chối rõ,
không báo đã phát action bằng idle hoặc thay dữ liệu gói.

H3 đã bổ sung lịch tự động cho companion: dùng tùy chọn “Tự đổi hành động
hamster” trong Cài đặt, cùng giá trị `automatic` cũ. Năm hành động ngoài
Tiny Kiss được chọn theo khả năng/trọng số/cooldown. Giữa các lượt có khoảng
nghỉ 8–15 giây, chọn đứng/đi/ngủ thay vì chỉ đứng. Động tác cơ bản giữ 4–9
giây rồi có thể đổi; chưa có action đủ cooldown thì tiếp tục hành vi cơ bản;
không chạy scheduler nền song song. Drink Break có thể
chọn lại sau mỗi lượt ba vòng; cooldown chỉ giới hạn tự động. Tiny Kiss
menu hoặc nhấp đúp trái rồi thả khi không kéo. [Chính sách chi tiết](hamster-action-contract.md).

## Keyboard Buddy

Đây là phản ứng khi gõ ở ứng dụng khác, chưa phải giao diện bàn phím ảo.
Mặc định tắt. Bật thì dừng đi lang thang, giữ vị trí người dùng đặt; bắt đầu
gõ thì phát động tác chân trước, gõ tiếp thì giữ timeline và điều chỉnh nhịp
trong giới hạn. Dừng khoảng 0,2 giây thì về idle; giữ riêng Ctrl/Shift/Alt/
Win không tạo nhịp gõ. Tắt thì trả quyền cho chế độ tự
động trước đó, kể cả khi chế độ tự động trước đó đang tắt.

Nguồn Windows chỉ phát sự kiện hoạt động/thời điểm rồi chuẩn hóa thành
`typing_started`, `typing_active`, `typing_stopped`. Không lưu ký tự, mã phím,
chuỗi văn bản hoặc tên ứng dụng; không đưa chúng vào log, backup hoặc mạng.
Không chặn/phát lại phím, không giành focus. Không restart frame đầu sau mỗi
phím; gom sự kiện và giới hạn tần suất. Không chạy hook khi tính năng tắt.

Pause, ẩn, lock hoặc sleep ngừng phản ứng, bỏ sự kiện đã chờ; resume không
phát lại nhịp cũ. Kéo/thả có ưu tiên cao hơn phản ứng gõ; thả xong giữ vị trí
mới, chờ hoạt động mới. Chính sách ngắt hành động thủ công/đang phát cần chốt
và kiểm thử ở H1/H3/H4, không để hook trực tiếp thay trạng thái GUI.

## Ranh giới và tương thích

Tái sử dụng PetWindow, AnimationPlayer, validator/importer và thư viện.
Domain nhận sự kiện chuẩn hóa, không phụ thuộc hook Windows hoặc Qt.
Chỉ tách `hamster_behavior`, `hamster/actions`, `hamster/keyboard_buddy`,
`input/keyboard_activity` khi task triển khai có nhu cầu thực tế.

Kiểm kê hiện tại: validator v1 chỉ cho idle/walk/sleep/drag; Behavior dùng
enum cùng bốn trạng thái. `Manifest.animation_for` có fallback idle nhưng
điều đó không đồng nghĩa importer nhận tên mở rộng. H1 đã chọn cấu hình local
`companion.json` gọi rõ, trỏ tới base và clip v1 riêng; không đổi manifest v1
hoặc ZIP importer. Species phải khai báo hamster, không suy từ tên/ID.
[Hợp đồng](hamster-action-contract.md) là nguồn chi tiết; H1.4 đã tích hợp
companion local qua `--companion-dir` sau xác nhận FIX-01. Window chỉ hiện
menu action đã nạp; Wheel Run fixture phát tại chỗ rồi về idle. Nạp là
override theo phiên, chưa có ZIP/import/backup companion. Bộ hình H2 local
đã được duyệt cho nhu cầu cá nhân; H3.3 đã được tạm duyệt để triển khai H4.
H4 có mode Keyboard Buddy cùng fixture kỹ thuật và optional mapping clip,
chưa có ảnh Itachi Keyboard Buddy được duyệt hoặc kiểm tra gõ thật hoàn tất.

Không bật startup, gọi API trả phí, xây backend, tài khoản hoặc website.
Không thay settings/thư viện thật khi kiểm thử. Nền M4 và bản vá hiển thị
vẫn còn các mục chờ nghiệm thu Windows; nhánh mới không tự đánh dấu chúng
PASS. Roadmap và cổng triển khai ở [TASKS.md](../TASKS.md); file
[HAMSTER_TASKS](../tasks/HAMSTER_TASKS.md) chỉ là mục lục.

## Nghiệm thu cuối nhánh

Sáu hành động nhất quán hình/anchor/alpha, không thủng hình hoặc cắt đạo cụ;
Keyboard Buddy phản ứng ở ứng dụng khác và không cản thao tác. Tắt tính năng
vẫn dùng được app cũ, không đổi dữ liệu gói không phải hamster. Bản portable
riêng có phiên bản rõ, có thể thoát và quay lại M4; cách ly profile cho mọi
dữ liệu mới mà M4 chưa hiểu. Native regression và dùng thử Windows là bắt
buộc, không thay bằng offscreen.
