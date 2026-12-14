document.addEventListener("DOMContentLoaded", () => {
  const btnDangQuet = document.getElementById("btnDangQuet");
  const btnNgungQuet = document.getElementById("btnNgungQuet");
  const trangThaiKhoaQuet = document.getElementById("trangThaiKhoaQuet");
  const txtBienSo = document.getElementById("txtBienSoGhiNhan");
  const khungThongBaoPhien = document.getElementById("khungThongBaoPhien");
  const txtThoiGian = document.getElementById("txtThoiGianGhiNhan");
  const btnXacNhanVao = document.getElementById("btnXacNhanVao");
  const btnXacNhanRa = document.getElementById("btnXacNhanRa");
  const btnThanhToanQuaNgay = document.getElementById("btnThanhToanQuaNgay");

  const video = document.getElementById("cameraVideo");
  const anhXemTruoc = document.getElementById("anhXemTruoc");
  const cameraCho = document.getElementById("cameraCho");
  const btnBatCamera = document.getElementById("btnBatCamera");
  const btnChupAnh = document.getElementById("btnChupAnh");
  const inputAnh = document.getElementById("inputAnhBienSo");
  const canvas = document.getElementById("khungChupCanvas");

  let dangQuet = true;
  let dangKhoa = false;
  let loaiXeHienTai = "XE_MAY";
  let luongCamera = null;
  let thongTinRaGanNhat = null;

  function hienToast(noiDung, loai = "") {
    const vung = document.getElementById("vungToast");
    if (!vung) return;
    const toast = document.createElement("div");
    toast.className = `toast ${loai ? "toast--" + loai : ""}`.trim();
    toast.textContent = noiDung;
    vung.appendChild(toast);
    setTimeout(() => toast.remove(), 3500);
  }

  function dinhDangGioHienTai() {
    const d = new Date();
    const p = (n) => String(n).padStart(2, "0");
    return `${p(d.getDate())}/${p(d.getMonth() + 1)}/${d.getFullYear()} · ${p(d.getHours())}:${p(d.getMinutes())}`;
  }

  function thoiGianIso() {
    const d = new Date();
    d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
    return d.toISOString().slice(0, 16);
  }

  function chonLoaiXe(loaiXe) {
    loaiXeHienTai = loaiXe;
    document.querySelectorAll("[data-loai-xe]").forEach((btn) => {
      btn.classList.toggle("nv-the-loai-xe--dang-chon", btn.dataset.loaiXe === loaiXe);
    });
  }

  function capNhatTrangThaiKhoa(khoa) {
    dangKhoa = Boolean(khoa);
    if (!trangThaiKhoaQuet) return;
    const nhan = trangThaiKhoaQuet.querySelector("span:last-child");
    if (dangKhoa) {
      if (nhan) nhan.textContent = "Đang khóa quét (chờ xử lý phiên)";
      trangThaiKhoaQuet.style.background = "#fee2e2";
      trangThaiKhoaQuet.style.color = "#991b1b";
    } else if (!dangQuet) {
      if (nhan) nhan.textContent = "Camera đang tạm dừng";
      trangThaiKhoaQuet.style.background = "rgba(255,255,255,0.92)";
      trangThaiKhoaQuet.style.color = "#475569";
    } else {
      if (nhan) nhan.textContent = "Tự động nhận diện và lưu";
      trangThaiKhoaQuet.style.background = "rgba(255,255,255,0.94)";
      trangThaiKhoaQuet.style.color = "#0f172a";
    }
  }

  function batDauQuet() {
    dangQuet = true;
    btnDangQuet?.classList.add("nv-nut-quet--dang-bat");
    btnNgungQuet?.classList.remove("nv-nut-quet--dang-bat");
    capNhatTrangThaiKhoa(dangKhoa);
    hienToast("Đã bật chế độ tự động quét biển số.", "thanh-cong");
  }

  function ngungQuet() {
    dangQuet = false;
    btnNgungQuet?.classList.add("nv-nut-quet--dang-bat");
    btnDangQuet?.classList.remove("nv-nut-quet--dang-bat");
    capNhatTrangThaiKhoa(false);
    hienToast("Đã tạm dừng quét camera.");
  }

  async function xacNhanXeVao() {
    const bienSo = (txtBienSo?.value || "").trim();
    if (!bienSo) return hienToast("Chưa có biển số để ghi nhận.", "loi");
    try {
      const res = await fetch("/api/xe-vao/luu", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          BienSo: bienSo,
          LoaiXe: loaiXeHienTai,
          ThoiGianVao: thoiGianIso()
        })
      });
      const data = await res.json();
      if (!res.ok || data.thanh_cong === false) throw new Error(data.thong_bao || "Không thể lưu xe vào.");
      if (khungThongBaoPhien) khungThongBaoPhien.textContent = data.thong_bao || "Đã tự động lưu lượt vào";
      if (txtThoiGian) txtThoiGian.textContent = dinhDangGioHienTai();
      hienToast(`Đã ghi nhận xe vào: ${bienSo}`, "thanh-cong");
    } catch (err) {
      hienToast(err.message || "Lỗi lưu lượt xe vào.", "loi");
    }
  }

  async function xacNhanXeRa() {
    const bienSo = (txtBienSo?.value || "").trim();
    if (!bienSo) return hienToast("Chưa có biển số xe ra.", "loi");
    try {
      const resQuet = await fetch("/api/xe-ra/quet", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ BienSo: bienSo, ThoiGianRa: thoiGianIso() })
      });
      const kq = await resQuet.json();
      const tt = kq.thong_tin_ra || {};
      thongTinRaGanNhat = tt;

      const resXN = await fetch("/api/xe-ra/xac-nhan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          BienSo: tt.bien_so || bienSo,
          LoaiXe: tt.loai_xe || loaiXeHienTai,
          SoTienThu: tt.so_tien || 0,
          MaLG: tt.ma_lg || "",
          ThoiGianRa: thoiGianIso()
        })
      });
      const dataXN = await resXN.json();
      if (!resXN.ok || dataXN.thanh_cong === false) throw new Error(dataXN.thong_bao || "Không thể xác nhận xe ra.");
      if (khungThongBaoPhien) khungThongBaoPhien.textContent = dataXN.thong_bao || "Đã xác nhận xe ra thành công.";
      if (txtThoiGian) txtThoiGian.textContent = dinhDangGioHienTai();
      hienToast(`Đã xác nhận xe ra: ${bienSo}`, "thanh-cong");
    } catch (err) {
      hienToast(err.message || "Lỗi xác nhận xe ra.", "loi");
    }
  }

  async function xacNhanThanhToanQuaNgay() {
    const bienSo = (txtBienSo?.value || "").trim();
    if (!bienSo) return hienToast("Chưa có biển số để thanh toán qua ngày.", "loi");
    capNhatTrangThaiKhoa(true);
    try {
      const res = await fetch("/api/xe-ra/xac-nhan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          BienSo: bienSo,
          LoaiXe: thongTinRaGanNhat?.loai_xe || loaiXeHienTai,
          SoTienThu: (thongTinRaGanNhat?.so_tien || 10000) * 2,
          MaLG: thongTinRaGanNhat?.ma_lg || "",
          ThoiGianRa: thoiGianIso(),
          QuaNgay: true
        })
      });
      const data = await res.json();
      if (!res.ok || data.thanh_cong === false) throw new Error(data.thong_bao || "Thanh toán qua ngày thất bại.");
      if (khungThongBaoPhien) khungThongBaoPhien.textContent = "Đã xác nhận thanh toán qua ngày.";
      hienToast("Đã xác nhận thanh toán qua ngày.", "thanh-cong");
    } catch (err) {
      hienToast(err.message || "Lỗi thanh toán qua ngày.", "loi");
    } finally {
      capNhatTrangThaiKhoa(false);
    }
  }

  async function tuDongNhanDienVaLuu(tepAnh) {
    if (!tepAnh || !dangQuet || dangKhoa) return;
    if (txtBienSo) txtBienSo.value = "";
    if (khungThongBaoPhien) khungThongBaoPhien.textContent = "Đang nhận diện ảnh...";
    capNhatTrangThaiKhoa(true);
    try {
      const fd = new FormData();
      fd.append("anh", tepAnh, "bien-so.jpg");
      const res = await fetch("/api/xe-vao/quet", { method: "POST", body: fd });
      if (!res.ok) throw new Error("Không thể nhận diện ảnh.");
      const data = await res.json();
      const bienSo = data.bien_so || data.bien_so_chuan || "";
      if (bienSo && txtBienSo) txtBienSo.value = bienSo;
      if (data.loai_xe_goi_y) chonLoaiXe(data.loai_xe_goi_y);
      if (bienSo) {
        await xacNhanXeVao();
      } else {
        const thongBao = data.thong_bao || "Chưa nhận diện được biển số.";
        if (khungThongBaoPhien) khungThongBaoPhien.textContent = thongBao;
        hienToast(thongBao, "loi");
      }
    } catch (err) {
      if (txtBienSo) txtBienSo.value = "";
      if (khungThongBaoPhien) khungThongBaoPhien.textContent = err.message || "Lỗi nhận diện biển số.";
      hienToast(err.message || "Lỗi nhận diện biển số.", "loi");
    } finally {
      capNhatTrangThaiKhoa(false);
    }
  }

  if (txtThoiGian) txtThoiGian.textContent = dinhDangGioHienTai();
  btnDangQuet?.addEventListener("click", batDauQuet);
  btnNgungQuet?.addEventListener("click", ngungQuet);
  btnXacNhanVao?.addEventListener("click", xacNhanXeVao);
  btnXacNhanRa?.addEventListener("click", xacNhanXeRa);
  btnThanhToanQuaNgay?.addEventListener("click", xacNhanThanhToanQuaNgay);

  document.querySelectorAll("[data-loai-xe]").forEach((btn) => {
    btn.addEventListener("click", () => chonLoaiXe(btn.dataset.loaiXe));
  });

  btnBatCamera?.addEventListener("click", async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      return hienToast("Trình duyệt không hỗ trợ camera, vui lòng tải ảnh.", "loi");
    }
    try {
      luongCamera = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false });
      video.srcObject = luongCamera;
      video.hidden = false;
      anhXemTruoc.hidden = true;
      cameraCho.hidden = true;
      btnChupAnh.disabled = false;
    } catch (err) {
      hienToast(`Không bật được camera: ${err.message}`, "loi");
    }
  });

  btnChupAnh?.addEventListener("click", () => {
    if (!video?.videoWidth) return;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video, 0, 0);
    anhXemTruoc.src = canvas.toDataURL("image/jpeg");
    anhXemTruoc.hidden = false;
    video.hidden = true;
    canvas.toBlob((blob) => { if (blob) tuDongNhanDienVaLuu(blob); }, "image/jpeg", 0.9);
  });

  inputAnh?.addEventListener("change", () => {
    const file = inputAnh.files?.[0];
    if (!file) return;
    anhXemTruoc.src = URL.createObjectURL(file);
    anhXemTruoc.hidden = false;
    if (video) video.hidden = true;
    if (cameraCho) cameraCho.hidden = true;
    tuDongNhanDienVaLuu(file);
  });

  window.addEventListener("pagehide", () => luongCamera?.getTracks().forEach((t) => t.stop()));

  window.quetBienSo = {
    batDauQuet,
    ngungQuet,
    capNhatTrangThaiKhoa,
    xacNhanXeVao,
    xacNhanXeRa,
    xacNhanThanhToanQuaNgay
  };
});
