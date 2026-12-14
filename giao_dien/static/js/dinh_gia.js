document.addEventListener("DOMContentLoaded", () => {
  const bangDonGia = document.getElementById("bangDonGia");

  function esc(v) {
    return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function tenLoaiXe(ma) {
    return { O_TO: "Xe ô tô", XE_MAY: "Xe máy", XE_DIEN: "Xe đạp điện" }[ma] || ma;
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

  async function luuTungDongGia(maDG, mucPhiMoi) {
    try {
      const res = await fetch("/api/quan-ly/dinh-gia", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ MaDG: maDG, MucGia: Number(mucPhiMoi) })
      });
      const data = await res.json();
      if (!res.ok || data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể cập nhật mức giá.");
      hienToast(`Đã cập nhật mức giá ${maDG}.`, "thanh-cong");
    } catch (err) {
      hienToast(err.message || "Lỗi cập nhật bảng giá.", "loi");
    }
  }

  async function taiBangGia() {
    bangDonGia.innerHTML = '<tr><td colspan="5"><div class="trang-thai-rong">Đang tải bảng giá...</div></td></tr>';
    try {
      const res = await fetch("/api/quan-ly/dinh-gia");
      const data = await res.json();
      const dsGia = Array.isArray(data) ? data : (data.bang_gia || data.danh_sach || []);

      bangDonGia.innerHTML = dsGia.length ? dsGia.map((dong, idx) => {
        const ma = dong.MaDG ?? dong.ma_dg ?? "";
        const loai = tenLoaiXe(dong.LoaiXe ?? dong.loai_xe);
        const donVi = dong.DonViTinh ?? dong.don_vi_tinh ?? "1 ngày";
        const mucGia = dong.MucGia ?? dong.muc_gia ?? 0;
        const lopNut = idx === 0 ? "nut--chinh" : "nut--xanh-nhat";
        return `
          <tr>
            <td><strong>${esc(ma)}</strong></td>
            <td><strong style="color:var(--navy);">${esc(loai)}</strong></td>
            <td style="color:#1e4e8c;">${esc(donVi)}</td>
            <td>
              <input class="ql-o-gia" type="number" min="0" step="1000" data-o-gia="${esc(ma)}" value="${esc(mucGia)}" aria-label="Mức giá ${esc(loai)}">
            </td>
            <td class="ql-can-giua">
              <button class="nut ${lopNut} nut--nho" type="button" data-luu-gia="${esc(ma)}" style="min-width:110px;">Lưu</button>
            </td>
          </tr>
        `;
      }).join("") : '<tr><td colspan="5"><div class="trang-thai-rong">Chưa có mức giá nào.</div></td></tr>';

      bangDonGia.querySelectorAll("[data-luu-gia]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          const ma = btn.dataset.luuGia;
          const input = bangDonGia.querySelector(`[data-o-gia="${CSS.escape(ma)}"]`);
          btn.disabled = true;
          await luuTungDongGia(ma, input?.value ?? 0);
          btn.disabled = false;
        });
      });
    } catch (err) {
      bangDonGia.innerHTML = `<tr><td colspan="5"><div class="trang-thai-rong">${esc(err.message)}</div></td></tr>`;
    }
  }

  taiBangGia();
  window.dinhGia = { taiBangGia, luuTungDongGia };
});
