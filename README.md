# CNPM_CK_CO-LEN-AE

## Giao diện quản lý bãi xe

Thương hiệu giao diện: **Tinh Quang** (logo tại `giao_dien/static/images/logo-tinh-quang.png`).

Giao diện Flask nằm trong `giao_dien/`:

- `templates/base.html`: bố cục chung, menu theo vai trò và thanh điều hướng.
- `templates/dang_nhap.html`: đăng nhập.
- `templates/nhan_vien/`: ghi nhận xe vào, xác nhận xe ra, sắp xếp vị trí và tìm xe.
- `templates/quan_ly/`: báo cáo, nhân viên, tầng/khu vực và bảng giá.
- `static/css/style.css`, `static/js/main.js`: giao diện responsive và gọi các API được khai báo trong `app.py`.

Các trang nghiệp vụ yêu cầu đăng nhập và sử dụng các API `/api/...` trong `app.py`. Ứng dụng hiện chưa thể khởi động độc lập vì các module nghiệp vụ được import từ `nghiep_vu/` chưa có trong repository; cần bổ sung backend này để chạy thử end-to-end.
