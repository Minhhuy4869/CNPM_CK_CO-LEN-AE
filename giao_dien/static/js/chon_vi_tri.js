document.addEventListener("DOMContentLoaded", () => {
  const btnChonTang = document.getElementById("btnChonTang");
  const theXeVuaQuet = document.getElementById("theXeVuaQuet");
  const bienSoXeVuaQuet = document.getElementById("bienSoXeVuaQuet");
  const gioXeVuaQuet = document.getElementById("gioXeVuaQuet");
  const trangThaiXeCho = document.getElementById("trangThaiXeCho");
  const txtDaChonKhu = document.getElementById("txtDaChonKhu");
  const luoiPhanKhu = document.getElementById("luoiPhanKhu");
  const btnXacNhanXepKhu = document.getElementById("btnXacNhanXepKhu");

  let dsKhuHienTai = [];
  let maKVDangChon = "";
  let luotGuiDangCho = null;

  function esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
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

  function veLuoiPhanKhu() {
    if (!dsKhuHienTai.length) {
      luoiPhanKhu.innerHTML = '<div class="trang-thai-rong">Chưa có khu vực để hiển thị.</div>';
      return;
    }

    luoiPhanKhu.innerHTML = dsKhuHienTai.map((khu) => {
      const maKV = khu.MaKV ?? khu.ma_kv ?? "";
      const tenKV = khu.TenKV ?? khu.ten_kv ?? maKV;
      const trangThai = String(khu.TrangThai ?? khu.trang_thai ?? "CON_CHO").toUpperCase();
      const laFull = /DAY|FULL/.test(trangThai);
      const laDongCua = /DONG_CUA|BAO_TRI|CLOSED/.test(trangThai);
      const dangChon = !laFull && !laDongCua && maKV === maKVDangChon;
      const sucChua = Number(khu.SucChua ?? khu.suc_chua ?? 40);
      const soLuong = Number(khu.SoLuongHienTai ?? khu.so_luong_hien_tai ?? 0);
      const conTrong = Number(khu.ChoTrong ?? khu.ConTrong ?? khu.con_trong ?? Math.max(0, sucChua - soLuong));

      let lop = "nv-the-khu";
      let nhanTT = "Còn trống";
      if (laFull) { lop += " nv-the-khu--full"; nhanTT = "FULL"; }
      else if (laDongCua) { lop += " nv-the-khu--dong-cua"; nhanTT = "Đóng cửa"; }
      else if (dangChon) { lop += " nv-the-khu--dang-chon"; nhanTT = "Đang chọn"; }

      const moTaCho = (laFull || laDongCua) ? `0/${sucChua} chỗ trống` : `Còn ${conTrong}/${sucChua} chỗ trống`;
      return `
        <button type="button" class="${lop}" data-ma-kv="${esc(maKV)}" ${(laFull || laDongCua) ? "disabled" : ""}>
          <div class="nv-the-khu-dau">
            <span class="nv-ten-khu">${esc(tenKV)}</span>
            <span class="nv-trang-thai-khu">${esc(nhanTT)}</span>
          </div>
          <div class="nv-cho-trong">
            <span class="nv-cham-khu"></span>
            <span>${esc(moTaCho)}</span>
          </div>
        </button>
      `;
    }).join("");

    luoiPhanKhu.querySelectorAll("[data-ma-kv]:not([disabled])").forEach((btn) => {
      btn.addEventListener("click", () => chonPhanKhu(btn.dataset.maKv));
    });

    const khuChon = dsKhuHienTai.find((k) => (k.MaKV ?? k.ma_kv) === maKVDangChon);
    if (txtDaChonKhu) {
      txtDaChonKhu.textContent = khuChon
        ? `📍 Đã chọn: ${khuChon.TenTang ?? "Tầng B"} - ${khuChon.TenKV ?? khuChon.MaKV}`
        : "📍 Chưa chọn phân khu";
    }
  }

  function chonPhanKhu(maKV) {
    maKVDangChon = maKV;
    veLuoiPhanKhu();
  }

  async function taiDanhSachKhu() {
    luoiPhanKhu.innerHTML = '<div class="trang-thai-rong">Đang tải danh sách khu vực...</div>';
    try {
      const maTang = btnChonTang?.dataset.maTang || "";
      const url = maTang ? `/api/khu-vuc/theo-tang?MaTang=${encodeURIComponent(maTang)}` : "/api/khu-vuc/theo-tang";
      const res = await fetch(url);
      if (!res.ok) throw new Error("Không thể tải danh sách khu vực.");
      const data = await res.json();
      dsKhuHienTai = Array.isArray(data) ? data : (data.khu_vuc || data.danh_sach || []);
      if (!maKVDangChon) {
        const khaDung = dsKhuHienTai.find((k) => !/DAY|FULL|DONG_CUA|BAO_TRI/i.test(String(k.TrangThai ?? "")));
        if (khaDung) maKVDangChon = khaDung.MaKV ?? khaDung.ma_kv ?? "";
      }
      veLuoiPhanKhu();
    } catch (err) {
      luoiPhanKhu.innerHTML = '<div class="trang-thai-rong">Không thể tải khu vực.</div>';
      hienToast(err.message || "Không tải được danh sách khu.", "loi");
    }
  }

  async function taiXeDangCho() {
    try {
      const res = await fetch("/api/xe-vao/khoa-quet");
      if (!res.ok) throw new Error("Không thể tải trạng thái xe chờ.");
      const data = await res.json();
      luotGuiDangCho = data.xe_cho?.MaLG ? data.xe_cho : null;

      if (luotGuiDangCho) {
        theXeVuaQuet.hidden = false;
        trangThaiXeCho.hidden = true;
        bienSoXeVuaQuet.textContent = luotGuiDangCho.BienSo || "Không có biển số";
        const thoiGian = luotGuiDangCho.ThoiGianVao ? new Date(luotGuiDangCho.ThoiGianVao) : null;
        const gio = thoiGian && !Number.isNaN(thoiGian.getTime())
          ? new Intl.DateTimeFormat("vi-VN", { hour: "2-digit", minute: "2-digit" }).format(thoiGian)
          : "";
        gioXeVuaQuet.textContent = gio ? `Vào ${gio}` : "";
        btnXacNhanXepKhu.disabled = false;
      } else {
        theXeVuaQuet.hidden = true;
        trangThaiXeCho.hidden = false;
        trangThaiXeCho.textContent = "Không có xe đang chờ xếp khu.";
        btnXacNhanXepKhu.disabled = true;
      }
    } catch (err) {
      luotGuiDangCho = null;
      theXeVuaQuet.hidden = true;
      trangThaiXeCho.hidden = false;
      trangThaiXeCho.textContent = "Không thể tải trạng thái xe chờ.";
      btnXacNhanXepKhu.disabled = true;
      hienToast(err.message || "Không thể tải trạng thái xe chờ.", "loi");
    }
  }

  async function xacNhanXepKhu() {
    if (!maKVDangChon) return hienToast("Vui lòng chọn một phân khu còn trống.", "loi");
    const maLG = luotGuiDangCho?.MaLG;
    if (!maLG) return hienToast("Không có xe đang chờ xếp khu.", "loi");
    btnXacNhanXepKhu.disabled = true;
    try {
      const res = await fetch("/api/khu-vuc/chon-xe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ MaLG: maLG, MaKV: maKVDangChon })
      });
      const data = await res.json();
      if (!res.ok || data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể xếp khu.");
      hienToast(data.thong_bao || "Đã xác nhận vị trí đỗ xe.", "thanh-cong");
      taiDanhSachKhu();
      taiXeDangCho();
    } catch (err) {
      hienToast(err.message || "Lỗi xác nhận vị trí.", "loi");
    } finally {
      btnXacNhanXepKhu.disabled = false;
    }
  }

  btnChonTang?.addEventListener("click", taiDanhSachKhu);
  btnXacNhanXepKhu?.addEventListener("click", xacNhanXepKhu);
  taiDanhSachKhu();
  taiXeDangCho();

  window.chonViTri = { taiDanhSachKhu, taiXeDangCho, chonPhanKhu, xacNhanXepKhu };
});
