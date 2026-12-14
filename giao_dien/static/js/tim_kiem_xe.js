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
  let viTriDangChon = 0;

  function esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function veCacVachViTri(dsXe, idxDangChon) {
    if (!dsXe.length) {
      thanhKhuVuc.hidden = true;
      return;
    }
    thanhKhuVuc.hidden = false;
    ghimViTri.innerHTML = "";
    vachViTriHop.innerHTML = "";

    dsXe.forEach((xe, idx) => {
      const viTri = xe.ViTri ?? xe.vi_tri ?? `#${String(idx * 8 + 6).padStart(2, "0")}`;
      const so = parseInt(String(viTri).replace(/\D/g, ""), 10) || (idx * 10 + 10);
      const pct = Math.max(8, Math.min(92, Math.round((so / 40) * 100)));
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
    if (!dsXeHienTai.length) {
      danhSachEl.innerHTML = '<div class="trang-thai-rong">Không tìm thấy xe phù hợp.</div>';
      thanhKhuVuc.hidden = true;
      return;
    }
    const dau = dsXeHienTai[0];
    tieuDeKhuKhop.textContent = `${dau.TenKV ?? dau.MaKV ?? "Khu B1"} (${dau.TenTang ?? "Tầng B"})`;

    danhSachEl.innerHTML = dsXeHienTai.map((xe, idx) => {
      const viTri = xe.ViTri ?? xe.vi_tri ?? `#${String(idx * 8 + 6).padStart(2, "0")}`;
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

  fetch("/api/khu-vuc/theo-tang")
    .then((r) => r.json())
    .then((data) => {
      const ds = Array.isArray(data) ? data : (data.khu_vuc || []);
      ds.forEach((k) => {
        const ma = k.MaKV ?? k.ma_kv;
        if (ma) selKhuVuc.insertAdjacentHTML("beforeend", `<option value="${esc(ma)}">${esc(k.TenKV ?? ma)}</option>`);
      });
    })
    .catch(() => {});

  form?.addEventListener("submit", (e) => {
    e.preventDefault();
    thucHienTimKiem();
  });

  thucHienTimKiem();
  window.timKiemXe = { thucHienTimKiem, hienThiDanhSachXe, veCacVachViTri };
});
