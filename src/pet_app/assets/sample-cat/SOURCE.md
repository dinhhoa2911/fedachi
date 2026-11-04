# Nguồn tài nguyên mẫu

Bộ mèo này được tạo mới bằng code của dự án trong `tools/generate_sample_pet.py`, dựa trên hình học đơn giản của renderer mèo placeholder hiện có. Không lấy ảnh, sprite hoặc nhân vật từ bên thứ ba; không gọi dịch vụ AI hay API trả phí.

Tài nguyên mẫu do dự án tạo được phát hành theo CC0-1.0: có thể sao chép, sửa đổi và phân phối cho mục đích kiểm thử hoặc thay thế trong ứng dụng, không yêu cầu ghi công. Đây không phải tuyên bố giấy phép cho toàn bộ mã nguồn dự án.

Tạo lại: `python tools/generate_sample_pet.py`. Không cần Qt hay Pillow. Kết quả gồm 12 PNG RGBA 180×180 cho mỗi idle/walk/sleep ở 12 FPS và preview; cùng điểm neo `[90, 154]`. Drag fallback sang idle.

Đây là **tài nguyên tạm để kiểm thử kỹ thuật**, chưa phải chất lượng hoạt ảnh của sản phẩm. Nét vẽ đơn giản, chưa khử răng cưa; vòng đi chưa chứng minh khớp vận tốc bước chân với cửa sổ.
