from datetime import datetime, timedelta
import csv
from io import BytesIO, StringIO

from flask import Flask, jsonify, redirect, render_template, request, session, url_for, send_file

from config import cau_hinh
from nghiep_vu.xac_thuc_xu_ly import dang_nhap_he_thong
from nghiep_vu.dieu_hanh_bai_xu_ly import (
    quet_bien_so_xe,
    lay_trang_thai_khoa_quet,
    luu_xe_vao,
    kiem_tra_xe_ra,
    hoan_tat_xe_ra,
    lay_khu_vuc_de_chon,
    lay_tat_ca_khu_vuc_de_chon,
    chon_khu_cho_xe,
    tim_kiem_xe,
    don_du_lieu_cuoi_ngay,
)
from nghiep_vu.quan_tri_xu_ly import (
    lay_danh_sach_nv,
    them_nv,
    sua_nv,
    xoa_nv,
    lay_tong_quan_tang_kv,
    them_tang_moi,
    sua_tang_moi,
    xoa_tang_moi,
    them_khu_moi,
    sua_khu_moi,
    xoa_khu_moi,
    lay_bang_gia,
    luu_muc_gia,
    tong_hop_doanh_thu,
    tong_hop_luu_luong,
    xuat_bao_cao,
)

app = Flask(
    __name__,
    template_folder="giao_dien/templates",
    static_folder="giao_dien/static",
)
app.secret_key = cau_hinh.SECRET_KEY


def lay_du_lieu():
    data = request.get_json(silent=True)
    if data:
        return data
    return request.form.to_dict()

def _phan_hoi_neu_khong_co_quyen_quan_ly(api=False):
    if session.get("VaiTro") == "QUAN_LY":
        return None
    if api:
        if not session.get("MaNV"):
            return jsonify({"thong_bao": "Vui lòng đăng nhập."}), 401
        return jsonify({"thong_bao": "Bạn không có quyền quản lý."}), 403
    if not session.get("MaNV"):
        return redirect(url_for("trang_dang_nhap"))
    return "Bạn không có quyền quản lý.", 403


# --- CÁC ROUTE TRANG ---

@app.route("/")
def trang_chu():
    vai_tro = session.get("VaiTro")
    if vai_tro == "NHAN_VIEN_TRUC":
        return redirect(url_for("trang_quet_bien_so"))
    if vai_tro == "NHAN_VIEN_TUAN":
        return redirect(url_for("trang_chon_vi_tri"))
    if vai_tro == "QUAN_LY":
        return redirect(url_for("trang_bao_cao"))
    return redirect(url_for("trang_dang_nhap"))


@app.route("/dang-nhap")
def trang_dang_nhap():
    return render_template("dang_nhap.html")


@app.route("/dang-xuat", methods=["GET", "POST"])
def dang_xuat():
    session.clear()
    return redirect(url_for("trang_dang_nhap"))


@app.route("/nhan-vien/quet-bien-so")
def trang_quet_bien_so():
    return render_template("nhan_vien/quet_bien_so.html")


@app.route("/nhan-vien/xe-ra")
def trang_xe_ra():
    return render_template("nhan_vien/xe_ra.html")


@app.route("/nhan-vien/chon-vi-tri")
def trang_chon_vi_tri():
    return render_template("nhan_vien/chon_vi_tri.html")


@app.route("/nhan-vien/tim-kiem-xe")
def trang_tim_kiem_xe():
    return render_template("nhan_vien/tim_kiem_xe.html")


@app.route("/quan-ly/bao-cao")
def trang_bao_cao():
    hom_nay = datetime.now().date()
    dau_tuan = hom_nay - timedelta(days=hom_nay.weekday())
    cac_khu_vuc = [
        khu_vuc
        for tang in lay_tong_quan_tang_kv()
        for khu_vuc in tang.get("DanhSachKhuVuc", [])
    ]
    return render_template(
        "quan_ly/bao_cao.html",
        ngay_bat_dau=dau_tuan.isoformat(),
        ngay_ket_thuc=hom_nay.isoformat(),
        cac_khu_vuc=cac_khu_vuc,
    )


@app.route("/quan-ly/nhan-vien")
def trang_quan_ly_nhan_vien():
    phan_hoi = _phan_hoi_neu_khong_co_quyen_quan_ly()
    if phan_hoi is not None:
        return phan_hoi
    return render_template("quan_ly/quan_ly_nhan_vien.html")


@app.route("/quan-ly/khu-vuc")
def trang_quan_ly_khu_vuc():
    return render_template("quan_ly/quan_ly_khu_vuc.html")


@app.route("/quan-ly/dinh-gia")
def trang_dinh_gia():
    return render_template("quan_ly/dinh_gia.html")


# --- CÁC ROUTE API ---

@app.route("/api/dang-nhap", methods=["POST"])
def api_dang_nhap():
    data = lay_du_lieu()
    ket_qua = dang_nhap_he_thong(
        data.get("TaiKhoan", ""),
        data.get("MatKhau", ""),
        data.get("VaiTro"),
    )
    if ket_qua.get("thanh_cong") and ket_qua.get("nhan_vien"):
        nv = ket_qua["nhan_vien"]
        session["MaNV"] = nv.get("MaNV")
        session["HoTen"] = nv.get("HoTen")
        session["VaiTro"] = nv.get("VaiTro")
        session["MaTang"] = nv.get("MaTang")
    return jsonify(ket_qua)


@app.route("/api/xe-vao/quet", methods=["POST"])
def api_xe_vao_quet():
    anh = request.files.get("anh") or lay_du_lieu().get("anh")
    return jsonify(quet_bien_so_xe(anh))


@app.route("/api/xe-vao/khoa-quet", methods=["GET"])
def api_xe_vao_khoa_quet():
    return jsonify(lay_trang_thai_khoa_quet())


@app.route("/api/xe-vao/luu", methods=["POST"])
def api_xe_vao_luu():
    data = lay_du_lieu()
    return jsonify(
        luu_xe_vao(
            data.get("BienSo", ""),
            data.get("LoaiXe", ""),
            data.get("MaNV") or session.get("MaNV", ""),
            data.get("ThoiGianVao"),
        )
    )


@app.route("/api/xe-ra/quet", methods=["POST"])
def api_xe_ra_quet():
    data = lay_du_lieu()
    anh = request.files.get("anh") or data.get("anh")
    ket_qua_ai = quet_bien_so_xe(anh) if anh is not None else None
    bien_so = data.get("BienSo") or (ket_qua_ai.get("bien_so_chuan", "") if ket_qua_ai else "")
    thong_tin_ra = kiem_tra_xe_ra(bien_so, data.get("ThoiGianRa"))
    return jsonify({"nhan_dien": ket_qua_ai, "thong_tin_ra": thong_tin_ra})


@app.route("/api/xe-ra/xac-nhan", methods=["POST"])
def api_xe_ra_xac_nhan():
    data = lay_du_lieu()
    return jsonify(
        hoan_tat_xe_ra(
            data.get("BienSo", ""),
            data.get("LoaiXe", ""),
            data.get("SoTienThu", 0),
            data.get("MaLG"),
            data.get("ThoiGianRa"),
        )
    )


@app.route("/api/khu-vuc/theo-tang", methods=["GET"])
def api_khu_vuc_theo_tang():
    ma_tang = request.args.get("MaTang") or session.get("MaTang")
    return jsonify(lay_khu_vuc_de_chon(ma_tang))


@app.route("/api/khu-vuc/tat-ca", methods=["GET"])
def api_tat_ca_khu_vuc():
    return jsonify(lay_tat_ca_khu_vuc_de_chon())


@app.route("/api/khu-vuc/chon-xe", methods=["POST"])
def api_khu_vuc_chon_xe():
    data = lay_du_lieu()
    return jsonify(
        chon_khu_cho_xe(
            data.get("MaLG", ""),
            data.get("MaKV", ""),
            data.get("MaNV") or session.get("MaNV", ""),
        )
    )


@app.route("/api/xe/tim-kiem", methods=["GET"])
def api_xe_tim_kiem():
    tu_khoa = request.args.get("BienSo", "")
    ma_kv = request.args.get("MaKV")
    return jsonify(tim_kiem_xe(tu_khoa, ma_kv))


@app.route("/api/quan-ly/nhan-vien", methods=["GET", "POST"])
def api_quan_ly_nhan_vien():
    phan_hoi = _phan_hoi_neu_khong_co_quyen_quan_ly(api=True)
    if phan_hoi is not None:
        return phan_hoi
    if request.method == "GET":
        return jsonify(lay_danh_sach_nv())
    return jsonify(them_nv(lay_du_lieu()))


@app.route("/api/quan-ly/nhan-vien/<ma_nv>", methods=["PUT", "DELETE"])
def api_quan_ly_nhan_vien_chi_tiet(ma_nv):
    phan_hoi = _phan_hoi_neu_khong_co_quyen_quan_ly(api=True)
    if phan_hoi is not None:
        return phan_hoi
    if request.method == "PUT":
        return jsonify(sua_nv(ma_nv, lay_du_lieu()))
    return jsonify(xoa_nv(ma_nv))


@app.route("/api/quan-ly/tang-khu-vuc", methods=["GET"])
def api_tong_quan_tang_kv():
    return jsonify(lay_tong_quan_tang_kv())


@app.route("/api/quan-ly/tang", methods=["POST"])
def api_them_tang():
    data = lay_du_lieu()
    return jsonify(them_tang_moi(data.get("TenTang", "")))


@app.route("/api/quan-ly/tang/<ma_tang>", methods=["PUT", "DELETE"])
def api_tang_chi_tiet(ma_tang):
    if request.method == "PUT":
        data = lay_du_lieu()
        return jsonify(
            sua_tang_moi(
                ma_tang,
                data.get("TenTang", ""),
                data.get("TrangThai", "CON_CHO"),
            )
        )
    return jsonify(xoa_tang_moi(ma_tang))


@app.route("/api/quan-ly/khu-vuc", methods=["POST"])
def api_them_khu_vuc():
    return jsonify(them_khu_moi(lay_du_lieu()))


@app.route("/api/quan-ly/khu-vuc/<ma_kv>", methods=["PUT", "DELETE"])
def api_khu_vuc_chi_tiet(ma_kv):
    if request.method == "PUT":
        return jsonify(sua_khu_moi(ma_kv, lay_du_lieu()))
    return jsonify(xoa_khu_moi(ma_kv))


@app.route("/api/quan-ly/dinh-gia", methods=["GET", "PUT", "POST"])
def api_dinh_gia():
    if request.method == "GET":
        return jsonify(lay_bang_gia())
    data = lay_du_lieu()
    return jsonify(luu_muc_gia(data.get("MaDG", ""), data.get("MucGia", 0)))


@app.route("/api/quan-ly/bao-cao", methods=["GET"])
def api_bao_cao():
    bo_loc_doanh_thu = {
        "LoaiXe": request.args.get("loai_xe") or "",
        "tu_ngay": request.args.get("tu_ngay_doanh_thu"),
        "den_ngay": request.args.get("den_ngay_doanh_thu"),
    }
    bo_loc_luu_luong = {
        "MaKV": request.args.get("khu_vuc") or "",
        "tu_ngay": request.args.get("tu_ngay_luu_luong"),
        "den_ngay": request.args.get("den_ngay_luu_luong"),
    }
    return jsonify(
        {
            "doanh_thu": tong_hop_doanh_thu(bo_loc_doanh_thu),
            "luu_luong": tong_hop_luu_luong(bo_loc_luu_luong),
        }
    )


@app.route("/api/quan-ly/bao-cao/xuat", methods=["GET", "POST"])
def api_xuat_bao_cao():
    bo_loc = request.args.to_dict()
    bo_loc["LoaiXe"] = request.args.get("loai_xe") or request.args.get("LoaiXe") or ""
    bo_loc["MaKV"] = request.args.get("khu_vuc") or request.args.get("ma_kv") or request.args.get("MaKV") or ""
    bo_loc["TenKV"] = request.args.get("TenKV") or ""
    if request.args.get("tuan"):
        bo_loc["ky"] = "TUAN"
    bo_loc.update(lay_du_lieu())
    loai = (bo_loc.get("loai_bao_cao") or "doanh_thu").lower()
    ket_qua = xuat_bao_cao(loai, "csv", bo_loc)
    du_lieu = ket_qua["du_lieu"]
    buffer = BytesIO()
    noi_dung = StringIO(newline="")
    ten_loai = "doanh_thu" if loai in ("doanh_thu", "DOANH_THU") else "luu_luong"

    if ten_loai == "doanh_thu":
        writer = csv.writer(noi_dung)
        writer.writerow(["Ngay", "LoaiXe", "DoanhThu"])
        for dong in du_lieu.get("bieu_do_duong", []):
            writer.writerow([dong.get("ngay", ""), "", dong.get("doanh_thu", 0)])
        writer.writerow([])
        writer.writerow(["LoaiXe", "DoanhThu"])
        for loai_xe, doanh_thu in du_lieu.get("bieu_do_tron", {}).items():
            writer.writerow([loai_xe, doanh_thu])
        writer.writerow([])
        writer.writerow(["TongDoanhThu", du_lieu.get("tong_doanh_thu", 0)])
    else:
        writer = csv.writer(noi_dung)
        writer.writerow(["TongXeVao", du_lieu.get("tong_xe_vao", 0)])
        writer.writerow(["TongXeRa", du_lieu.get("tong_xe_ra", 0)])
        writer.writerow([])
        writer.writerow(["KhungGio", "XeVao", "XeRa"])
        for khung_gio, dong in du_lieu.get("theo_khung_gio", {}).items():
            writer.writerow([khung_gio, dong.get("xe_vao", 0), dong.get("xe_ra", 0)])
        writer.writerow([])
        writer.writerow(["MaTang", "MaKV", "TenKV", "LuotVao", "LuotRa"])
        for dong in du_lieu.get("theo_khu_vuc", []):
            writer.writerow([
                dong.get("MaTang", ""),
                dong.get("MaKV", ""),
                dong.get("TenKV", ""),
                dong.get("luot_vao", 0),
                dong.get("luot_ra", 0),
            ])

    buffer.write(("\ufeff" + noi_dung.getvalue()).encode("utf-8"))
    buffer.seek(0)
    ngay = datetime.now().strftime("%Y%m%d_%H%M%S")
    ten_file = f"bao_cao_{ten_loai}_{ngay}.csv"
    return send_file(
        buffer,
        mimetype="text/csv; charset=utf-8",
        as_attachment=True,
        download_name=ten_file,
    )


@app.route("/api/he-thong/don-cuoi-ngay", methods=["POST"])
def api_don_cuoi_ngay():
    return jsonify(don_du_lieu_cuoi_ngay())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
