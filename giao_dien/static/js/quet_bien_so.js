document.addEventListener("DOMContentLoaded", () => {
  const btnDangQuet = document.getElementById("btnDangQuet");
  const btnNgungQuet = document.getElementById("btnNgungQuet");
  const trangThaiKhoaQuet = document.getElementById("trangThaiKhoaQuet");
  const txtBienSo = document.getElementById("txtBienSoGhiNhan");
  const khungThongBaoPhien = document.getElementById("khungThongBaoPhien");
  const txtThoiGian = document.getElementById("txtThoiGianGhiNhan");

  const video = document.getElementById("cameraVideo");
  const anhXemTruoc = document.getElementById("anhXemTruoc");
  const cameraCho = document.getElementById("cameraCho");
  const khungCamera = document.getElementById("khungAnhBienSo");
  const txtTrangThaiCamera = document.getElementById("txtTrangThaiCamera");
  const nhanHuongXe = document.getElementById("nhanHuongXe");
  const txtLoaiXeGhiNhan = document.getElementById("txtLoaiXeGhiNhan");
  const inputAnh = document.getElementById("inputAnhBienSo");
  const canvas = document.getElementById("khungChupCanvas");

  let dangQuet = false;
  let loaiXeHienTai = "XE_MAY";
  let luongCamera = null;
  let henGioQuet = null;
  let maLanBatCamera = 0;
  let dangNhanDien = false;
  let dangTaiAnh = false;
  let tepAnhChoXuLy = null;
  let bienSoUngVien = "";
  let soLanNhanDienOnDinh = 0;
  let bienSoDaXuLy = "";
  let soLanKhongThayBienSo = 0;
  let urlAnhXemTruoc = null;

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

  function datTrangThaiCamera(noiDung, lop = "") {
    if (txtTrangThaiCamera) txtTrangThaiCamera.textContent = noiDung;
    khungCamera?.classList.remove("nv-camera--dang-quay", "nv-camera--dang-xu-ly");
    if (lop) khungCamera?.classList.add(lop);
  }

  function datHuongXe(huong, noiDung) {
    if (!nhanHuongXe) return;
    nhanHuongXe.textContent = noiDung;
    nhanHuongXe.classList.remove("nv-nhan-huong--vao", "nv-nhan-huong--ra", "nv-nhan-huong--loi");
    if (huong) nhanHuongXe.classList.add(`nv-nhan-huong--${huong}`);
  }

  function capNhatCheDoGiaoDien() {
    btnNgungQuet?.classList.toggle("nv-nut-quet--dang-bat", !dangQuet);
    btnDangQuet?.classList.toggle("nv-nut-quet--dang-bat", dangQuet);
    btnDangQuet?.setAttribute("aria-pressed", String(dangQuet));
    btnNgungQuet?.setAttribute("aria-pressed", String(!dangQuet));
  }

  function ngungQuet(thongBao = true) {
    dangQuet = false;
    maLanBatCamera += 1;
    if (henGioQuet) clearTimeout(henGioQuet);
    henGioQuet = null;
    luongCamera?.getTracks().forEach((track) => track.stop());
    luongCamera = null;
    if (video) {
      video.pause();
      video.srcObject = null;
      video.hidden = true;
    }
    if (cameraCho) cameraCho.hidden = false;
    capNhatCheDoGiaoDien();
    datTrangThaiCamera("Camera đang tắt");
    if (thongBao) hienToast("Đã ngừng quét và tắt camera.");
  }

  async function batDauQuet() {
    if (!video || !navigator.mediaDevices?.getUserMedia) {
      dangQuet = false;
      capNhatCheDoGiaoDien();
      datTrangThaiCamera("Trình duyệt không hỗ trợ camera");
      hienToast("Trình duyệt không hỗ trợ camera. Bạn vẫn có thể tải ảnh lên.", "loi");
      return;
    }
    if (dangQuet && luongCamera) return;

    dangQuet = true;
    capNhatCheDoGiaoDien();
    datTrangThaiCamera("Đang kết nối camera...");
    const lanBat = ++maLanBatCamera;
    try {
      const luongMoi = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "environment" },
        audio: false
      });
      if (!dangQuet || lanBat !== maLanBatCamera) {
        luongMoi.getTracks().forEach((track) => track.stop());
        return;
      }
      luongCamera = luongMoi;
      video.srcObject = luongCamera;
      video.hidden = false;
      if (cameraCho) cameraCho.hidden = true;
      anhXemTruoc.hidden = true;
      await video.play();
      datTrangThaiCamera("Đang quét tự động", "nv-camera--dang-quay");
      henGioQuet = setTimeout(lapQuetLienTuc, 300);
    } catch (err) {
      if (lanBat !== maLanBatCamera) return;
      ngungQuet(false);
      datTrangThaiCamera("Không thể mở camera");
      hienToast(`Không bật được camera: ${err.message}`, "loi");
    }
  }

  async function tuDongNhanDienVaLuu(tepAnh) {
    if (!tepAnh) return;
    if (dangNhanDien || dangTaiAnh) {
      tepAnhChoXuLy = tepAnh;
      if (khungThongBaoPhien) khungThongBaoPhien.textContent = "Ảnh đang chờ lượt nhận diện...";
      return;
    }
    dangTaiAnh = true;
    datTrangThaiCamera("Đang nhận diện ảnh tải lên...", "nv-camera--dang-xu-ly");
    if (khungThongBaoPhien) khungThongBaoPhien.textContent = "Đang nhận diện ảnh tải lên...";
    try {
      const data = await nhanDienAnh(tepAnh);
      await xuLyKetQuaNhanDien(data);
    } catch (err) {
      if (khungThongBaoPhien) khungThongBaoPhien.textContent = err.message || "Lỗi nhận diện biển số.";
      datHuongXe("loi", "LỖI NHẬN DIỆN");
      hienToast(err.message || "Lỗi nhận diện biển số.", "loi");
    } finally {
      dangTaiAnh = false;
      datTrangThaiCamera(dangQuet ? "Đang quét tự động" : "Camera đang tắt", dangQuet ? "nv-camera--dang-quay" : "");
      if (tepAnhChoXuLy) {
        const tepTiepTheo = tepAnhChoXuLy;
        tepAnhChoXuLy = null;
        tuDongNhanDienVaLuu(tepTiepTheo);
      }
    }
  }

  async function nhanDienAnh(tepAnh) {
    const fd = new FormData();
    fd.append("anh", tepAnh, "bien-so.jpg");
    const res = await fetch("/api/xe-vao/quet", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.thong_bao || "Không thể nhận diện ảnh.");
    return data;
  }

  async function xuLyKetQuaNhanDien(data) {
    const bienSo = String(data.bien_so || data.bien_so_chuan || "").trim().toUpperCase();
    if (!bienSo) {
      const thongBao = data.thong_bao || "Chưa nhận diện được biển số.";
      if (khungThongBaoPhien) khungThongBaoPhien.textContent = thongBao;
      datHuongXe("loi", "CHƯA NHẬN DIỆN");
      hienToast(thongBao, "loi");
      return false;
    }

    if (txtBienSo) txtBienSo.value = bienSo;
    if (data.loai_xe_goi_y) chonLoaiXe(data.loai_xe_goi_y);
    if (txtLoaiXeGhiNhan) {
      const tenLoaiXe = { O_TO: "Ô tô", XE_MAY: "Xe máy", XE_DIEN: "Xe điện" };
      txtLoaiXeGhiNhan.textContent = tenLoaiXe[data.loai_xe_goi_y || loaiXeHienTai] || "Xe máy";
    }
    datHuongXe("", "ĐANG KIỂM TRA");
    datTrangThaiCamera("Đang kiểm tra dữ liệu xe...", "nv-camera--dang-xu-ly");
    if (khungThongBaoPhien) khungThongBaoPhien.textContent = "Đang đối chiếu biển số với lượt gửi trong hệ thống...";

    try {
      const resKiemTra = await fetch("/api/xe-ra/quet", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ BienSo: bienSo, ThoiGianRa: thoiGianIso() })
      });
      const dataKiemTra = await resKiemTra.json();
      if (!resKiemTra.ok) throw new Error(dataKiemTra.thong_bao || "Không thể kiểm tra lượt gửi.");
      const thongTinRa = dataKiemTra.thong_tin_ra || {};

      if (thongTinRa.tim_thay) {
        const luotGui = thongTinRa.luot_gui || {};
        const resRa = await fetch("/api/xe-ra/xac-nhan", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            BienSo: thongTinRa.BienSo || bienSo,
            LoaiXe: thongTinRa.LoaiXe || loaiXeHienTai,
            SoTienThu: thongTinRa.tong_tien || 0,
            MaLG: luotGui.MaLG || "",
            ThoiGianRa: thoiGianIso()
          })
        });
        const dataRa = await resRa.json();
        if (!resRa.ok || dataRa.thanh_cong === false) {
          throw new Error(dataRa.thong_bao || "Không thể tự động xác nhận xe ra.");
        }
        thongTinRaGanNhat = {
          bien_so: bienSo,
          loai_xe: thongTinRa.LoaiXe || loaiXeHienTai,
          so_tien: thongTinRa.tong_tien || 0,
          ma_lg: luotGui.MaLG || ""
        };
        datHuongXe("ra", "XE RA");
        if (khungThongBaoPhien) {
          khungThongBaoPhien.textContent = `Đã tự động xác nhận xe ra${thongTinRa.tong_tien ? ` · Phí: ${Number(thongTinRa.tong_tien).toLocaleString("vi-VN")}đ` : ""}.`;
        }
        if (txtThoiGian) txtThoiGian.textContent = dinhDangGioHienTai();
        hienToast(`Đã tự động ghi nhận xe ra: ${bienSo}`, "thanh-cong");
      } else {
        const resVao = await fetch("/api/xe-vao/luu", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            BienSo: bienSo,
            LoaiXe: loaiXeHienTai,
            ThoiGianVao: thoiGianIso()
          })
        });
        const dataVao = await resVao.json();
        if (!resVao.ok || dataVao.thanh_cong === false) {
          throw new Error(dataVao.thong_bao || "Không thể tự động ghi nhận xe vào.");
        }
        datHuongXe("vao", "XE VÀO");
        if (khungThongBaoPhien) khungThongBaoPhien.textContent = dataVao.thong_bao || "Đã tự động tạo lượt gửi xe vào.";
        if (txtThoiGian) txtThoiGian.textContent = dinhDangGioHienTai();
        hienToast(`Đã tự động ghi nhận xe vào: ${bienSo}`, "thanh-cong");
      }
      return true;
    } catch (err) {
      datHuongXe("loi", "CHƯA GHI NHẬN");
      if (khungThongBaoPhien) khungThongBaoPhien.textContent = err.message || "Không thể ghi nhận lượt xe.";
      hienToast(err.message || "Không thể ghi nhận lượt xe.", "loi");
      return false;
    } finally {
      datTrangThaiCamera(dangQuet ? "Đang quét tự động" : "Camera đang tắt", dangQuet ? "nv-camera--dang-quay" : "");
    }
  }

  function chupKhungHinh() {
    if (!video?.videoWidth) return Promise.resolve(null);
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext("2d");
    if (!context) return Promise.reject(new Error("Không thể xử lý hình ảnh từ camera."));
    context.drawImage(video, 0, 0);
    return new Promise((resolve, reject) => {
      canvas.toBlob((blob) => {
        if (blob) resolve(blob);
        else reject(new Error("Không thể chụp hình ảnh từ camera."));
      }, "image/jpeg", 0.85);
    });
  }

  async function lapQuetLienTuc() {
    if (!dangQuet) return;
    if (dangNhanDien || dangTaiAnh || !video?.videoWidth) {
      henGioQuet = setTimeout(lapQuetLienTuc, 500);
      return;
    }

    dangNhanDien = true;
    try {
      const khungHinh = await chupKhungHinh();
      if (!khungHinh || !dangQuet) return;
      const data = await nhanDienAnh(khungHinh);
      if (!dangQuet) return;
      const bienSo = String(data.bien_so || data.bien_so_chuan || "").trim().toUpperCase();
      if (!bienSo) {
        bienSoUngVien = "";
        soLanNhanDienOnDinh = 0;
        soLanKhongThayBienSo += 1;
        if (soLanKhongThayBienSo >= 4) bienSoDaXuLy = "";
        return;
      }

      soLanKhongThayBienSo = 0;
      if (bienSo === bienSoUngVien) soLanNhanDienOnDinh += 1;
      else {
        bienSoUngVien = bienSo;
        soLanNhanDienOnDinh = 1;
      }
      if (soLanNhanDienOnDinh >= 2 && bienSo !== bienSoDaXuLy) {
        bienSoDaXuLy = bienSo;
        await xuLyKetQuaNhanDien(data);
      }
    } catch (err) {
      datTrangThaiCamera("Lỗi khi quét camera", "nv-camera--dang-xu-ly");
      if (khungThongBaoPhien) khungThongBaoPhien.textContent = err.message || "Không thể quét hình ảnh từ camera.";
      hienToast(err.message || "Không thể quét hình ảnh từ camera.", "loi");
    } finally {
      dangNhanDien = false;
      if (dangQuet) {
        datTrangThaiCamera("Đang quét tự động", "nv-camera--dang-quay");
        henGioQuet = setTimeout(lapQuetLienTuc, 1400);
      }
      if (tepAnhChoXuLy && !dangTaiAnh) {
        const tepTiepTheo = tepAnhChoXuLy;
        tepAnhChoXuLy = null;
        tuDongNhanDienVaLuu(tepTiepTheo);
      }
    }
  }

  btnDangQuet?.addEventListener("click", () => { batDauQuet(); });
  btnNgungQuet?.addEventListener("click", ngungQuet);

  document.querySelectorAll("[data-loai-xe]").forEach((btn) => {
    btn.addEventListener("click", () => chonLoaiXe(btn.dataset.loaiXe));
  });

  inputAnh?.addEventListener("change", () => {
    const file = inputAnh.files?.[0];
    if (!file) return;
    if (urlAnhXemTruoc) URL.revokeObjectURL(urlAnhXemTruoc);
    urlAnhXemTruoc = URL.createObjectURL(file);
    anhXemTruoc.src = urlAnhXemTruoc;
    anhXemTruoc.hidden = Boolean(dangQuet && luongCamera);
    if (video) video.hidden = !dangQuet;
    if (cameraCho) cameraCho.hidden = dangQuet || Boolean(anhXemTruoc.src);
    tuDongNhanDienVaLuu(file);
    inputAnh.value = "";
  });

  if (btnDangQuet && video) batDauQuet();
  window.addEventListener("pagehide", () => {
    if (urlAnhXemTruoc) URL.revokeObjectURL(urlAnhXemTruoc);
    luongCamera?.getTracks().forEach((track) => track.stop());
  });

  window.quetBienSo = {
    batDauQuet,
    ngungQuet
  };
});
