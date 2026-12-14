document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("formTimKiemXe");
  const txtBienSo = document.getElementById("txtBienSoTimKiem");
  const selKhuVuc = document.getElementById("selKhuVucNho");
  const danhSachEl = document.getElementById("danhSachXeKhop");
  const thanhKhuVuc = document.getElementById("thanhKhuVuc");
  const ghimViTri = document.getElementById("ghimViTri");
  const vachViTriHop = document.getElementById("vachViTriHop");
  const tieuDeKhuKhop = document.getElementById("tieuDeKhuKhop");
  const soXeKhop = document.getElementById("soXeKhop");

  let dsXeHienTai = [];
  let dsKhuVuc = [];
  let viTriDangChon = 0;

  function esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function layThuTuViTri(xe, idx) {
    const giaTri = xe.ThuTuViTri ?? xe.thu_tu_vi_tri;
    if (giaTri !== undefined && giaTri !== null && giaTri !== "") {
      const soTrucTiep = Number(giaTri);
      if (Number.isFinite(soTrucTiep) && soTrucTiep > 0) return soTrucTiep;
    }

    const maViTri = xe.MaViTri ?? xe.ma_vi_tri ?? xe.ViTri ?? xe.vi_tri ?? "";
    const so = parseInt(String(maViTri).replace(/\D/g, ""), 10);
    return Number.isFinite(so) && so > 0 ? so : (idx * 10 + 10);
  }

  function layMaViTri(xe, idx) {
    const maCoSan = xe.MaViTri ?? xe.ma_vi_tri ?? xe.ViTri ?? xe.vi_tri;
    if (maCoSan) return String(maCoSan).startsWith("#") ? String(maCoSan) : `#${maCoSan}`;
    return `#${String(layThuTuViTri(xe, idx)).padStart(2, "0")}`;
  }

  function capNhatTieuDeKhu(dsXe) {
    const xeDangChon = dsXe[viTriDangChon] || dsXe[0];
    const khuDangChon = xeDangChon || dsKhuVuc.find(
      (khu) => (khu.MaKV ?? khu.ma_kv) === selKhuVuc.value
    );

    if (!khuDangChon) {
      tieuDeKhuKhop.textContent = "Tất cả khu vực";
      return;
    }

    const maTang = khuDangChon.MaTang ?? khuDangChon.ma_tang;
    const tenTang = khuDangChon.TenTang ?? khuDangChon.ten_tang ?? (
      maTang === "TA" ? "Tầng A" :
      maTang === "TB" ? "Tầng B" :
      maTang === "TC" ? "Tầng C" :
      maTang === "NT" ? "Ngoài trời" : ""
    );
    const tenKhu = khuDangChon.TenKV ?? khuDangChon.ten_kv ?? khuDangChon.MaKV ?? khuDangChon.ma_kv;
    tieuDeKhuKhop.textContent = tenTang ? `${tenKhu} (${tenTang})` : tenKhu;
  }

  function veCacVachViTri(dsXe, idxDangChon) {
    if (!dsXe.length) {
      thanhKhuVuc.hidden = true;
      return;
    }
    thanhKhuVuc.hidden = false;
    ghimViTri.innerHTML = "";
    vachViTriHop.innerHTML = "";

    const xeDangChon = dsXe[idxDangChon] || dsXe[0];
    const maKhuDangChon = xeDangChon.MaKV ?? xeDangChon.ma_kv ?? "";
    const dsCungKhu = dsXe
      .map((xe, idx) => ({ xe, idx }))
      .filter(({ xe }) => {
        const maKV = xe.MaKV ?? xe.ma_kv ?? "";
        return maKV && maKhuDangChon ? maKV === maKhuDangChon : xe === xeDangChon;
      });
    const sucChua = Number(xeDangChon.SucChua ?? xeDangChon.suc_chua ?? 40);

    dsCungKhu.forEach(({ xe, idx }) => {
      const viTri = layMaViTri(xe, idx);
      const so = layThuTuViTri(xe, idx);
      const mauPhanTram = sucChua > 0 ? (so / sucChua) * 100 : ((idx + 1) / dsCungKhu.length) * 100;
      const pct = Math.max(2, Math.min(98, Math.round(mauPhanTram)));
      const chon = idx === idxDangChon;
      ghimViTri.insertAdjacentHTML(
        "beforeend",
        `<span class="nv-nhan-vach ${chon ? "nv-nhan-vach--dang-chon" : ""}" style="left:${pct}%;">${esc(viTri)}</span>`
      );
      vachViTriHop.insertAdjacentHTML(
        "beforeend",
        `<span class="nv-vach-vi-tri ${chon ? "nv-vach-vi-tri--dang-chon" : ""}" style="left:${pct}%;"></span>`
      );
    });
  }

  function hienThiDanhSachXe(dsXe) {
    dsXeHienTai = dsXe || [];
    soXeKhop.textContent = `${dsXeHienTai.length} xe khớp`;
    capNhatTieuDeKhu(dsXeHienTai);
    if (!dsXeHienTai.length) {
      danhSachEl.innerHTML = '<div class="trang-thai-rong">Không tìm thấy xe phù hợp.</div>';
      thanhKhuVuc.hidden = true;
      return;
    }

    danhSachEl.innerHTML = dsXeHienTai.map((xe, idx) => {
      const viTri = layMaViTri(xe, idx);
      const lop = idx === viTriDangChon ? "nv-dong-xe-khop nv-dong-xe-khop--dang-chon" : "nv-dong-xe-khop";
      return `
        <button type="button" class="${lop}" data-chi-so="${idx}">
          <span>${esc(xe.BienSo ?? xe.bien_so)} | Vị trí ${esc(viTri)}</span>
          <span>${esc(xe.TenKV ?? xe.MaKV ?? "")}</span>
        </button>
      `;
    }).join("");

    danhSachEl.querySelectorAll("[data-chi-so]").forEach((btn) => {
      btn.addEventListener("click", () => {
        viTriDangChon = Number(btn.dataset.chiSo);
        hienThiDanhSachXe(dsXeHienTai);
      });
    });

    veCacVachViTri(dsXeHienTai, viTriDangChon);
  }

  async function thucHienTimKiem() {
    const params = new URLSearchParams();
    if (txtBienSo.value.trim()) params.set("BienSo", txtBienSo.value.trim());
    if (selKhuVuc.value) params.set("MaKV", selKhuVuc.value);
    danhSachEl.innerHTML = '<div class="trang-thai-rong">Đang tìm kiếm...</div>';
    try {
      const res = await fetch(`/api/xe/tim-kiem?${params.toString()}`);
      const data = await res.json();
      const dsXe = Array.isArray(data) ? data : (data.danh_sach || data.ket_qua || []);
      viTriDangChon = 0;
      hienThiDanhSachXe(dsXe);
    } catch (err) {
      danhSachEl.innerHTML = `<div class="trang-thai-rong">${esc(err.message || "Lỗi tìm kiếm.")}</div>`;
    }
  }

  fetch("/api/khu-vuc/tat-ca")
    .then((r) => {
      if (!r.ok) throw new Error("Không thể tải danh sách khu vực.");
      return r.json();
    })
    .then((data) => {
      dsKhuVuc = Array.isArray(data) ? data : (data.khu_vuc || []);
      dsKhuVuc.forEach((k) => {
        const ma = k.MaKV ?? k.ma_kv;
        const tenTang = k.TenTang ?? k.ten_tang ?? "";
        const tenKhu = k.TenKV ?? k.ten_kv ?? ma;
        if (ma) {
          const moTa = tenTang ? `${tenKhu} - ${tenTang}` : tenKhu;
          selKhuVuc.insertAdjacentHTML("beforeend", `<option value="${esc(ma)}">${esc(moTa)}</option>`);
        }
      });
    })
    .catch((err) => hienToast(err.message || "Không thể tải danh sách khu vực.", "loi"));

  form?.addEventListener("submit", (e) => {
    e.preventDefault();
    thucHienTimKiem();
  });

  thucHienTimKiem();
  window.timKiemXe = { thucHienTimKiem, hienThiDanhSachXe, veCacVachViTri };
});
