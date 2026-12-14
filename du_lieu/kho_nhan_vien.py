from du_lieu.ket_noi_db import lay_mot_dong, lay_nhieu_dong, thuc_thi_ghi

def tim_nhan_vien_theo_tai_khoan(tai_khoan):
    #Chỉ lấy đúng 6 cột này từ bảng NhanVien, where là điều kiện lọc, limit 1 là chỉ lấy tối đa 1 dòng đầu tiên tìm được
    sql = """
        SELECT "MaNV", "HoTen", "SDT", "TaiKhoan", "MatKhau", "VaiTro"
        FROM "NhanVien"
        WHERE "TaiKhoan" = %s
        LIMIT 1
    """
    return lay_mot_dong(sql, (tai_khoan,))
def lay_tat_ca_nhan_vien(): #không có tham số đầu vào vì lấy toàn bộ danh sách nhân viên
    sql = """
        SELECT "MaNV", "HoTen", "SDT", "TaiKhoan", "VaiTro"
        FROM "NhanVien"
        ORDER BY "MaNV" ASC
    """
    #order by là sắp xếp danh sách tăng dần theo mã nv
    return lay_nhieu_dong(sql) #trả về list[dict]

def tao_nhan_vien_db(thong_tin_nv): #thong_tin_nv là một dict
    # thêm 1 dòng mới vào bảng NhanVien với 6 giá trị
    sql = """
        INSERT INTO "NhanVien" ("MaNV", "HoTen", "SDT", "TaiKhoan", "MatKhau", "VaiTro")
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    #gom thành một tuple
    tham_so = (
        thong_tin_nv["MaNV"],
        thong_tin_nv["HoTen"],
        thong_tin_nv["SDT"],
        thong_tin_nv["TaiKhoan"],
        thong_tin_nv["MatKhau"],
        thong_tin_nv["VaiTro"],
    )
    return thuc_thi_ghi(sql, tham_so)
def sua_nhan_vien_db(ma_nv, thong_tin_nv):
    # Cập nhật 5 cột thông tin cho đúng dòng có MaNV bằng ma_nv
    sql = """
        UPDATE "NhanVien"
        SET "HoTen" = %s,
            "SDT" = %s,
            "TaiKhoan" = %s,
            "MatKhau" = COALESCE(%s, "MatKhau"),
            "VaiTro" = %s
        WHERE "MaNV" = %s
    """
    tham_so = (
        thong_tin_nv["HoTen"],
        thong_tin_nv["SDT"],
        thong_tin_nv["TaiKhoan"],
        thong_tin_nv["MatKhau"],
        thong_tin_nv["VaiTro"],
        ma_nv,
    )
    return thuc_thi_ghi(sql, tham_so) #trả về true hoặc false

def xoa_nhan_vien_db(ma_nv):
    #Xóa dòng nhân viên có mã trùng với ma_nv
    sql = """
        DELETE FROM "NhanVien"
        WHERE "MaNV" = %s
    """
    return thuc_thi_ghi(sql, (ma_nv,))

def lay_phan_cong_theo_nv(ma_nv):
    #Đọc bảng PhanCong để lấy tầng phụ trách của 1 nhân viên theo MaNV, sắp xếp giảm dần theo ngày bắt đầu
    sql = """
        SELECT "MaPC", "MaNV", "MaTang", "NgayBatDau", "NgayKetThuc"
        FROM "PhanCong"
        WHERE "MaNV" = %s
        ORDER BY "NgayBatDau" DESC
    """
    return lay_nhieu_dong(sql, (ma_nv,))

def luu_phan_cong_tang(thong_tin_pc): # thong_tin_pc là dict chứa thông tin 1 lần phân công
    sql = """
        INSERT INTO "PhanCong" ("MaPC", "MaNV", "MaTang", "NgayBatDau", "NgayKetThuc")
        VALUES (%s, %s, %s, %s, %s)
    """
    tham_so = (
        thong_tin_pc["MaPC"],
        thong_tin_pc["MaNV"],
        thong_tin_pc["MaTang"],
        thong_tin_pc["NgayBatDau"],
        thong_tin_pc["NgayKetThuc"],
    )
    return thuc_thi_ghi(sql, tham_so)