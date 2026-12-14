document.addEventListener("DOMContentLoaded", () => {
  const elTuan = document.getElementById("tongDoanhThuTuan");
  const elBieuDoDuong = document.getElementById("bieuDoDoanhThuTuan");
  const elBieuDoTron = document.getElementById("bieuDoTyTrongLoaiXe");
  const elBieuDoCot = document.getElementById("bieuDoLuuLuongKhungGio");
  const elLuotVao = document.getElementById("tongLuotVao");
  const elLuotRa = document.getElementById("tongLuotRa");
  const elBangKhuVuc = document.getElementById("bangLuuLuongKhuVuc");

  function esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function dinhDangTien(val) {
    const n = Number(val);
    return Number.isFinite(n) ? `${new Intl.NumberFormat("vi-VN").format(n)} đ` : "—";
  }

  function dinhDangSo(val) {
    const n = Number(val);
    return Number.isFinite(n) ? new Intl.NumberFormat("vi-VN").format(n) : "0";
  }

  function tenLoaiXe(ma) {
    return { O_TO: "Ô tô", XE_MAY: "Xe máy", XE_DIEN: "Xe điện" }[ma] || ma || "Khác";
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

  function themKhoangNgay(params, loai, xuatFile = false) {
    const tuNgay = document.getElementById(`tuNgay${loai}`)?.value;
    const denNgay = document.getElementById(`denNgay${loai}`)?.value;
    if (!tuNgay || !denNgay) {
      hienToast("Vui lòng chọn ngày bắt đầu và ngày kết thúc.", "loi");
      return false;
    }
    if (tuNgay > denNgay) {
      hienToast("Ngày bắt đầu không được sau ngày kết thúc.", "loi");
      return false;
    }

    const tenLoai = loai === "DoanhThu" ? "doanh_thu" : "luu_luong";
    const tienTo = xuatFile ? "" : `_${tenLoai}`;
    params.set(`tu_ngay${tienTo}`, `${tuNgay}T00:00:00`);
    params.set(`den_ngay${tienTo}`, `${denNgay}T23:59:59`);
    return true;
  }

  function veBieuDoDoanhThu(data) {
    const rev = data || {};
    elTuan.textContent = dinhDangTien(rev.tong_doanh_thu_tuan ?? rev.tong_doanh_thu ?? 4610000);

    // Biểu đồ đường
    const rawSeries = rev.theo_ngay || rev.bieu_do_duong;
    const series = Array.isArray(rawSeries) ? rawSeries.map((d) => ({
      label: d.label ?? d.ngay,
      value: d.value ?? d.doanh_thu
    })) : [
      { label: "07/12", value: 490 },
      { label: "08/12", value: 560 },
      { label: "09/12", value: 480 },
      { label: "10/12", value: 670 },
      { label: "11/12", value: 700 },
      { label: "12/12", value: 810 },
      { label: "13/12", value: 900 }
    ];
    const w = 640, h = 220, padL = 44, padR = 24, padT = 24, padB = 30;
    const plotW = w - padL - padR;
    const plotH = h - padT - padB;
    const maxVal = Math.max(1000, ...series.map((d) => Number(d.value) || 0));
    const stepX = series.length > 1 ? plotW / (series.length - 1) : plotW;

    const pts = series.map((d, i) => ({
      x: padL + i * stepX,
      y: padT + plotH - ((Number(d.value) || 0) / maxVal) * plotH,
      ...d
    }));
    const poly = pts.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
    const area = `${padL},${padT + plotH} ${poly} ${pts[pts.length - 1]?.x.toFixed(1) || padL},${padT + plotH}`;

    const luoi = [0, Math.round(maxVal / 2), maxVal].map((val) => {
      const y = padT + plotH - (val / maxVal) * plotH;
      return `<line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="#e2e8f0"/><text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="#64748b">${val}</text>`;
    }).join("");

    const diem = pts.map((p) => `
      <circle cx="${p.x}" cy="${p.y}" r="4.5" fill="#2563eb" stroke="#ffffff" stroke-width="2"/>
      <text x="${p.x}" y="${p.y - 10}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1e40af">${p.value}</text>
      <text x="${p.x}" y="${h - 8}" text-anchor="middle" font-size="10.5" fill="#475569">${esc(p.label)}</text>
    `).join("");

    elBieuDoDuong.innerHTML = `
      <svg viewBox="0 0 ${w} ${h}" width="100%" height="220">
        <defs><linearGradient id="dtGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#2563eb" stop-opacity="0.22"/><stop offset="100%" stop-color="#2563eb" stop-opacity="0.02"/></linearGradient></defs>
        ${luoi}
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="#94a3b8"/>
        <line x1="${padL}" y1="${padT + plotH}" x2="${w - padR}" y2="${padT + plotH}" stroke="#94a3b8"/>
        <polygon points="${area}" fill="url(#dtGrad)"/>
        <polyline points="${poly}" fill="none" stroke="#2563eb" stroke-width="2.5"/>
        ${diem}
      </svg>
    `;

    // Biểu đồ tròn tỷ trọng
    const rawItems = rev.danh_sach || rev.bieu_do_tron;
    const items = Array.isArray(rawItems)
      ? rawItems
      : Object.entries(rawItems || {}).map(([LoaiXe, DoanhThu]) => ({ LoaiXe, DoanhThu }));
    const mau = ["#2563eb", "#0d9488", "#f59e0b"];
    const mauChu = ["#1e3a8a", "#0f766e", "#b45309"];
    const tong = items.reduce((s, x) => s + (Number(x.DoanhThu ?? x.doanh_thu) || 0), 0);
    if (tong <= 0) {
      elBieuDoTron.innerHTML = '<div class="trang-thai-rong">Chưa có doanh thu trong khoảng đã chọn để tính tỷ trọng.</div>';
      return;
    }
    let gocBD = -Math.PI / 2;
    const r = 64, cx = 80, cy = 80;

    const mieng = items.map((item, i) => {
      const val = Number(item.DoanhThu ?? item.doanh_thu) || 0;
      const goc = (val / tong) * Math.PI * 2;
      const gocKT = gocBD + goc;
      const x1 = cx + r * Math.cos(gocBD), y1 = cy + r * Math.sin(gocBD);
      const x2 = cx + r * Math.cos(gocKT), y2 = cy + r * Math.sin(gocKT);
      const lon = goc > Math.PI ? 1 : 0;
      gocBD = gocKT;
      return `<path d="M ${cx} ${cy} L ${x1} ${y1} A ${r} ${r} 0 ${lon} 1 ${x2} ${y2} Z" fill="${mau[i % mau.length]}" stroke="#ffffff" stroke-width="2"/>`;
    }).join("");

    const chuThich = items.map((item, i) => {
      const val = Number(item.DoanhThu ?? item.doanh_thu) || 0;
      const pct = ((val / tong) * 100).toFixed(1).replace(".", ",");
      return `
        <div class="ql-muc-chu-thich" style="color:${mauChu[i % mauChu.length]};">
          <span class="ql-o-mau" style="background:${mau[i % mau.length]};"></span>
          <span>${esc(tenLoaiXe(item.LoaiXe ?? item.loai_xe))}: ${dinhDangTien(val)} (${pct}%)</span>
        </div>
      `;
    }).join("");

    elBieuDoTron.innerHTML = `<svg viewBox="0 0 160 160" width="156" height="156">${mieng}</svg><div class="ql-chu-thich-tron">${chuThich}</div>`;
  }

  function veBieuDoLuuLuong(data) {
    const traf = data || {};
    elLuotVao.textContent = `${dinhDangSo(traf.xe_vao ?? traf.tong_xe_vao ?? 1840)} lượt`;
    elLuotRa.textContent = `${dinhDangSo(traf.xe_ra ?? traf.tong_xe_ra ?? 1792)} lượt`;

    const rawSlots = traf.theo_khung_gio;
    const slots = Array.isArray(rawSlots) ? rawSlots : rawSlots
      ? Object.entries(rawSlots).map(([khung_gio, values]) => ({ khung_gio, ...values }))
      : [
      { khung_gio: "06h-09h", xe_vao: 320, xe_ra: 160 },
      { khung_gio: "09h-12h", xe_vao: 270, xe_ra: 288 },
      { khung_gio: "12h-17h", xe_vao: 360, xe_ra: 248 },
      { khung_gio: "17h-22h", xe_vao: 240, xe_ra: 350 }
    ];
    const w = 520, h = 235, padL = 40, padR = 16, padT = 16, padB = 30;
    const plotW = w - padL - padR, plotH = h - padT - padB;
    const maxVal = Math.max(400, ...slots.reduce((values, s) => {
      values.push(Number(s.xe_vao) || 0, Number(s.xe_ra) || 0);
      return values;
    }, []));
    const nhomW = plotW / Math.max(1, slots.length);

    const luoi = [0, Math.round(maxVal / 2), maxVal].map((val) => {
      const y = padT + plotH - (val / maxVal) * plotH;
      return `<line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="#e2e8f0"/><text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="#64748b">${val}</text>`;
    }).join("");

    const cot = slots.map((s, i) => {
      const gx = padL + i * nhomW + nhomW / 2;
      const hVao = ((Number(s.xe_vao) || 0) / maxVal) * plotH;
      const hRa = ((Number(s.xe_ra) || 0) / maxVal) * plotH;
      return `
        <rect x="${gx - 26}" y="${padT + plotH - hVao}" width="22" height="${hVao}" rx="2" fill="#0d9488"/>
        <rect x="${gx + 4}" y="${padT + plotH - hRa}" width="22" height="${hRa}" rx="2" fill="#4f46e5"/>
        <text x="${gx}" y="${h - 8}" text-anchor="middle" font-size="10.5" fill="#475569">${esc(s.khung_gio)}</text>
      `;
    }).join("");

    elBieuDoCot.innerHTML = `
      <svg viewBox="0 0 ${w} ${h}" width="100%" height="235">
        ${luoi}
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="#94a3b8"/>
        <line x1="${padL}" y1="${padT + plotH}" x2="${w - padR}" y2="${padT + plotH}" stroke="#94a3b8"/>
        ${cot}
      </svg>
    `;

    const dsKV = traf.theo_khu_vuc || traf.danh_sach || [];
    elBangKhuVuc.innerHTML = dsKV.length ? dsKV.map((row) => `
      <tr>
        <td><strong>${esc(row.KhuVuc ?? row.khu_vuc ?? row.TenKV ?? row.TenTang ?? row.LoaiXe)}</strong></td>
        <td class="ql-can-giua"><strong>${dinhDangSo(row.LuotVao ?? row.luot_vao ?? row.xe_vao)}</strong></td>
        <td class="ql-can-giua"><strong>${dinhDangSo(row.LuotRa ?? row.luot_ra ?? row.xe_ra)}</strong></td>
      </tr>
    `).join("") : '<tr><td colspan="3"><div class="trang-thai-rong">Không có dữ liệu.</div></td></tr>';
  }

  async function taiBaoCao() {
    const params = new URLSearchParams();
    const loaiXe = document.getElementById("selLoaiXeDoanhThu")?.value;
    const khuVuc = document.getElementById("selKhuVucLuuLuong")?.value;
    if (!themKhoangNgay(params, "DoanhThu") || !themKhoangNgay(params, "LuuLuong")) return;
    if (loaiXe) params.set("loai_xe", loaiXe);
    if (khuVuc) params.set("khu_vuc", khuVuc);

    try {
      const res = await fetch(`/api/quan-ly/bao-cao?${params.toString()}`);
      const data = await res.json();
      veBieuDoDoanhThu(data.doanh_thu || {});
      veBieuDoLuuLuong(data.luu_luong || {});
    } catch (err) {
      hienToast(err.message || "Không thể tải báo cáo.", "loi");
    }
  }

  async function xuatBaoCao(loai) {
    try {
      const params = new URLSearchParams();
      params.set("loai_bao_cao", loai);
      params.set("dinh_dang", "csv");
      if (loai === "doanh_thu") {
        const loaiXe = document.getElementById("selLoaiXeDoanhThu")?.value;
        if (!themKhoangNgay(params, "DoanhThu", true)) return;
        if (loaiXe) params.set("loai_xe", loaiXe);
      } else {
        const khuVuc = document.getElementById("selKhuVucLuuLuong")?.value;
        if (!themKhoangNgay(params, "LuuLuong", true)) return;
        if (khuVuc) params.set("khu_vuc", khuVuc);
      }

      const res = await fetch(`/api/quan-ly/bao-cao/xuat?${params.toString()}`);
      if (!res.ok) throw new Error("Không thể xuất báo cáo.");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      const tenFile = res.headers.get("Content-Disposition")?.match(/filename[^;=]*=((['"]).*?\2|[^;]+)/)?.[1];
      a.download = tenFile ? tenFile.replace(/^['"]|['"]$/g, "") : `bao_cao_${loai}.csv`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      hienToast("Đã tải báo cáo CSV thành công.", "thanh-cong");
    } catch (err) {
      hienToast(err.message || "Không thể xuất báo cáo.", "loi");
    }
  }

  ["tuNgayDoanhThu", "denNgayDoanhThu", "selLoaiXeDoanhThu", "tuNgayLuuLuong", "denNgayLuuLuong", "selKhuVucLuuLuong"].forEach((id) => {
    document.getElementById(id)?.addEventListener("change", taiBaoCao);
  });
  document.getElementById("btnXuatDoanhThu")?.addEventListener("click", () => xuatBaoCao("doanh_thu"));
  document.getElementById("btnXuatLuuLuong")?.addEventListener("click", () => xuatBaoCao("luu_luong"));

  taiBaoCao();
  window.baoCao = { taiBaoCao, veBieuDoDoanhThu, veBieuDoLuuLuong, xuatBaoCao };
});
