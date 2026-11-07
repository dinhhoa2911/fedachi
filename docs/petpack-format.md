# Petpack v1 — manifest và thư mục local

Hamster H1 dùng [hợp đồng companion local riêng](hamster-action-contract.md),
không mở rộng trường hoặc tên animation v1. Không đưa companion.json/clip
hamster vào ZIP v1: importer vẫn từ chối file lạ. Chưa có định dạng ZIP
companion, migration hoặc tích hợp thư viện/backup cho phần này.

H4 bổ sung optional mapping `keyboard` chỉ cho companion local, không đổi
manifest/ZIP v1. Reader hiện tại vẫn đọc companion cũ, reader cũ từ chối
trường mới rõ ràng. Clip keyboard dùng manifest v1 slot idle và validator/
budget chung; xem hợp đồng companion, không nhập fixture vào ZIP v1.

M1 đọc thư mục local; M2 nhập ZIP `.petpack` có `manifest.json` ở gốc và PNG. Dùng chung manifest v1: [sample-cat/manifest.json](../src/pet_app/assets/sample-cat/manifest.json). Gói chỉ chứa dữ liệu, không thực thi code. Bộ mẫu tạo lại bằng `python tools/build_sample_petpack.py`.

## Metadata bắt buộc

| Trường | Quy tắc |
| --- | --- |
| `format_version` | Số nguyên `1`, không chấp nhận boolean. |
| `id` | 1–64 ký tự ASCII chữ, số hoặc dấu `-`. |
| `name` | Chuỗi không rỗng sau trim, tối đa 100 ký tự. |
| `preview` | Đường dẫn PNG tương đối có tồn tại, cùng kích thước canvas. |
| `animations` | Object chỉ có khóa `idle`, `walk`, `sleep`, `drag`; `idle` bắt buộc. |

Từ chối trường lạ, khóa JSON trùng, NaN/Infinity. Manifest UTF-8 tối đa 1 MiB.

## Mỗi hoạt ảnh

| Trường bắt buộc | Quy tắc |
| --- | --- |
| `frames` | Mảng 1–300 đường dẫn PNG; thứ tự theo mảng, không sắp xếp tên file. Được lặp đường dẫn để giữ pose. |
| `fps` | Số nguyên 1–30. |
| `loop` | Boolean: lặp lại hoặc giữ frame cuối khi kết thúc. |
| `size` | Hai số nguyên `[width, height]`, mỗi chiều 1–1024 pixel. |
| `anchor` | Hai số nguyên `[x, y]`, `0 <= x < width`, `0 <= y < height`, tính từ góc trên trái. |

Mọi hoạt ảnh khai báo phải dùng cùng canvas và anchor. PNG 8-bit có alpha (RGBA hoặc grayscale + alpha) và đúng kích thước; metadata kiểm tra header, Qt kiểm tra giải mã đầy đủ khi nạp. V1 chưa có tốc độ đi; desktop quy định tốc độ cửa sổ.

## Trạng thái và fallback

- Bộ mẫu đủ `idle`, `walk`, `sleep`; manifest tối thiểu chỉ cần `idle`.
- Thiếu `walk` hoặc `sleep`: hiển thị `idle`; behavior vẫn giữ trạng thái được chọn, đi vẫn di chuyển cửa sổ.
- `drag` tùy chọn, thiếu thì dùng `idle`. Thả chuột chuyển về `idle`.
- Đổi trạng thái khởi động lại từ frame 0, kể cả dùng chung hoạt ảnh fallback.
- Đổi hướng lật ngang quanh anchor, không khởi động lại timeline.
- Chưa có bộ hợp lệ: báo lỗi và dùng renderer code. Thay bộ bị lỗi: giữ bộ hợp lệ đang dùng.

## Giới hạn local M1

Đường dẫn dùng `/`, đuôi `.png` chữ thường. Từ chối đường dẫn tuyệt đối, ổ đĩa/UNC, backslash, `:`, đoạn rỗng, `.`/`..`, ký tự điều khiển và symlink/junction trong đường dẫn tài nguyên. Resolve phải nằm trong gốc; file phải tồn tại và là file thường. Manifest không được là symlink/junction.

Tối đa 1.000 PNG duy nhất (kể cả preview), mỗi file 8 MiB, tổng PNG 200 MiB. Cache giới hạn 128 MiB RGBA chưa nén, kiểm tra trước khi giải mã. Chỉ giữ bộ đang hoạt động; thay thành công bỏ tham chiếu bộ cũ. Không đọc đĩa trong vòng lặp vẽ.

Cửa sổ vuông chứa ảnh theo tỉ lệ fit. Giữ anchor trên màn hình khi đổi hoạt ảnh/hướng/kích thước; clamp sát biên màn hình có thể dịch anchor. Lật quanh anchor có thể cắt ảnh nếu anchor quá lệch tâm, nên đặt anchor x giữa canvas như bộ mẫu.

## ZIP và thư viện cá nhân M2

- `.petpack` là ZIP thường, chỉ hỗ trợ stored/deflate, không mã hóa. Không có thư mục bọc ngoài manifest.
- Tối đa 100 MiB archive, 200 MiB dữ liệu giải nén thực tế, 1.000 entry (kể cả directory), 1 MiB manifest và 8 MiB mỗi PNG. Giới hạn frame/canvas/FPS/cache giữ nguyên ở trên.
- Chỉ nhận manifest ở gốc và các PNG được manifest tham chiếu, cho phép directory entry. Không đưa SOURCE.md vào ZIP; nguồn/quyền mẫu có ở repository. Từ chối file lạ hoặc PNG dư không được tham chiếu.
- Từ chối đường dẫn thoát gốc, tuyệt đối/UNC/ổ đĩa/ADS, backslash, ký tự điều khiển, ký tự cấm Windows, tên thiết bị CON/PRN/AUX/NUL/COM1–9/LPT1–9, đoạn có dấu chấm/khoảng trắng cuối, symlink và file đặc biệt.
- Kiểm tra tên trùng và xung đột file/directory theo Unicode NFC + casefold để nhất quán với Windows. Không cho hai spelling khác nhau của cùng thư mục.
- Đọc từng chunk có giới hạn và xác minh CRC qua zipfile; không dùng extractall. Giải mã đầy đủ mọi PNG trước khi commit, không tạo QPixmap trong worker.
- Thư viện ở `QStandardPaths.AppLocalDataLocation/library`: `pets/pet-<uuid>/` chứa gói đã nhập; `.staging/stage-<uuid>/` chỉ dùng tạm; `.library.lock` điều phối thao tác ghi/dọn giữa các tiến trình.
- Pet ID trùng không phân biệt hoa thường bị từ chối, kể cả ID mẫu `sample-cat`. Chưa có ghi đè/cập nhật. `format_version` cũng là phiên bản hiển thị của gói, v1 chưa có content-version riêng.
- Gói mẫu `samples/sample-cat.petpack` có ID mẫu được bảo vệ nên cố ý bị từ chối khi nhập vào thư viện đang có mẫu. Để thử nhập thành công, dùng `samples/mochi-demo.petpack` có cùng ảnh CC0 và ID `mochi-demo` riêng.
- Chỉ rename staging vào `pets/` sau khi kiểm tra xong. Lỗi/hủy dọn staging, giữ thư viện cũ. Khởi động dọn các stage do ứng dụng tạo dưới khóa; bỏ qua nếu tiến trình khác đang nhập. Không đi theo symlink/junction khi dọn hoặc xóa.
- Danh sách đọc metadata/header, chỉ decode preview để hiển thị. Kích hoạt mới nạp hoạt ảnh; lựa chọn lưu theo ID, không theo đường dẫn gói bên ngoài. `--pet-dir` không ghi đè ID đã lưu. Xóa gói đang dùng chuyển mẫu trước; mẫu không thể xóa.
