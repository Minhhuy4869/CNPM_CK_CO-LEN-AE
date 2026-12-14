import psycopg2 #Nạp thư viện giúp python kết nối và làm việc với PostgreSQL
from psycopg2.extras import RealDictCursor #giúp truy cập theo tên cột thay vì phải nhớ chỉ số thứ tự [0], [1]
from config import cau_hinh #Lấy đối tượng cấu hình cau_hinh (chứa địa chỉ DB, port, tên DB, tài khoản, mật khẩu) từ file config.py

def mo_ket_noi_db():
    # Gọi psycopg2.connect để truyền các thông tin từ cau_hinh vào để mở một phiên kết nối tới PostgreSQL
    ket_noi = psycopg2.connect(
        host=cau_hinh.DB_HOST,
        port=cau_hinh.DB_PORT,
        dbname=cau_hinh.DB_NAME,
        user=cau_hinh.DB_USER,
        password=cau_hinh.DB_PASSWORD,
    )
    return ket_noi
def dong_ket_noi_db(ket_noi):
    if ket_noi is not None: #nếu mở thành công
        ket_noi.close() # gọi close để giải phóng tài nguyên
def lay_mot_dong(cau_lenh_sql, tham_so=()):
    ket_noi = None #đánh dấu ban đầu cả hai chưa được tạo
    con_tro = None
    try:
        ket_noi = mo_ket_noi_db()
        con_tro = ket_noi.cursor(cursor_factory=RealDictCursor) #đưa câu lệnh sql cùng dữ liệu trong tham_so cho postgreSQL thực thi
        con_tro.execute(cau_lenh_sql, tham_so)
        dong = con_tro.fetchone() #lấy 1 dòng kết quả đầu tiên
        if dong is None: #nếu không tìm thấy dòng nào trong db
            return None
        return dict(dong) #biến nó thành từ điển chuẩn của Python
    except Exception as loi:
        print("Loi lay_mot_dong:", loi)
        return None
    finally:
        if con_tro is not None: #nếu con_tro đã mở thì đóng
            con_tro.close()
        dong_ket_noi_db(ket_noi)
def lay_nhieu_dong(cau_lenh_sql, tham_so=()):
    ket_noi = None
    con_tro = None
    try:
        ket_noi = mo_ket_noi_db()
        con_tro = ket_noi.cursor(cursor_factory=RealDictCursor)
        con_tro.execute(cau_lenh_sql, tham_so)
        cac_dong = con_tro.fetchall() #lấy tất cả các dòng thỏa điều kiện
        danh_sach = []
        for dong in cac_dong:
            danh_sach.append(dict(dong)) #chuyển từng dòng thành dict và thêm vào danh_sach
        return danh_sach
    except Exception as loi: #Nếu gặp lỗi thì in lỗi và trả về danh sách rỗng
        print("Loi lay_nhieu_dong:", loi)
        return []
    finally:
        if con_tro is not None:
            con_tro.close()
        dong_ket_noi_db(ket_noi)
def thuc_thi_ghi(cau_lenh_sql, tham_so=()):
    ket_noi = None
    con_tro = None
    try:
        ket_noi = mo_ket_noi_db()
        con_tro = ket_noi.cursor()
        con_tro.execute(cau_lenh_sql, tham_so)
        ket_noi.commit() #Xác nhận lưu thay đổi xuống db
        return True
    except Exception as loi:
        print("Loi thuc_thi_ghi:", loi)
        if ket_noi is not None:
            ket_noi.rollback()
        return False
    finally:
        if con_tro is not None:
            con_tro.close()
        dong_ket_noi_db(ket_noi)