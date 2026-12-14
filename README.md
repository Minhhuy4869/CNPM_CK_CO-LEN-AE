# Hệ Thống Quản Lý Bãi Xe Thông Minh — Tinh Quang

Đồ án môn **Nhập môn Công nghệ Phần mềm** — Nhóm **Cố Lên AE**.  
Ứng dụng web hỗ trợ vận hành bãi giữ xe theo thời gian thực với nhận diện biển số tự động (ALPR), phân khu & cấp phát vị trí logic trống nhỏ nhất, tra cứu nhanh vị trí xe và báo cáo doanh thu / lưu lượng.

---

## 1. Tính năng chính theo 3 vai trò

| Vai trò | Mã vai trò | Chức năng chính |
|---|---|---|
| **Nhân viên trực cổng** | `NHAN_VIEN_TRUC` | Quét biển số xe vào bằng camera/ảnh (ALPR), chọn loại phương tiện, khóa/mở quét đồng bộ với tuần tra, xác nhận xe ra, tính phí theo ngày & phí phát sinh qua ngày, tìm kiếm xe. |
| **Nhân viên tuần tra** | `NHAN_VIEN_TUAN` | Xem xe vừa quét vào cổng (`CHO_CHON_KHU`), chọn phân khu còn chỗ trên tầng phụ trách để hệ thống tự cấp vị trí logic trống nhỏ nhất, tra cứu biển số gần đúng và xem vạch vị trí trên sơ đồ khu. |
| **Quản lý bãi xe** | `QUAN_LY` | Xem & xuất báo cáo doanh thu (biểu đồ đường, biểu đồ tròn theo loại xe) và lưu lượng xe (biểu đồ cột theo khung giờ, bảng theo khu vực); quản lý nhân viên & phân công tầng; quản lý tầng/khu vực & sức chứa; cấu hình bảng đơn giá theo ngày. |

---

## 2. Công nghệ sử dụng

- **Backend:** Python 3.12, Flask 3
- **Cơ sở dữ liệu:** PostgreSQL (`psycopg2-binary`)
- **Nhận diện biển số (ALPR):** OpenCV, NumPy, YOLOv8 / OCR (`ai/`)
- **Frontend:** HTML5 (Jinja2), CSS3 (responsive máy tính & điện thoại), JavaScript thuần (ES6)

---

## 3. Cấu trúc thư mục

```text
CNPM_CK_CO-LEN-AE/
├── app.py                              # Khởi chạy Flask, định tuyến trang & REST API (/api/...)
├── config.py                           # Cấu hình PostgreSQL, model AI, phí qua ngày
├── requirements.txt                    # Danh sách thư viện Python
├── ai/                                 # Tầng AI nhận diện biển số (ALPR)
│   ├── tien_xu_ly_anh.py               # Đọc ảnh, resize 640x480, lọc nhiễu Gaussian
│   ├── phat_hien_bien_so.py            # Phát hiện & cắt vùng biển số (YOLOv8)
│   ├── ocr_bien_so.py                  # Đọc ký tự OCR (PyTorch / PaddleOCR)
│   └── nhan_dien_bien_so.py            # Chuẩn hóa biển số & gợi ý loại xe
├── du_lieu/                            # Tầng truy cập dữ liệu PostgreSQL
│   ├── ket_noi_db.py                   # Kết nối & helper truy vấn PostgreSQL
│   ├── kho_nhan_vien.py                # CRUD NhanVien & PhanCong
│   ├── kho_khu_vuc.py                  # CRUD Tang & KhuVuc
│   ├── kho_luot_gui.py                 # CRUD Xe & LuotGui
│   ├── kho_gia_bao_cao.py              # DonGia & dữ liệu báo cáo
│   ├── khoi_tao_db.sql                 # Schema 7 bảng + dữ liệu mẫu
│   └── khoi_tao_db.py                  # Script tự tạo DB & nạp khoi_tao_db.sql
├── nghiep_vu/                          # Tầng xử lý nghiệp vụ
│   ├── xac_thuc_xu_ly.py               # Đăng nhập & phân quyền theo vai trò
│   ├── dieu_hanh_bai_xu_ly.py          # Quét xe vào, xếp khu, tìm xe, xe ra & tính phí
│   └── quan_tri_xu_ly.py               # Quản trị nhân viên, khu vực, bảng giá, báo cáo
└── giao_dien/                          # Tầng giao diện (Flask templates & static)
    ├── static/
    │   ├── css/
    │   │   ├── dung_chung.css          # Biến màu, nút, badge chung & trang đăng nhập
    │   │   ├── nhan_vien_ca_truc.css   # Giao diện mobile-first nhân viên (.nv-*)
    │   │   └── quan_ly.css             # Giao diện dashboard quản lý (.ql-*)
    │   ├── images/
    │   │   └── logo-tinh-quang.png     # Logo Tinh Quang
    │   └── js/
    │       ├── quet_bien_so.js
    │       ├── chon_vi_tri.js
    │       ├── tim_kiem_xe.js
    │       ├── bao_cao.js
    │       ├── quan_ly_nhan_vien.js
    │       ├── quan_ly_khu_vuc.js
    │       └── dinh_gia.js
    └── templates/
        ├── dang_nhap.html
        ├── nhan_vien/
        │   ├── quet_bien_so.html
        │   ├── xe_ra.html
        │   ├── chon_vi_tri.html
        │   └── tim_kiem_xe.html
        └── quan_ly/
            ├── base_quan_ly.html
            ├── bao_cao.html
            ├── quan_ly_nhan_vien.html
            ├── quan_ly_khu_vuc.html
            └── dinh_gia.html
```

---

## 4. Hướng dẫn cài đặt & chạy dự án

### Bước 1: Tạo môi trường ảo và cài thư viện
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Bước 2: Cấu hình & khởi tạo cơ sở dữ liệu PostgreSQL
1. Cài đặt và bật dịch vụ **PostgreSQL** trên cổng `5432`.
2. Kiểm tra thông số kết nối trong `config.py` (hoặc đặt biến môi trường `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`). Mặc định:
   - Database: `quan_ly_bai_xe`
   - User: `postgres` · Password: `123456`
3. Chạy script tự động tạo database, 7 bảng và dữ liệu mẫu:
```powershell
.\.venv\Scripts\python.exe du_lieu\khoi_tao_db.py
```

### Bước 3: Khởi chạy ứng dụng
```powershell
.\.venv\Scripts\python.exe app.py
```
Mở trình duyệt tại: **http://127.0.0.1:5000**

---

## 5. Tài khoản mẫu

Mật khẩu mặc định của tất cả tài khoản mẫu là **`123456`**:

| Vai trò | Tài khoản | Họ tên | Tầng phụ trách |
|---|---|---|---|
| Quản lý (`QUAN_LY`) | `quanly` | Trần Hoàng Hiện | Toàn bãi (Tầng A) |
| Nhân viên trực (`NHAN_VIEN_TRUC`) | `TranThoiAnNV` | Trần Thời An | Tầng B |
| Nhân viên trực (`NHAN_VIEN_TRUC`) | `chi.pt` | Phạm Thị Chi | Tầng A |
| Nhân viên tuần (`NHAN_VIEN_TUAN`) | `bao.ph` | Phạm Hoài Bảo | Tầng B |
| Nhân viên tuần (`NHAN_VIEN_TUAN`) | `dung.dq` | Đặng Quốc Dũng | Tầng A |

---

## 6. Truy cập từ điện thoại (cùng mạng & khác mạng)

- **Cùng mạng Wi-Fi:** dùng địa chỉ `http://<IP_LAN_máy_tính>:5000` (xem IP bằng lệnh `ipconfig`).
- **Khác mạng (4G/5G, hỗ trợ HTTPS để bật camera trực tiếp trên điện thoại):** giữ `app.py` đang chạy, mở terminal thứ 2 chạy Cloudflare Tunnel:
```powershell
cloudflared tunnel --url http://localhost:5000
```
Sau đó mở đường dẫn `https://....trycloudflare.com` được in ra trên bất kỳ thiết bị nào.
