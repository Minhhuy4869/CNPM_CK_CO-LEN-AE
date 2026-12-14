document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("formNhanVien");
  const cheDo = document.getElementById("cheDoNhanVien");
  const txtMaNV = document.getElementById("txtMaNV");
  const txtHoTen = document.getElementById("txtHoTen");
  const txtSDT = document.getElementById("txtSDT");
  const txtTaiKhoan = document.getElementById("txtTaiKhoan");
  const txtMatKhau = document.getElementById("txtMatKhau");
  const selVaiTro = document.getElementById("selVaiTro");
  const selTangPhuTrach = document.getElementById("selTangPhuTrach");
  const btnLuu = document.getElementById("btnLuuNhanVien");
  const btnHuy = document.getElementById("btnHuyNhanVien");
  const bangNV = document.getElementById("bangNhanVien");

  let dsNhanVien = [];
  let maNVDangSua = "";

  function esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function tenVaiTro(ma) {
    return { NHAN_VIEN_TRUC: "Nhân viên trực", NHAN_VIEN_TUAN: "Nhân viên tuần", QUAN_LY: "Quản lý" }[ma] || ma;
  }

  function hienToast(noiDung, loai = "") {
    const vung = document.getElementById("vungToast");
    if (!vung) return;
    const t = document.createElement("div");
    t.className = `toast ${loai ? "toast--" + loai : ""}`.trim();
    t.textContent = noiDung;
    vung.appendChild(t);
    setTimeout(() => t.remove(), 3500);
  }

  async function docPhanHoiJson(res) {
    if (!res.ok) throw new Error(`Yêu cầu thất bại (HTTP ${res.status}).`);
    const contentType = res.headers.get("Content-Type") || "";
    if (!contentType.includes("application/json")) {
      throw new Error("Máy chủ không trả dữ liệu JSON hợp lệ.");
    }
    return res.json();
  }

  function resetFormNV() {
    form.reset();
    maNVDangSua = "";
    txtMaNV.readOnly = false;
    cheDo.textContent = "Chế độ: Thêm mới nhân viên";
  }

  function chonSuaNV(maNV) {
    const nv = dsNhanVien.find((x) => String(x.MaNV ?? x.ma_nv) === String(maNV));
    if (!nv) return;
    maNVDangSua = nv.MaNV ?? nv.ma_nv;
    txtMaNV.value = maNVDangSua;
    txtMaNV.readOnly = true;
    txtHoTen.value = nv.HoTen ?? nv.ho_ten ?? "";
    txtSDT.value = nv.SDT ?? nv.SoDienThoai ?? nv.so_dien_thoai ?? "";
    txtTaiKhoan.value = nv.TaiKhoan ?? nv.tai_khoan ?? "";
    txtMatKhau.value = "";
    selVaiTro.value = nv.VaiTro ?? nv.vai_tro ?? "NHAN_VIEN_TRUC";
    selTangPhuTrach.value = nv.MaTang ?? nv.ma_tang ?? "TA";
    cheDo.textContent = `Chế độ: Chỉnh sửa (${maNVDangSua})`;
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function xoaNhanVien(maNV) {
    if (!window.confirm(`Bạn có chắc muốn xóa nhân viên ${maNV}?`)) return;
    try {
      const res = await fetch(`/api/quan-ly/nhan-vien/${encodeURIComponent(maNV)}`, { method: "DELETE" });
      const data = await docPhanHoiJson(res);
      if (data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể xóa nhân viên.");
      hienToast("Đã xóa nhân viên.", "thanh-cong");
      taiDanhSachNV();
    } catch (err) {
      hienToast(err.message || "Lỗi xóa nhân viên.", "loi");
    }
  }

  async function taiDanhSachNV() {
    bangNV.innerHTML = '<tr><td colspan="6"><div class="trang-thai-rong">Đang tải danh sách...</div></td></tr>';
    try {
      const res = await fetch("/api/quan-ly/nhan-vien");
      const data = await docPhanHoiJson(res);
      dsNhanVien = Array.isArray(data) ? data : (data.nhan_vien || data.danh_sach || []);
      bangNV.innerHTML = dsNhanVien.length ? dsNhanVien.map((nv) => {
        const ma = nv.MaNV ?? nv.ma_nv ?? "";
        return `
          <tr>
            <td><strong>${esc(ma)}</strong></td>
            <td>${esc(nv.HoTen ?? nv.ho_ten)}</td>
            <td style="color:#4a658a;">${esc(nv.SDT ?? nv.SoDienThoai ?? nv.so_dien_thoai ?? "—")}</td>
            <td><strong style="color:var(--navy);">${esc(tenVaiTro(nv.VaiTro ?? nv.vai_tro))}</strong></td>
            <td style="color:#1e4e8c;">${esc(nv.MaTang ?? nv.ma_tang ?? "—")}</td>
            <td class="ql-can-giua">
              <div class="ql-thao-tac">
                <button class="nut nut--xanh-nhat nut--nho" type="button" data-sua-nv="${esc(ma)}">Sửa</button>
                <button class="nut nut--vien nut--nho" type="button" data-xoa-nv="${esc(ma)}">Xóa</button>
              </div>
            </td>
          </tr>
        `;
      }).join("") : '<tr><td colspan="6"><div class="trang-thai-rong">Chưa có nhân viên nào.</div></td></tr>';

      bangNV.querySelectorAll("[data-sua-nv]").forEach((btn) => {
        btn.addEventListener("click", () => chonSuaNV(btn.dataset.suaNv));
      });
      bangNV.querySelectorAll("[data-xoa-nv]").forEach((btn) => {
        btn.addEventListener("click", () => xoaNhanVien(btn.dataset.xoaNv));
      });
    } catch (err) {
      bangNV.innerHTML = `<tr><td colspan="6"><div class="trang-thai-rong">${esc(err.message)}</div></td></tr>`;
    }
  }

  async function luuNhanVien() {
    if (!maNVDangSua && !txtMatKhau.value.trim()) {
      hienToast("Vui lòng nhập mật khẩu cho nhân viên mới.", "loi");
      return;
    }
    const payload = {
      MaNV: txtMaNV.value.trim(),
      HoTen: txtHoTen.value.trim(),
      SoDienThoai: txtSDT.value.trim(),
      TaiKhoan: txtTaiKhoan.value.trim(),
      VaiTro: selVaiTro.value,
      MaTang: selTangPhuTrach.value
    };
    if (txtMatKhau.value) payload.MatKhau = txtMatKhau.value;

    btnLuu.disabled = true;
    try {
      const url = maNVDangSua ? `/api/quan-ly/nhan-vien/${encodeURIComponent(maNVDangSua)}` : "/api/quan-ly/nhan-vien";
      const res = await fetch(url, {
        method: maNVDangSua ? "PUT" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await docPhanHoiJson(res);
      if (data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể lưu nhân viên.");
      hienToast(maNVDangSua ? "Đã cập nhật nhân viên." : "Đã thêm nhân viên mới.", "thanh-cong");
      resetFormNV();
      taiDanhSachNV();
    } catch (err) {
      hienToast(err.message || "Lỗi lưu nhân viên.", "loi");
    } finally {
      btnLuu.disabled = false;
    }
  }

  form?.addEventListener("submit", (e) => {
    e.preventDefault();
    luuNhanVien();
  });
  btnHuy?.addEventListener("click", resetFormNV);

  taiDanhSachNV();
  window.quanLyNhanVien = { taiDanhSachNV, luuNhanVien, chonSuaNV, xoaNhanVien, resetFormNV };
});
