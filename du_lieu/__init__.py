# lấy (import) sẵn các hàm từ các file bên cạnh để các file khác trong dự án dùng cho tiện
from du_lieu.ket_noi_db import (
    mo_ket_noi_db,
    dong_ket_noi_db,
    lay_mot_dong,
    lay_nhieu_dong,
    thuc_thi_ghi,
)
from du_lieu.kho_nhan_vien import (
    tim_nhan_vien_theo_tai_khoan,
    lay_tat_ca_nhan_vien,
    tao_nhan_vien_db,
    sua_nhan_vien_db,
    xoa_nhan_vien_db,
    lay_phan_cong_theo_nv,
    luu_phan_cong_tang,
)
from du_lieu.kho_khu_vuc import (
    lay_tat_ca_tang,
    tao_tang_db,
    sua_tang_db,
    xoa_tang_db,
    lay_khu_vuc_theo_tang,
    lay_mot_khu_vuc,
    tao_khu_vuc_db,
    sua_khu_vuc_db,
    xoa_khu_vuc_db,
    cap_nhat_so_luong_khu,
)
from du_lieu.kho_luot_gui import (
    tim_xe_theo_bien_so,
    tao_xe_db,
    lay_luot_gui_dang_cho_khu,
    tao_luot_gui_db,
    gan_khu_va_thu_tu_luot_gui,
    tim_luot_gui_theo_bien_so_gan_dung,
    lay_luot_gui_dang_gui_theo_xe,
    xoa_luot_gui_db,
    cap_nhat_xe_ra_db,
)
from du_lieu.kho_gia_bao_cao import (
    lay_danh_sach_don_gia,
    lay_don_gia_theo_loai,
    sua_don_gia_db,
    lay_du_lieu_luot_gui_bao_cao,
)