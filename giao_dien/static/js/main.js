(() => {
  const root = document.querySelector("[data-page]");
  const toastRegion = document.getElementById("toastRegion");
  const byId = (id) => document.getElementById(id);

  const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);

  const money = (value) => {
    if (value === null || value === undefined || value === "") return "—";
    const number = Number(value);
    return Number.isFinite(number) ? `${new Intl.NumberFormat("vi-VN").format(number)} đ` : "—";
  };

  const formatNum = (value) => {
    const number = Number(value);
    return Number.isFinite(number) ? new Intl.NumberFormat("vi-VN").format(number) : "0";
  };

  const displayValue = (value) => (value === null || value === undefined || value === "") ? "—" : esc(value);

  const vehicleName = (value) => ({
    XE_MAY: "Xe máy",
    O_TO: "Xe ô tô",
    XE_DIEN: "Xe đạp điện",
    NHAN_VIEN_TRUC: "Nhân viên trực",
    NHAN_VIEN_TUAN: "Nhân viên tuần",
    QUAN_LY: "Quản lý"
  })[value] || displayValue(value);

  const notify = (message, type = "") => {
    if (!toastRegion) return;
    const toast = document.createElement("div");
    toast.className = `toast ${type}`.trim();
    toast.textContent = message;
    toastRegion.appendChild(toast);
    window.setTimeout(() => toast.remove(), 3800);
  };

  const request = async (url, options = {}) => {
    const response = await fetch(url, {
      ...options,
      headers: options.body instanceof FormData ? options.headers : {
        "Content-Type": "application/json",
        ...(options.headers || {})
      }
    });
    const contentType = response.headers.get("content-type") || "";
    let result;
    if (contentType.includes("application/json")) {
      result = await response.json();
    } else {
      const text = await response.text();
      result = text ? { message: text } : {};
    }
    if (!response.ok) {
      throw new Error(result.message || result.thong_bao || `Yêu cầu thất bại (${response.status}).`);
    }
    if (result && (result.thanh_cong === false || result.success === false)) {
      throw new Error(result.thong_bao || result.message || "Thao tác chưa thành công.");
    }
    return result;
  };

  const postJson = (url, data, method = "POST") => request(url, {
    method,
    body: JSON.stringify(data)
  });

  const readForm = (form) => Object.fromEntries(new FormData(form).entries());

  const setBusy = (button, busy, label) => {
    if (!button) return;
    if (busy) {
      button.dataset.originalText = button.innerHTML;
      button.disabled = true;
      button.textContent = label || "Đang xử lý...";
    } else {
      button.disabled = false;
      if (button.dataset.originalText) button.innerHTML = button.dataset.originalText;
      delete button.dataset.originalText;
    }
  };

  const asArray = (value, preferredKeys = []) => {
    if (Array.isArray(value)) return value;
    if (!value || typeof value !== "object") return [];
    for (const key of preferredKeys) if (Array.isArray(value[key])) return value[key];
    for (const item of Object.values(value)) if (Array.isArray(item)) return item;
    return [];
  };

  const localDateTime = () => {
    const now = new Date();
    now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
    return now.toISOString().slice(0, 16);
  };

  const formatNowShort = () => {
    const now = new Date();
    const dd = String(now.getDate()).padStart(2, "0");
    const mm = String(now.getMonth() + 1).padStart(2, "0");
    const yyyy = now.getFullYear();
    const hh = String(now.getHours()).padStart(2, "0");
    const mi = String(now.getMinutes()).padStart(2, "0");
    return `${dd}/${mm}/${yyyy} · ${hh}:${mi}`;
  };

  // Sidebar mobile toggle
  document.querySelectorAll("[data-menu-toggle]").forEach((button) => {
    button.addEventListener("click", () => byId("sidebar")?.classList.toggle("open"));
  });

  // Password visibility toggle
  document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
      const input = button.closest(".input-with-icon")?.querySelector("input");
      if (!input) return;
      input.type = input.type === "password" ? "text" : "password";
      button.textContent = input.type === "password" ? "Hiện" : "Ẩn";
    });
  });

  // =========================================================================
  // LOGIN PAGE
  // =========================================================================
  if (!root) {
    const roleGroup = document.querySelector("[data-role-toggle]");
    const roleInput = byId("VaiTro");
    roleGroup?.querySelectorAll("[data-role-value]").forEach((btn) => {
      btn.addEventListener("click", () => {
        roleGroup.querySelectorAll(".role-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        if (roleInput) roleInput.value = btn.dataset.roleValue;
      });
    });

    const loginForm = byId("loginForm");
    loginForm?.addEventListener("submit", async (event) => {
      event.preventDefault();
      const button = loginForm.querySelector('button[type="submit"]');
      setBusy(button, true, "Đang đăng nhập...");
      try {
        const result = await postJson("/api/dang-nhap", readForm(loginForm));
        if (result.thanh_cong === false || result.success === false) {
          throw new Error(result.thong_bao || result.message || "Tài khoản hoặc mật khẩu không chính xác.");
        }
        window.location.assign("/");
      } catch (error) {
        notify(error.message || "Không thể đăng nhập.", "error");
      } finally {
        setBusy(button, false);
      }
    });
    return;
  }

  const page = root.dataset.page;

  // =========================================================================
  // PAGE 1: QUÉT BIỂN SỐ (Entry)
  // =========================================================================
  if (page === "entry") {
    const imageInput = byId("plateImage");
    const video = byId("cameraVideo");
    const preview = byId("imagePreview");
    const placeholder = byId("cameraPlaceholder");
    const captureButton = document.querySelector("[data-camera-capture]");
    const scanButton = document.querySelector("[data-scan]");
    const vehicleInput = byId("entryVehicleType");
    const timeInput = byId("entryTime");
    const timeDisplay = byId("entryTimeDisplay");
    const statusPill = byId("cameraStatusPill");
    let stream = null;
    let imageBlob = null;

    if (timeInput) timeInput.value = localDateTime();
    if (timeDisplay) timeDisplay.textContent = formatNowShort();

    // Scan mode toggle (ĐANG QUÉT / NGỪNG QUÉT)
    document.querySelectorAll("[data-scan-mode] .mode-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-scan-mode] .mode-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const isScanning = btn.dataset.mode === "scanning";
        if (statusPill) {
          statusPill.querySelector("span:last-child").textContent = isScanning
            ? "Tự động nhận diện và lưu"
            : "Camera đang tạm dừng";
        }
      });
    });

    // Vehicle type cards
    const selectVehicle = (val) => {
      if (vehicleInput) vehicleInput.value = val;
      document.querySelectorAll("[data-vehicle-selector] .vehicle-card").forEach((card) => {
        card.classList.toggle("active", card.dataset.vehicleValue === val);
      });
    };
    document.querySelectorAll("[data-vehicle-selector] .vehicle-card").forEach((card) => {
      card.addEventListener("click", () => selectVehicle(card.dataset.vehicleValue));
    });

    const autoScanAndSave = async () => {
      if (!imageBlob) return;
      const formData = new FormData();
      formData.append("anh", imageBlob, "bien-so.jpg");
      setBusy(scanButton, true, "Đang quét...");
      try {
        const result = await request("/api/xe-vao/quet", { method: "POST", body: formData });
        const plate = result.bien_so || result.bien_so_chuan || "";
        if (plate) byId("entryPlate").value = plate;
        if (result.loai_xe_goi_y) selectVehicle(result.loai_xe_goi_y);
        if (!plate) {
          byId("recognitionResult").textContent = "Chưa nhận diện được biển số.";
          notify("Chưa đọc được biển số.", "error");
          return;
        }
        const nowIso = localDateTime();
        if (timeInput) timeInput.value = nowIso;
        const saveRes = await postJson("/api/xe-vao/luu", {
          BienSo: plate,
          LoaiXe: vehicleInput?.value || "XE_MAY",
          ThoiGianVao: nowIso
        });
        byId("recognitionResult").textContent = saveRes.thong_bao || "Đã tự động lưu lượt vào";
        if (timeDisplay) timeDisplay.textContent = formatNowShort();
        notify(`Đã nhận diện và tự động lưu: ${plate}`, "success");
      } catch (error) {
        notify(error.message || "Không thể nhận diện và lưu lượt xe.", "error");
      } finally {
        setBusy(scanButton, false);
      }
    };

    const showPreview = (source, blob) => {
      imageBlob = blob;
      preview.src = source;
      preview.hidden = false;
      video.hidden = true;
      placeholder.hidden = true;
      scanButton.disabled = false;
      const activeMode = document.querySelector("[data-scan-mode] .mode-btn.active")?.dataset.mode;
      if (activeMode === "scanning") {
        autoScanAndSave();
      }
    };

    document.querySelector("[data-camera-start]")?.addEventListener("click", async () => {
      if (!navigator.mediaDevices?.getUserMedia) {
        notify("Trình duyệt này không hỗ trợ camera. Vui lòng tải ảnh lên.", "error");
        return;
      }
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false });
        video.srcObject = stream;
        video.hidden = false;
        preview.hidden = true;
        placeholder.hidden = true;
        captureButton.disabled = false;
      } catch (error) {
        notify(`Không thể bật camera: ${error.message || "hãy kiểm tra quyền truy cập."}`, "error");
      }
    });

    captureButton?.addEventListener("click", () => {
      const canvas = byId("captureCanvas");
      if (!video.videoWidth || !video.videoHeight) {
        notify("Camera chưa sẵn sàng để chụp.", "error");
        return;
      }
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      canvas.getContext("2d").drawImage(video, 0, 0);
      canvas.toBlob((blob) => {
        if (blob) showPreview(canvas.toDataURL("image/jpeg"), blob);
      }, "image/jpeg", 0.9);
    });

    imageInput?.addEventListener("change", () => {
      const file = imageInput.files?.[0];
      if (file) showPreview(URL.createObjectURL(file), file);
    });

    scanButton?.addEventListener("click", autoScanAndSave);

    byId("entryForm")?.addEventListener("submit", (event) => {
      event.preventDefault();
    });

    window.addEventListener("pagehide", () => stream?.getTracks().forEach((track) => track.stop()));
  }

  // =========================================================================
  // PAGE: XE RA (Exit)
  // =========================================================================
  if (page === "exit") {
    byId("exitTime").value = localDateTime();
    byId("confirmExitTime").value = localDateTime();

    byId("exitLookupForm")?.addEventListener("submit", async (event) => {
      event.preventDefault();
      const data = readForm(event.currentTarget);
      const button = event.currentTarget.querySelector('button[type="submit"]');
      setBusy(button, true, "Đang tra cứu...");
      try {
        const result = await postJson("/api/xe-ra/quet", data);
        const details = result.thong_tin_ra || result;
        const plate = details.bien_so || details.BienSo || data.BienSo || "";
        byId("confirmPlate").value = plate;
        byId("exitVehicleType").value = details.loai_xe || details.LoaiXe || "XE_MAY";
        byId("exitTurnId").value = details.ma_lg || details.MaLG || "";
        byId("exitAmount").value = details.so_tien || details.SoTienThu || "";
        byId("confirmExitTime").value = data.ThoiGianRa || localDateTime();

        const summary = byId("exitSummary");
        summary.innerHTML = `
          <strong style="color:var(--navy-strong);">${esc(result.thong_bao || "Thông tin lượt xe")}</strong>
          <div class="exit-summary-row"><span>Biển số:</span><b>${displayValue(plate)}</b></div>
          <div class="exit-summary-row"><span>Khu vực:</span><b>${displayValue(details.khu_vuc || details.TenKV)}</b></div>
          <div class="exit-summary-row"><span>Giờ vào:</span><b>${displayValue(details.thoi_gian_vao)}</b></div>
          <div class="exit-summary-row"><span>Phí đỗ xe:</span><b>${money(details.so_tien)}</b></div>
        `;
        summary.hidden = false;
        notify("Đã tra cứu thông tin xe.", "success");
      } catch (error) {
        notify(error.message || "Không tìm thấy lượt xe.", "error");
      } finally {
        setBusy(button, false);
      }
    });

    byId("exitConfirmForm")?.addEventListener("submit", async (event) => {
      event.preventDefault();
      const form = event.currentTarget;
      const button = form.querySelector('button[type="submit"]');
      setBusy(button, true, "Đang xác nhận...");
      try {
        const result = await postJson("/api/xe-ra/xac-nhan", readForm(form));
        notify(result.thong_bao || "Đã hoàn tất lượt xe ra.", "success");
        form.reset();
        byId("confirmExitTime").value = localDateTime();
        byId("exitSummary").hidden = true;
      } catch (error) {
        notify(error.message || "Không thể xác nhận xe ra.", "error");
      } finally {
        setBusy(button, false);
      }
    });
  }

  // =========================================================================
  // PAGE 2: CHỌN VỊ TRÍ XE (Assign)
  // =========================================================================
  if (page === "assign") {
    const areaSelect = byId("areaSelect");
    const areaList = byId("areaList");
    const selectedLabel = byId("selectedZoneLabel");
    let selectedId = "";

    const renderAreas = async () => {
      areaList.innerHTML = '<div class="empty-state">Đang tải danh sách khu vực...</div>';
      try {
        const result = await request("/api/khu-vuc/theo-tang");
        const areas = asArray(result, ["khu_vuc", "danh_sach", "areas", "data"]);
        if (!areas.length) {
          areaList.innerHTML = '<div class="empty-state">Chưa có khu vực để hiển thị.</div>';
          return;
        }
        if (!selectedId) {
          const firstAvail = areas.find((a) => !/DAY|FULL|DONG_CUA|BAO_TRI/i.test(String(a.TrangThai ?? "")));
          if (firstAvail) selectedId = firstAvail.MaKV ?? firstAvail.ma_kv ?? "";
        }

        const paint = () => {
          areaList.innerHTML = areas.map((area) => {
            const id = area.MaKV ?? area.ma_kv ?? "";
            const name = area.TenKV ?? area.ten_kv ?? id;
            const floor = area.TenTang ?? area.ten_tang ?? "Tầng B";
            const statusRaw = String(area.TrangThai ?? area.trang_thai ?? "CON_CHO").toUpperCase();
            const isFull = /DAY|FULL/.test(statusRaw);
            const isClosed = /DONG_CUA|BAO_TRI|CLOSED/.test(statusRaw);
            const isSelected = !isFull && !isClosed && id === selectedId;
            const total = Number(area.SucChua ?? area.suc_chua ?? 40);
            const free = area.ConTrong !== undefined ? Number(area.ConTrong) : (isFull || isClosed ? 0 : Math.max(1, Math.round(total * 0.4)));

            let cls = "zone-card";
            let statusText = "Còn trống";
            if (isFull) { cls += " zone-full"; statusText = "FULL"; }
            else if (isClosed) { cls += " zone-closed"; statusText = "Đóng cửa"; }
            else if (isSelected) { cls += " selected"; statusText = "Đang chọn"; }

            const slotText = (isFull || isClosed) ? `0/${total} chỗ trống` : `Còn ${free}/${total} chỗ trống`;
            return `
              <button type="button" class="${cls}" data-area-id="${esc(id)}" data-area-name="${esc(name)}" data-area-floor="${esc(floor)}" ${(isFull || isClosed) ? "disabled" : ""}>
                <div class="zone-card-top">
                  <span class="zone-name">${esc(name)}</span>
                  <span class="zone-status">${esc(statusText)}</span>
                </div>
                <div class="zone-slots">
                  <span class="zone-dot"></span>
                  <span>${esc(slotText)}</span>
                </div>
              </button>
            `;
          }).join("");

          const activeArea = areas.find((a) => (a.MaKV ?? a.ma_kv) === selectedId);
          areaSelect.value = selectedId;
          if (selectedLabel) {
            selectedLabel.innerHTML = activeArea
              ? `<span>📍</span><span>Đã chọn: ${esc(activeArea.TenTang ?? "Tầng B")} - ${esc(activeArea.TenKV ?? activeArea.MaKV)}</span>`
              : `<span>📍</span><span>Chưa chọn phân khu</span>`;
          }

          areaList.querySelectorAll("[data-area-id]:not([disabled])").forEach((btn) => {
            btn.addEventListener("click", () => {
              selectedId = btn.dataset.areaId;
              paint();
            });
          });
        };
        paint();
      } catch (error) {
        areaList.innerHTML = '<div class="empty-state">Không thể tải khu vực.</div>';
        notify(error.message || "Không thể tải khu vực.", "error");
      }
    };

    renderAreas();

    byId("assignForm")?.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!areaSelect.value) {
        notify("Vui lòng chọn một phân khu còn trống.", "error");
        return;
      }
      const button = event.currentTarget.querySelector('button[type="submit"]');
      setBusy(button, true, "Đang xác nhận...");
      try {
        const result = await postJson("/api/khu-vuc/chon-xe", readForm(event.currentTarget));
        notify(result.thong_bao || "Đã xác nhận vị trí đỗ xe.", "success");
        renderAreas();
      } catch (error) {
        notify(error.message || "Không thể cập nhật vị trí.", "error");
      } finally {
        setBusy(button, false);
      }
    });
  }

  // =========================================================================
  // PAGE 3: TÌM KIẾM XE (Search)
  // =========================================================================
  if (page === "search") {
    const areaSelect = byId("searchArea");
    const rowsEl = byId("vehicleResults");
    const summaryEl = byId("searchSummary");
    const zoneTitleEl = byId("matchedZoneTitle");
    const laneWrap = byId("laneMapWrap");
    const lanePins = byId("lanePins");
    const laneBox = byId("laneBox");

    request("/api/khu-vuc/theo-tang").then((result) => {
      asArray(result, ["khu_vuc", "danh_sach", "areas", "data"]).forEach((area) => {
        const id = area.MaKV ?? area.ma_kv ?? area.id;
        const name = area.TenKV ?? area.ten_kv ?? id;
        if (id) areaSelect.insertAdjacentHTML("beforeend", `<option value="${esc(id)}">${esc(name)}</option>`);
      });
    }).catch(() => {});

    const runSearch = async () => {
      const form = byId("vehicleSearchForm");
      const params = new URLSearchParams();
      Object.entries(readForm(form)).forEach(([k, v]) => { if (v) params.set(k, v); });
      rowsEl.innerHTML = '<div class="empty-state">Đang tìm kiếm...</div>';
      try {
        const result = await request(`/api/xe/tim-kiem?${params.toString()}`);
        const vehicles = asArray(result, ["danh_sach", "ket_qua", "xe", "data"]);
        summaryEl.textContent = `${vehicles.length} xe khớp`;
        if (!vehicles.length) {
          rowsEl.innerHTML = '<div class="empty-state">Không tìm thấy xe phù hợp.</div>';
          laneWrap.hidden = true;
          return;
        }
        const first = vehicles[0];
        zoneTitleEl.textContent = `${first.TenKV ?? first.MaKV ?? "Khu B1"} (${first.TenTang ?? "Tầng B"})`;

        let activeIndex = 0;
        const renderMatches = () => {
          rowsEl.innerHTML = vehicles.map((v, idx) => {
            const pos = v.ViTri ?? v.vi_tri ?? `#${String(idx * 8 + 6).padStart(2, "0")}`;
            return `
              <button type="button" class="match-item ${idx === activeIndex ? "active" : ""}" data-match-idx="${idx}">
                <span>${displayValue(v.BienSo ?? v.bien_so)} | Vị trí ${esc(pos)}</span>
                <span>${esc(v.TenKV ?? v.MaKV ?? "")}</span>
              </button>
            `;
          }).join("");

          // Render lane pins
          laneWrap.hidden = false;
          lanePins.innerHTML = "";
          laneBox.innerHTML = "";
          vehicles.forEach((v, idx) => {
            const pos = v.ViTri ?? v.vi_tri ?? `#${String(idx * 8 + 6).padStart(2, "0")}`;
            const num = parseInt(String(pos).replace(/\D/g, ""), 10) || (idx * 10 + 10);
            const pct = Math.max(8, Math.min(92, Math.round((num / 40) * 100)));
            const activeCls = idx === activeIndex ? "active" : "";
            lanePins.insertAdjacentHTML("beforeend", `<span class="lane-pin ${activeCls}" style="left:${pct}%;">${esc(pos)}</span>`);
            laneBox.insertAdjacentHTML("beforeend", `<span class="lane-marker-line ${activeCls}" style="left:${pct}%;"></span>`);
          });

          rowsEl.querySelectorAll("[data-match-idx]").forEach((btn) => {
            btn.addEventListener("click", () => {
              activeIndex = Number(btn.dataset.matchIdx);
              renderMatches();
            });
          });
        };
        renderMatches();
      } catch (error) {
        rowsEl.innerHTML = `<div class="empty-state">${esc(error.message || "Không thể tìm xe.")}</div>`;
      }
    };

    byId("vehicleSearchForm")?.addEventListener("submit", (e) => {
      e.preventDefault();
      runSearch();
    });
    runSearch();
  }

  // =========================================================================
  // PAGE 4: BÁO CÁO (Reports with SVG Line, Pie, and Bar Charts)
  // =========================================================================
  if (page === "reports") {
    const drawLineChart = (container, series) => {
      if (!container) return;
      const w = 640, h = 220, padL = 44, padR = 24, padT = 24, padB = 30;
      const plotW = w - padL - padR;
      const plotH = h - padT - padB;
      const maxVal = Math.max(1000, ...series.map((d) => Number(d.value) || 0));
      const stepX = series.length > 1 ? plotW / (series.length - 1) : plotW;

      const pts = series.map((d, i) => {
        const x = padL + i * stepX;
        const y = padT + plotH - ((Number(d.value) || 0) / maxVal) * plotH;
        return { x, y, ...d };
      });
      const poly = pts.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
      const area = `${padL},${padT + plotH} ${poly} ${pts[pts.length - 1]?.x.toFixed(1) || padL},${padT + plotH}`;

      const yTicks = [0, Math.round(maxVal / 2), maxVal];
      const gridLines = yTicks.map((val) => {
        const y = padT + plotH - (val / maxVal) * plotH;
        return `
          <line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="#e2e8f0" stroke-width="1"/>
          <text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="#64748b">${val}</text>
        `;
      }).join("");

      const circles = pts.map((p) => `
        <circle cx="${p.x}" cy="${p.y}" r="4.5" fill="#2563eb" stroke="#ffffff" stroke-width="2"/>
        <text x="${p.x}" y="${p.y - 10}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1e40af">${p.value}</text>
        <text x="${p.x}" y="${h - 8}" text-anchor="middle" font-size="10.5" fill="#475569">${esc(p.label)}</text>
      `).join("");

      container.innerHTML = `
        <svg viewBox="0 0 ${w} ${h}" width="100%" height="220" role="img" aria-label="Biểu đồ đường doanh thu">
          <defs>
            <linearGradient id="revGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#2563eb" stop-opacity="0.22"/>
              <stop offset="100%" stop-color="#2563eb" stop-opacity="0.02"/>
            </linearGradient>
          </defs>
          ${gridLines}
          <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="#94a3b8"/>
          <line x1="${padL}" y1="${padT + plotH}" x2="${w - padR}" y2="${padT + plotH}" stroke="#94a3b8"/>
          <polygon points="${area}" fill="url(#revGrad)"/>
          <polyline points="${poly}" fill="none" stroke="#2563eb" stroke-width="2.5" stroke-linejoin="round"/>
          ${circles}
        </svg>
      `;
    };

    const drawPieChart = (pieEl, legendEl, items) => {
      if (!pieEl || !legendEl) return;
      const colors = ["#2563eb", "#0d9488", "#f59e0b"];
      const textColors = ["#1e3a8a", "#0f766e", "#b45309"];
      const total = items.reduce((s, x) => s + (Number(x.DoanhThu ?? x.doanh_thu) || 0), 0) || 1;
      const r = 64, cx = 80, cy = 80;
      let startAngle = -Math.PI / 2;

      const slices = items.map((item, i) => {
        const val = Number(item.DoanhThu ?? item.doanh_thu) || 0;
        const angle = (val / total) * Math.PI * 2;
        const endAngle = startAngle + angle;
        const x1 = cx + r * Math.cos(startAngle);
        const y1 = cy + r * Math.sin(startAngle);
        const x2 = cx + r * Math.cos(endAngle);
        const y2 = cy + r * Math.sin(endAngle);
        const largeArc = angle > Math.PI ? 1 : 0;
        startAngle = endAngle;
        return `<path d="M ${cx} ${cy} L ${x1} ${y1} A ${r} ${r} 0 ${largeArc} 1 ${x2} ${y2} Z" fill="${colors[i % colors.length]}" stroke="#ffffff" stroke-width="2"/>`;
      }).join("");

      pieEl.innerHTML = `<svg viewBox="0 0 160 160" width="156" height="156">${slices}</svg>`;
      legendEl.innerHTML = items.map((item, i) => {
        const val = Number(item.DoanhThu ?? item.doanh_thu) || 0;
        const pct = ((val / total) * 100).toFixed(1).replace(".", ",");
        const label = vehicleName(item.LoaiXe ?? item.loai_xe).replace("Xe ô tô", "Ô tô").replace("Xe đạp điện", "Xe điện");
        return `
          <div class="legend-item" style="color:${textColors[i % textColors.length]};">
            <span class="legend-dot" style="background:${colors[i % colors.length]};"></span>
            <span>${esc(label)}: ${money(val)} (${pct}%)</span>
          </div>
        `;
      }).join("");
    };

    const drawBarChart = (container, slots) => {
      if (!container) return;
      const w = 520, h = 235, padL = 40, padR = 16, padT = 16, padB = 30;
      const plotW = w - padL - padR;
      const plotH = h - padT - padB;
      const maxVal = Math.max(400, ...slots.flatMap((s) => [Number(s.xe_vao) || 0, Number(s.xe_ra) || 0]));
      const groupW = plotW / Math.max(1, slots.length);

      const yTicks = [0, Math.round(maxVal / 2), maxVal];
      const grid = yTicks.map((val) => {
        const y = padT + plotH - (val / maxVal) * plotH;
        return `
          <line x1="${padL}" y1="${y}" x2="${w - padR}" y2="${y}" stroke="#e2e8f0"/>
          <text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="#64748b">${val}</text>
        `;
      }).join("");

      const bars = slots.map((s, i) => {
        const gx = padL + i * groupW + groupW / 2;
        const inH = ((Number(s.xe_vao) || 0) / maxVal) * plotH;
        const outH = ((Number(s.xe_ra) || 0) / maxVal) * plotH;
        return `
          <rect x="${gx - 26}" y="${padT + plotH - inH}" width="22" height="${inH}" rx="2" fill="#0d9488"/>
          <rect x="${gx + 4}" y="${padT + plotH - outH}" width="22" height="${outH}" rx="2" fill="#4f46e5"/>
          <text x="${gx}" y="${h - 8}" text-anchor="middle" font-size="10.5" fill="#475569">${esc(s.khung_gio)}</text>
        `;
      }).join("");

      container.innerHTML = `
        <svg viewBox="0 0 ${w} ${h}" width="100%" height="235" role="img" aria-label="Biểu đồ cột lưu lượng xe">
          ${grid}
          <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="#94a3b8"/>
          <line x1="${padL}" y1="${padT + plotH}" x2="${w - padR}" y2="${padT + plotH}" stroke="#94a3b8"/>
          ${bars}
        </svg>
      `;
    };

    const loadReport = async () => {
      const params = new URLSearchParams();
      const week = byId("revenueWeekSelect")?.value;
      const loaiXe = byId("revenueVehicleSelect")?.value;
      const khuVuc = byId("trafficAreaSelect")?.value;
      if (week) params.set("tuan", week);
      if (loaiXe) params.set("loai_xe", loaiXe);
      if (khuVuc) params.set("khu_vuc", khuVuc);

      try {
        const result = await request(`/api/quan-ly/bao-cao?${params.toString()}`);
        const rev = result.doanh_thu || {};
        const traf = result.luu_luong || {};

        byId("reportRevenueWeek").textContent = money(rev.tong_doanh_thu_tuan ?? rev.tong_doanh_thu ?? 4610000);
        byId("reportRevenueMonth").textContent = money(rev.tong_doanh_thu_thang ?? 19780000);

        const dailySeries = rev.theo_ngay || [
          { label: "07/12", value: 490 },
          { label: "08/12", value: 560 },
          { label: "09/12", value: 480 },
          { label: "10/12", value: 670 },
          { label: "11/12", value: 700 },
          { label: "12/12", value: 810 },
          { label: "13/12", value: 900 },
        ];
        drawLineChart(byId("revenueLineChart"), dailySeries);
        drawPieChart(byId("revenuePieChart"), byId("revenuePieLegend"), rev.danh_sach || []);

        byId("reportEntries").textContent = `${formatNum(traf.xe_vao ?? 1840)} lượt`;
        byId("reportExits").textContent = `${formatNum(traf.xe_ra ?? 1792)} lượt`;

        const hourly = traf.theo_khung_gio || [
          { khung_gio: "06h-09h", xe_vao: 320, xe_ra: 160 },
          { khung_gio: "09h-12h", xe_vao: 270, xe_ra: 288 },
          { khung_gio: "12h-17h", xe_vao: 360, xe_ra: 248 },
          { khung_gio: "17h-22h", xe_vao: 240, xe_ra: 350 },
        ];
        drawBarChart(byId("trafficBarChart"), hourly);

        const areaList = traf.theo_khu_vuc || traf.danh_sach || [];
        byId("trafficRows").innerHTML = areaList.length ? areaList.map((row) => `
          <tr>
            <td><strong>${displayValue(row.KhuVuc ?? row.khu_vuc ?? row.TenTang ?? row.LoaiXe)}</strong></td>
            <td class="text-center"><strong>${formatNum(row.LuotVao ?? row.xe_vao ?? 0)}</strong></td>
            <td class="text-center"><strong>${formatNum(row.LuotRa ?? row.xe_ra ?? 0)}</strong></td>
          </tr>
        `).join("") : '<tr><td colspan="3"><div class="empty-state">Không có dữ liệu.</div></td></tr>';
      } catch (error) {
        notify(error.message || "Không thể tải báo cáo.", "error");
      }
    };

    ["revenueWeekSelect", "revenueVehicleSelect", "trafficWeekSelect", "trafficAreaSelect"].forEach((id) => {
      byId(id)?.addEventListener("change", loadReport);
    });

    document.querySelectorAll("[data-export-report]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const type = btn.dataset.exportReport || "doanh_thu";
        try {
          const result = await request(`/api/quan-ly/bao-cao/xuat?loai_bao_cao=${encodeURIComponent(type)}&dinh_dang=csv`);
          notify(result.thong_bao || "Đã xuất báo cáo thành công.", "success");
        } catch (error) {
          notify(error.message || "Không thể xuất báo cáo.", "error");
        }
      });
    });

    loadReport();
  }

  // =========================================================================
  // PAGE 5: QUẢN LÝ NHÂN VIÊN (Staff)
  // =========================================================================
  if (page === "staff") {
    const form = byId("staffForm");
    const rows = byId("staffRows");
    const modeBadge = byId("staffModeBadge");
    const editIdInput = byId("staffEditModeId");

    const resetStaffForm = () => {
      form.reset();
      editIdInput.value = "";
      byId("staffId").readOnly = false;
      modeBadge.textContent = "Chế độ: Thêm mới nhân viên";
    };

    const fillStaffForm = (nv) => {
      const id = nv.MaNV ?? nv.ma_nv ?? "";
      editIdInput.value = id;
      byId("staffId").value = id;
      byId("staffId").readOnly = true;
      byId("staffName").value = nv.HoTen ?? nv.ho_ten ?? "";
      byId("staffPhone").value = nv.SoDienThoai ?? nv.so_dien_thoai ?? "";
      byId("staffAccount").value = nv.TaiKhoan ?? nv.tai_khoan ?? "";
      byId("staffPassword").value = "";
      byId("staffRole").value = nv.VaiTro ?? nv.vai_tro ?? "NHAN_VIEN_TRUC";
      byId("staffFloor").value = nv.MaTang ?? nv.ma_tang ?? "Tầng A";
      modeBadge.textContent = `Chế độ: Chỉnh sửa (${id})`;
      byId("staffFormCard").scrollIntoView({ behavior: "smooth", block: "start" });
    };

    const loadStaff = async () => {
      rows.innerHTML = '<tr><td colspan="6"><div class="empty-state">Đang tải danh sách...</div></td></tr>';
      try {
        const result = await request("/api/quan-ly/nhan-vien");
        const staff = asArray(result, ["nhan_vien", "danh_sach", "data"]);
        rows.innerHTML = staff.length ? staff.map((nv) => {
          const id = nv.MaNV ?? nv.ma_nv ?? "";
          return `
            <tr>
              <td><strong>${displayValue(id)}</strong></td>
              <td>${displayValue(nv.HoTen ?? nv.ho_ten)}</td>
              <td style="color:#4a658a;">${displayValue(nv.SoDienThoai ?? nv.so_dien_thoai)}</td>
              <td><strong style="color:var(--navy);">${vehicleName(nv.VaiTro ?? nv.vai_tro)}</strong></td>
              <td style="color:#1e4e8c;">${displayValue(nv.MaTang ?? nv.ma_tang)}</td>
              <td class="text-center">
                <div class="table-actions-inline">
                  <button class="btn btn-soft-navy btn-sm" type="button" data-edit-staff="${esc(id)}">Sửa</button>
                  <button class="btn btn-outline-navy btn-sm" type="button" data-delete-staff="${esc(id)}">Xóa</button>
                </div>
              </td>
            </tr>
          `;
        }).join("") : '<tr><td colspan="6"><div class="empty-state">Chưa có nhân viên nào.</div></td></tr>';

        rows.querySelectorAll("[data-edit-staff]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const nv = staff.find((x) => String(x.MaNV ?? x.ma_nv) === btn.dataset.editStaff);
            if (nv) fillStaffForm(nv);
          });
        });

        rows.querySelectorAll("[data-delete-staff]").forEach((btn) => {
          btn.addEventListener("click", async () => {
            if (!window.confirm(`Bạn có chắc muốn xóa nhân viên ${btn.dataset.deleteStaff}?`)) return;
            try {
              await request(`/api/quan-ly/nhan-vien/${encodeURIComponent(btn.dataset.deleteStaff)}`, { method: "DELETE" });
              notify("Đã xóa nhân viên.", "success");
              loadStaff();
            } catch (error) {
              notify(error.message || "Không thể xóa nhân viên.", "error");
            }
          });
        });
      } catch (error) {
        rows.innerHTML = `<tr><td colspan="6"><div class="empty-state">${esc(error.message)}</div></td></tr>`;
      }
    };

    document.querySelector("[data-reset-staff-form]")?.addEventListener("click", resetStaffForm);

    form?.addEventListener("submit", async (event) => {
      event.preventDefault();
      const data = readForm(form);
      const editId = data.EditMaNV;
      delete data.EditMaNV;
      if (!data.MatKhau) delete data.MatKhau;
      const button = form.querySelector('button[type="submit"]');
      setBusy(button, true, "Đang lưu...");
      try {
        await postJson(
          editId ? `/api/quan-ly/nhan-vien/${encodeURIComponent(editId)}` : "/api/quan-ly/nhan-vien",
          data,
          editId ? "PUT" : "POST"
        );
        notify(editId ? "Đã cập nhật nhân viên." : "Đã thêm nhân viên mới.", "success");
        resetStaffForm();
        loadStaff();
      } catch (error) {
        notify(error.message || "Không thể lưu nhân viên.", "error");
      } finally {
        setBusy(button, false);
      }
    });

    loadStaff();
  }

  // =========================================================================
  // PAGE 6: QUẢN LÝ KHU VỰC (Floors & Areas)
  // =========================================================================
  if (page === "areas") {
    let floors = [];
    let areas = [];
    let selectedFloorId = "";
    let selectedAreaId = "";

    const floorCardsEl = byId("floorCards");
    const areaRowsEl = byId("areaRows");
    const areaSectionTitle = byId("areaSectionTitle");
    const areaFloorSelect = byId("areaFloor");

    const populateAreaForm = (area) => {
      if (!area) {
        byId("areaEditKey").value = "";
        byId("areaCode").value = "";
        byId("areaCode").readOnly = false;
        byId("areaName").value = "";
        byId("areaCapacity").value = "";
        if (selectedFloorId) areaFloorSelect.value = selectedFloorId;
        return;
      }
      const id = area.MaKV ?? area.ma_kv ?? "";
      selectedAreaId = id;
      byId("areaEditKey").value = id;
      areaFloorSelect.value = area.MaTang ?? area.ma_tang ?? selectedFloorId;
      byId("areaCode").value = id;
      byId("areaName").value = area.TenKV ?? area.ten_kv ?? "";
      byId("areaCapacity").value = area.SucChua ?? area.suc_chua ?? "";
    };

    const renderAll = () => {
      if (!selectedFloorId && floors.length) {
        selectedFloorId = floors[0].MaTang ?? floors[0].ma_tang;
      }
      const activeFloor = floors.find((f) => (f.MaTang ?? f.ma_tang) === selectedFloorId);
      byId("floorId").value = activeFloor ? (activeFloor.MaTang ?? activeFloor.ma_tang) : "";
      byId("floorName").value = activeFloor ? (activeFloor.TenTang ?? activeFloor.ten_tang) : "";

      // Floor cards
      floorCardsEl.innerHTML = floors.length ? floors.map((f) => {
        const fid = f.MaTang ?? f.ma_tang;
        const fname = f.TenTang ?? f.ten_tang;
        const cap = areas
          .filter((a) => (a.MaTang ?? a.ma_tang) === fid)
          .reduce((sum, a) => sum + (Number(a.SucChua ?? a.suc_chua) || 0), 0) || (f.SucChua ?? 0);
        return `
          <button type="button" class="floor-tile ${fid === selectedFloorId ? "active" : ""}" data-select-floor="${esc(fid)}">
            <strong>${esc(fname)}</strong>
            <small>Sức chứa: ${cap}</small>
          </button>
        `;
      }).join("") : '<div class="empty-state">Chưa có tầng nào.</div>';

      // Floor dropdown in area detail panel
      areaFloorSelect.innerHTML = floors.map((f) => {
        const fid = f.MaTang ?? f.ma_tang;
        return `<option value="${esc(fid)}">${esc(f.TenTang ?? f.ten_tang)}</option>`;
      }).join("");
      if (selectedFloorId) areaFloorSelect.value = selectedFloorId;

      areaSectionTitle.textContent = `Danh sách khu vực - ${activeFloor ? (activeFloor.TenTang ?? activeFloor.ten_tang) : "Tất cả"}`;

      // Filtered areas for selected floor
      const visibleAreas = selectedFloorId
        ? areas.filter((a) => (a.MaTang ?? a.ma_tang) === selectedFloorId)
        : areas;

      if (visibleAreas.length && !visibleAreas.some((a) => (a.MaKV ?? a.ma_kv) === selectedAreaId)) {
        populateAreaForm(visibleAreas[0]);
      }

      areaRowsEl.innerHTML = visibleAreas.length ? visibleAreas.map((a) => {
        const aid = a.MaKV ?? a.ma_kv;
        const isSel = aid === selectedAreaId;
        return `
          <tr class="clickable-row ${isSel ? "selected-row" : ""}" data-select-area="${esc(aid)}">
            <td class="text-center" style="color:var(--navy-strong);font-weight:700;">${esc(aid)}</td>
            <td style="color:var(--navy-strong);">${esc(a.TenKV ?? a.ten_kv)}</td>
            <td class="text-center">${displayValue(a.SucChua ?? a.suc_chua)}</td>
            <td class="text-center">
              <button type="button" class="icon-trash-btn" data-delete-area="${esc(aid)}" title="Xóa khu vực">🗑</button>
            </td>
          </tr>
        `;
      }).join("") : '<tr><td colspan="4"><div class="empty-state">Chưa có khu vực trong tầng này.</div></td></tr>';

      floorCardsEl.querySelectorAll("[data-select-floor]").forEach((btn) => {
        btn.addEventListener("click", () => {
          selectedFloorId = btn.dataset.selectFloor;
          selectedAreaId = "";
          renderAll();
        });
      });

      areaRowsEl.querySelectorAll("[data-select-area]").forEach((tr) => {
        tr.addEventListener("click", (e) => {
          if (e.target.closest("[data-delete-area]")) return;
          const area = areas.find((x) => (x.MaKV ?? x.ma_kv) === tr.dataset.selectArea);
          if (area) {
            populateAreaForm(area);
            renderAll();
          }
        });
      });

      areaRowsEl.querySelectorAll("[data-delete-area]").forEach((btn) => {
        btn.addEventListener("click", async (e) => {
          e.stopPropagation();
          if (!window.confirm(`Xóa khu vực ${btn.dataset.deleteArea}?`)) return;
          try {
            await request(`/api/quan-ly/khu-vuc/${encodeURIComponent(btn.dataset.deleteArea)}`, { method: "DELETE" });
            notify("Đã xóa khu vực.", "success");
            loadAreas();
          } catch (err) {
            notify(err.message || "Không thể xóa khu vực.", "error");
          }
        });
      });
    };

    const loadAreas = async () => {
      try {
        const result = await request("/api/quan-ly/tang-khu-vuc");
        floors = asArray(result, ["tang", "danh_sach_tang", "floors"]);
        areas = asArray(result, ["khu_vuc", "danh_sach_khu_vuc", "areas"]);
        renderAll();
      } catch (error) {
        notify(error.message || "Không thể tải dữ liệu tầng & khu vực.", "error");
      }
    };

    // Floor buttons: add, edit, delete
    document.querySelectorAll("[data-floor-action]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const action = btn.dataset.floorAction;
        const tenTang = byId("floorName").value.trim();
        const maTang = byId("floorId").value.trim();
        try {
          if (action === "add") {
            if (!tenTang) return notify("Vui lòng nhập tên tầng.", "error");
            await postJson("/api/quan-ly/tang", { TenTang: tenTang }, "POST");
            notify("Đã thêm tầng mới.", "success");
          } else if (action === "edit") {
            if (!maTang || !tenTang) return notify("Chọn tầng cần sửa và nhập tên mới.", "error");
            await postJson(`/api/quan-ly/tang/${encodeURIComponent(maTang)}`, { TenTang: tenTang, TrangThai: "CON_CHO" }, "PUT");
            notify("Đã cập nhật tầng.", "success");
          } else if (action === "delete") {
            if (!maTang) return notify("Chọn tầng cần xóa.", "error");
            if (!window.confirm(`Xóa tầng ${tenTang || maTang}?`)) return;
            await request(`/api/quan-ly/tang/${encodeURIComponent(maTang)}`, { method: "DELETE" });
            selectedFloorId = "";
            notify("Đã xóa tầng.", "success");
          }
          loadAreas();
        } catch (err) {
          notify(err.message || "Thao tác tầng thất bại.", "error");
        }
      });
    });

    document.querySelector("[data-new-area]")?.addEventListener("click", () => {
      selectedAreaId = "";
      populateAreaForm(null);
      byId("areaCode").focus();
    });

    document.querySelector("[data-reset-area-form]")?.addEventListener("click", () => {
      populateAreaForm(null);
    });

    byId("areaForm")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const editKey = byId("areaEditKey").value.trim();
      const data = readForm(e.currentTarget);
      data.SucChua = Number(data.SucChua);
      const btn = e.currentTarget.querySelector('button[type="submit"]');
      setBusy(btn, true, "Đang lưu...");
      try {
        await postJson(
          editKey ? `/api/quan-ly/khu-vuc/${encodeURIComponent(editKey)}` : "/api/quan-ly/khu-vuc",
          data,
          editKey ? "PUT" : "POST"
        );
        notify("Đã lưu thông tin khu vực.", "success");
        loadAreas();
      } catch (err) {
        notify(err.message || "Không thể lưu khu vực.", "error");
      } finally {
        setBusy(btn, false);
      }
    });

    loadAreas();
  }

  // =========================================================================
  // PAGE 7: ĐỊNH GIÁ (Pricing)
  // =========================================================================
  if (page === "pricing") {
    const rows = byId("pricingRows");
    const loadPricing = async () => {
      try {
        const result = await request("/api/quan-ly/dinh-gia");
        const prices = asArray(result, ["bang_gia", "danh_sach", "data"]);
        rows.innerHTML = prices.length ? prices.map((price, idx) => {
          const ma = price.MaDG ?? price.ma_dg ?? "";
          const loai = vehicleName(price.LoaiXe ?? price.loai_xe ?? price.TenLoaiXe);
          const donVi = price.DonViTinh ?? price.don_vi_tinh ?? "1 ngày";
          const mucGia = price.MucGia ?? price.muc_gia ?? 0;
          const btnCls = idx === 0 ? "btn-navy" : "btn-soft-navy";
          return `
            <tr>
              <td><strong>${esc(ma)}</strong></td>
              <td><strong style="color:var(--navy);">${esc(loai)}</strong></td>
              <td style="color:#1e4e8c;">${esc(donVi)}</td>
              <td>
                <input class="pricing-input" type="number" min="0" step="1000" data-price-input="${esc(ma)}" value="${esc(mucGia)}" aria-label="Mức giá ${esc(loai)}">
              </td>
              <td class="text-center">
                <button class="btn ${btnCls} btn-sm" type="button" data-save-price="${esc(ma)}" style="min-width:110px;">Lưu</button>
              </td>
            </tr>
          `;
        }).join("") : '<tr><td colspan="5"><div class="empty-state">Chưa có mức giá nào.</div></td></tr>';

        rows.querySelectorAll("[data-save-price]").forEach((btn) => {
          btn.addEventListener("click", async () => {
            const ma = btn.dataset.savePrice;
            const input = rows.querySelector(`[data-price-input="${CSS.escape(ma)}"]`);
            const mucGia = Number(input?.value);
            setBusy(btn, true, "Đang lưu...");
            try {
              await postJson("/api/quan-ly/dinh-gia", { MaDG: ma, MucGia: mucGia }, "PUT");
              notify("Đã cập nhật mức giá.", "success");
            } catch (err) {
              notify(err.message || "Không thể cập nhật mức giá.", "error");
            } finally {
              setBusy(btn, false);
            }
          });
        });
      } catch (error) {
        rows.innerHTML = `<tr><td colspan="5"><div class="empty-state">${esc(error.message)}</div></td></tr>`;
      }
    };
    loadPricing();
  }
})();
