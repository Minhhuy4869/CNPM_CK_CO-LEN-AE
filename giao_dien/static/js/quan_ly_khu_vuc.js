document.addEventListener("DOMContentLoaded", () => {
  const danhSachTangEl = document.getElementById("danhSachTang");
  const txtTenTang = document.getElementById("txtTenTang");
  const btnThemTang = document.getElementById("btnThemTang");
  const btnSuaTang = document.getElementById("btnSuaTang");
  const btnXoaTang = document.getElementById("btnXoaTang");
  const btnThemKhuVuc = document.getElementById("btnThemKhuVuc");
  const tieuDeKhuVucTang = document.getElementById("tieuDeKhuVucTang");
  const bangKhuVucEl = document.getElementById("bangKhuVuc");
  const formKhuVuc = document.getElementById("formKhuVuc");
  const selTangKhuVuc = document.getElementById("selTangKhuVuc");
  const txtMaKV = document.getElementById("txtMaKV");
  const txtTenKV = document.getElementById("txtTenKV");
  const txtSucChua = document.getElementById("txtSucChua");
  const btnLuuKhuVuc = document.getElementById("btnLuuKhuVuc");
  const btnHuyKhuVuc = document.getElementById("btnHuyKhuVuc");

  let dsTang = [];
  let dsKhuVuc = [];
  let maTangDangChon = "";
  let maKVDangSua = "";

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

  function dienFormKhuVuc(kv) {
    if (!kv) {
      maKVDangSua = "";
      txtMaKV.value = "";
      txtTenKV.value = "";
      txtSucChua.value = "";
      if (maTangDangChon) selTangKhuVuc.value = maTangDangChon;
      return;
    }
    maKVDangSua = kv.MaKV ?? kv.ma_kv ?? "";
    selTangKhuVuc.value = kv.MaTang ?? kv.ma_tang ?? maTangDangChon;
    txtMaKV.value = maKVDangSua;
    txtTenKV.value = kv.TenKV ?? kv.ten_kv ?? "";
    txtSucChua.value = kv.SucChua ?? kv.suc_chua ?? "";
  }

  function veGiaoDien() {
    if (!maTangDangChon && dsTang.length) maTangDangChon = dsTang[0].MaTang ?? dsTang[0].ma_tang;
    const tangChon = dsTang.find((t) => (t.MaTang ?? t.ma_tang) === maTangDangChon);
    txtTenTang.value = tangChon ? (tangChon.TenTang ?? tangChon.ten_tang) : "";

    danhSachTangEl.innerHTML = dsTang.length ? dsTang.map((t) => {
      const ma = t.MaTang ?? t.ma_tang;
      const ten = t.TenTang ?? t.ten_tang;
      const tongSC = dsKhuVuc
        .filter((k) => (k.MaTang ?? k.ma_tang) === ma)
        .reduce((s, k) => s + (Number(k.SucChua ?? k.suc_chua) || 0), 0) || (t.SucChua ?? 0);
      return `
        <button type="button" class="ql-the-tang ${ma === maTangDangChon ? "ql-the-tang--dang-chon" : ""}" data-chon-tang="${esc(ma)}">
          <strong>${esc(ten)}</strong>
          <small>Sức chứa: ${tongSC}</small>
        </button>
      `;
    }).join("") : '<div class="trang-thai-rong">Chưa có tầng nào.</div>';

    selTangKhuVuc.innerHTML = dsTang.map((t) => `<option value="${esc(t.MaTang ?? t.ma_tang)}">${esc(t.TenTang ?? t.ten_tang)}</option>`).join("");
    if (maTangDangChon) selTangKhuVuc.value = maTangDangChon;

    tieuDeKhuVucTang.textContent = `Danh sách khu vực - ${tangChon ? (tangChon.TenTang ?? tangChon.ten_tang) : "Tất cả"}`;

    const kvTheoTang = maTangDangChon
      ? dsKhuVuc.filter((k) => (k.MaTang ?? k.ma_tang) === maTangDangChon)
      : dsKhuVuc;

    if (kvTheoTang.length && !kvTheoTang.some((k) => (k.MaKV ?? k.ma_kv) === maKVDangSua)) {
      dienFormKhuVuc(kvTheoTang[0]);
    }

    bangKhuVucEl.innerHTML = kvTheoTang.length ? kvTheoTang.map((k) => {
      const ma = k.MaKV ?? k.ma_kv;
      const chon = ma === maKVDangSua;
      return `
        <tr class="ql-dong-bam ${chon ? "ql-dong-chon" : ""}" data-chon-kv="${esc(ma)}">
          <td class="ql-can-giua" style="color:var(--navy-strong);font-weight:700;">${esc(ma)}</td>
          <td style="color:var(--navy-strong);">${esc(k.TenKV ?? k.ten_kv)}</td>
          <td class="ql-can-giua">${esc(k.SucChua ?? k.suc_chua)}</td>
          <td class="ql-can-giua">
            <button type="button" class="ql-nut-rac" data-xoa-kv="${esc(ma)}" title="Xóa khu vực">🗑</button>
          </td>
        </tr>
      `;
    }).join("") : '<tr><td colspan="4"><div class="trang-thai-rong">Chưa có khu vực trong tầng này.</div></td></tr>';

    danhSachTangEl.querySelectorAll("[data-chon-tang]").forEach((btn) => {
      btn.addEventListener("click", () => {
        maTangDangChon = btn.dataset.chonTang;
        maKVDangSua = "";
        veGiaoDien();
      });
    });

    bangKhuVucEl.querySelectorAll("[data-chon-kv]").forEach((tr) => {
      tr.addEventListener("click", (e) => {
        if (e.target.closest("[data-xoa-kv]")) return;
        const kv = dsKhuVuc.find((x) => (x.MaKV ?? x.ma_kv) === tr.dataset.chonKv);
        if (kv) { dienFormKhuVuc(kv); veGiaoDien(); }
      });
    });

    bangKhuVucEl.querySelectorAll("[data-xoa-kv]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        xoaKhuVuc(btn.dataset.xoaKv);
      });
    });
  }

  async function taiTongQuanTangKV() {
    try {
      const res = await fetch("/api/quan-ly/tang-khu-vuc");
      if (!res.ok) throw new Error("Không thể tải dữ liệu tầng & khu vực.");
      const data = await res.json();
      dsTang = Array.isArray(data) ? data : (data.tang || data.danh_sach_tang || []);
      dsKhuVuc = Array.isArray(data)
        ? data.flatMap((tang) => tang.DanhSachKhuVuc ?? tang.danh_sach_khu_vuc ?? [])
        : (data.khu_vuc || data.danh_sach_khu_vuc || []);
      veGiaoDien();
    } catch (err) {
      hienToast(err.message || "Không thể tải dữ liệu tầng & khu vực.", "loi");
    }
  }

  async function themTang() {
    const tenTang = txtTenTang.value.trim();
    if (!tenTang) return hienToast("Vui lòng nhập tên tầng.", "loi");
    try {
      const res = await fetch("/api/quan-ly/tang", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ TenTang: tenTang })
      });
      const data = await res.json();
      if (!res.ok || data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể thêm tầng.");
      hienToast("Đã thêm tầng mới.", "thanh-cong");
      taiTongQuanTangKV();
    } catch (err) {
      hienToast(err.message || "Lỗi thêm tầng.", "loi");
    }
  }

  async function suaTang() {
    const tenTang = txtTenTang.value.trim();
    if (!maTangDangChon || !tenTang) return hienToast("Chọn tầng và nhập tên mới.", "loi");
    try {
      const res = await fetch(`/api/quan-ly/tang/${encodeURIComponent(maTangDangChon)}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ TenTang: tenTang, TrangThai: "CON_CHO" })
      });
      const data = await res.json();
      if (!res.ok || data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể sửa tầng.");
      hienToast("Đã cập nhật tầng.", "thanh-cong");
      taiTongQuanTangKV();
    } catch (err) {
      hienToast(err.message || "Lỗi sửa tầng.", "loi");
    }
  }

  async function xoaTang() {
    if (!maTangDangChon) return hienToast("Chọn tầng cần xóa.", "loi");
    if (!window.confirm(`Xóa tầng ${txtTenTang.value || maTangDangChon}?`)) return;
    try {
      const res = await fetch(`/api/quan-ly/tang/${encodeURIComponent(maTangDangChon)}`, { method: "DELETE" });
      const data = await res.json();
      if (!res.ok || data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể xóa tầng.");
      maTangDangChon = "";
      hienToast("Đã xóa tầng.", "thanh-cong");
      taiTongQuanTangKV();
    } catch (err) {
      hienToast(err.message || "Lỗi xóa tầng.", "loi");
    }
  }

  async function luuKhuVuc() {
    const payload = {
      MaTang: selTangKhuVuc.value,
      MaKV: txtMaKV.value.trim(),
      TenKV: txtTenKV.value.trim(),
      SucChua: Number(txtSucChua.value)
    };
    btnLuuKhuVuc.disabled = true;
    try {
      const url = maKVDangSua ? `/api/quan-ly/khu-vuc/${encodeURIComponent(maKVDangSua)}` : "/api/quan-ly/khu-vuc";
      const res = await fetch(url, {
        method: maKVDangSua ? "PUT" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (!res.ok || data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể lưu khu vực.");
      hienToast("Đã lưu thông tin khu vực.", "thanh-cong");
      taiTongQuanTangKV();
    } catch (err) {
      hienToast(err.message || "Lỗi lưu khu vực.", "loi");
    } finally {
      btnLuuKhuVuc.disabled = false;
    }
  }

  async function xoaKhuVuc(maKV) {
    if (!window.confirm(`Xóa khu vực ${maKV}?`)) return;
    try {
      const res = await fetch(`/api/quan-ly/khu-vuc/${encodeURIComponent(maKV)}`, { method: "DELETE" });
      const data = await res.json();
      if (!res.ok || data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể xóa khu vực.");
      hienToast("Đã xóa khu vực.", "thanh-cong");
      taiTongQuanTangKV();
    } catch (err) {
      hienToast(err.message || "Lỗi xóa khu vực.", "loi");
    }
  }

  btnThemTang?.addEventListener("click", themTang);
  btnSuaTang?.addEventListener("click", suaTang);
  btnXoaTang?.addEventListener("click", xoaTang);
  btnThemKhuVuc?.addEventListener("click", () => { dienFormKhuVuc(null); txtMaKV.focus(); });
  btnHuyKhuVuc?.addEventListener("click", () => dienFormKhuVuc(null));
  formKhuVuc?.addEventListener("submit", (e) => { e.preventDefault(); luuKhuVuc(); });

  taiTongQuanTangKV();
  window.quanLyKhuVuc = { taiTongQuanTangKV, themTang, suaTang, xoaTang, luuKhuVuc, xoaKhuVuc };
});
