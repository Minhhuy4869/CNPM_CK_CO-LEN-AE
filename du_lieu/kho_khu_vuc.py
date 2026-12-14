from du_lieu.ket_noi_db import lay_mot_dong, lay_nhieu_dong, thuc_thi_ghi

def lay_tat_ca_tang():
    #Lấy toàn bộ danh sách tầng hiện có trong bãi xe, sắp xếp tăng dần theo MaTang (ASC)
    sql = """
        SELECT "MaTang", "TenTang", "TrangThai"
        FROM "Tang"
        ORDER BY "MaTang" ASC
    """
    return lay_nhieu_dong(sql)
def tao_tang_db(ma_tang, ten_tang, trang_thai):
    #Chèn 1 tầng mới vào bảng Tang
    sql = """
        INSERT INTO "Tang" ("MaTang", "TenTang", "TrangThai")
        VALUES (%s, %s, %s)
    """
    #Biến tham_so gom 3 giá trị đầu vào theo đúng thứ tự 3 dấu %s trong câu VALUES
    tham_so = (ma_tang, ten_tang, trang_thai)
    return thuc_thi_ghi(sql, tham_so)

def sua_tang_db(ma_tang, ten_tang, trang_thai):
    #Đổi TenTang và TrangThai của tầng có mã bằng ma_tang
    sql = """
        UPDATE "Tang"
        SET "TenTang" = %s,
            "TrangThai" = %s
        WHERE "MaTang" = %s
    """
    tham_so = (ten_tang, trang_thai, ma_tang)
    return thuc_thi_ghi(sql, tham_so)
def xoa_tang_db(ma_tang):
    #Xóa dòng tầng có mã bằng ma_tang
    sql = """
        DELETE FROM "Tang"
        WHERE "MaTang" = %s
    """
    return thuc_thi_ghi(sql, (ma_tang,)) #Dấu phẩy trong (ma_tang,) bắt buộc phải có để python hiểu đây là tuple 1 phần tử

def lay_khu_vuc_theo_tang(ma_tang): #Hàm này dùng cho cả màn hình quản lý khu vực lẫn màn màn hình chọn vị trí
    #Lọc lấy danh sách tất cả các phân khu thuộc về một tầng cụ thể, sắp xếp theo MaKV từ nhỏ đến lớn
    sql = """
        SELECT "MaKV", "MaTang", "TenKV", "SucChua", "SoLuongHienTai", "TrangThai"
        FROM "KhuVuc"
        WHERE "MaTang" = %s
        ORDER BY "MaKV" ASC
    """
    return lay_nhieu_dong(sql, (ma_tang,))

def lay_mot_khu_vuc(ma_kv):
    #Tìm thông tin chi tiết của đúng 1 khu vực theo MaKV
    sql = """
        SELECT "MaKV", "MaTang", "TenKV", "SucChua", "SoLuongHienTai", "TrangThai"
        FROM "KhuVuc"
        WHERE "MaKV" = %s
        LIMIT 1
    """
    return lay_mot_dong(sql, (ma_kv,))

def tao_khu_vuc_db(thong_tin_kv):
    #Thêm 1 khu vực mới vào db từ dict thong_tin_kv
    sql = """
        INSERT INTO "KhuVuc" ("MaKV", "MaTang", "TenKV", "SucChua", "SoLuongHienTai", "TrangThai")
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    #để đặt giá trị mặc định
    so_luong_hien_tai = thong_tin_kv.get("SoLuongHienTai", 0)
    trang_thai = thong_tin_kv.get("TrangThai", "CON_CHO")
    tham_so = (
        thong_tin_kv["MaKV"],
        thong_tin_kv["MaTang"],
        thong_tin_kv["TenKV"],
        thong_tin_kv["SucChua"],
        so_luong_hien_tai,
        trang_thai,
    )
    return thuc_thi_ghi(sql, tham_so)

def sua_khu_vuc_db(ma_kv, thong_tin_kv):
    #Cập nhật thông tin cấu hình của khu vực dựa theo ma_kv
    sql = """
        UPDATE "KhuVuc"
        SET "MaTang" = %s,
            "TenKV" = %s,
            "SucChua" = %s,
            "TrangThai" = %s
        WHERE "MaKV" = %s
    """
    tham_so = (
        thong_tin_kv["MaTang"],
        thong_tin_kv["TenKV"],
        thong_tin_kv["SucChua"],
        thong_tin_kv["TrangThai"],
        ma_kv,
    )
    return thuc_thi_ghi(sql, tham_so)

def xoa_khu_vuc_db(ma_kv): #Xóa khu vực có mã bằng ma_kv khỏi bảng KhuVuc
    sql = """
        DELETE FROM "KhuVuc"
        WHERE "MaKV" = %s
    """
    return thuc_thi_ghi(sql, (ma_kv,))

def cap_nhat_so_luong_khu(ma_kv, so_luong_moi, trang_thai_moi):
    #Cập nhật nhanh 2 cột SoLuongHienTai và TrangThai của khu vực
    sql = """
        UPDATE "KhuVuc"
        SET "SoLuongHienTai" = %s,
            "TrangThai" = %s
        WHERE "MaKV" = %s
    """
    tham_so = (so_luong_moi, trang_thai_moi, ma_kv)
    return thuc_thi_ghi(sql, tham_so)