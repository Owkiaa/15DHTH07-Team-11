/*
  Logic tương tác Frontend cho 6 màn hình Web App DA-04 (100% Offline, zero native dialogs)
  Nhóm 11 — Lớp 15DHTH07
*/

document.addEventListener('DOMContentLoaded', () => {
  const FEATURE_KEYS = [
    'age', 'bp', 'bgr', 'bu', 'sc', 'sod', 'pot', 'hemo', 'pcv', 'wc', 'rc',
    'sg', 'al', 'su', 'rbc', 'pc', 'pcc', 'ba', 'htn', 'dm', 'cad', 'appet', 'pe', 'ane',
  ];

  let cacheMau = [];
  let cacheDacThu = null;
  let cacheBaselines = [];
  let sortState = { key: 'f1_mean', asc: false };
  let trainTimer = null;

  const loadedScreens = { 1: false, 2: false, 3: false, 4: false, 5: false, 6: false };

  function setStatus(type, msg, autoHideMs = 0) {
    const banner = document.getElementById('global-status-banner');
    const txt = document.getElementById('global-status-text');
    if (!banner || !txt) return;
    banner.className = `global-banner visible ${type}`;
    txt.textContent = msg;
    if (autoHideMs > 0) {
      setTimeout(() => {
        if (txt.textContent === msg) banner.classList.remove('visible');
      }, autoHideMs);
    }
  }

  document.getElementById('global-status-close')?.addEventListener('click', () => {
    document.getElementById('global-status-banner')?.classList.remove('visible');
  });

  async function apiFetch(url, options = {}, loadingText = null) {
    if (loadingText) setStatus('loading', loadingText);
    try {
      const resp = await fetch(url, options);
      if (!resp.ok) {
        let errDetail = `Lỗi HTTP ${resp.status}`;
        try {
          const errJson = await resp.json();
          if (errJson.detail) errDetail = errJson.detail;
        } catch (_) {}
        throw new Error(errDetail);
      }
      const data = await resp.json();
      if (loadingText) {
        document.getElementById('global-status-banner')?.classList.remove('visible');
      }
      return data;
    } catch (err) {
      setStatus(
        'error',
        `Không thể kết nối hoặc xử lý API (${url}): ${err.message}. Hãy kiểm tra server uvicorn đang chạy trên máy cục bộ.`
      );
      throw err;
    }
  }

  // Điều hướng 6 màn hình
  const navTabs = document.querySelectorAll('.nav-tab');
  const sections = document.querySelectorAll('.screen-section');

  function switchScreen(screenId) {
    navTabs.forEach((b) => b.classList.toggle('active', b.dataset.screen === String(screenId)));
    sections.forEach((s) => s.classList.toggle('active', s.id === `screen-${screenId}`));
    onScreenActivated(String(screenId));
  }

  navTabs.forEach((btn) => {
    btn.addEventListener('click', () => switchScreen(btn.dataset.screen));
  });

  function onScreenActivated(id) {
    if (id === '1' && !loadedScreens[1]) loadScreen1();
    if (id === '2' && !loadedScreens[2]) loadScreen2Presets();
    if (id === '4' && !loadedScreens[4]) loadScreen4(Number(document.getElementById('m4-k-slider')?.value || 5));
    if (id === '5' && !loadedScreens[5]) loadScreen5();
    if (id === '6' && !loadedScreens[6]) loadScreen6();
  }

  /* ==================== MÀN HÌNH 1: TỔNG QUAN DỮ LIỆU ==================== */
  async function loadScreen1() {
    try {
      const [tk, mauList] = await Promise.all([
        apiFetch('/api/thong_ke', {}, 'Đang tải thống kê 24 đặc trưng CKD...'),
        apiFetch('/api/mau'),
      ]);
      loadedScreens[1] = true;
      cacheMau = mauList;

      document.getElementById('stat-rows').textContent = tk.so_dong;
      document.getElementById('stat-cols').textContent = `${tk.chi_tiet_24_cot?.length || 24} cột`;
      document.getElementById('stat-missing').textContent = tk.tong_o_khuyet.toLocaleString('vi-VN');
      document.getElementById('stat-dup').textContent = tk.so_trung_lap;

      vePhanBoLop('chart-phan-bo-lop', tk.phan_bo_lop || {});
      veBarThieuDuLieu('chart-thieu-du-lieu', tk.so_o_khuyet_theo_cot || {});

      const tb24 = document.getElementById('table-thong-ke-24-body');
      tb24.innerHTML = (tk.chi_tiet_24_cot || []).map((r) => `
        <tr>
          <td><strong>${r.ten_cot.toUpperCase()}</strong></td>
          <td>${r.loai}</td>
          <td>${r.khuyet} (${r.ty_le_khuyet_pct}%)</td>
          <td>${r.min !== null ? r.min : `Mode: ${r.mode}`}</td>
          <td>${r.median !== null ? r.median : '—'}</td>
          <td>${r.mean !== null ? r.mean : '—'}</td>
          <td>${r.std !== null ? r.std : '—'}</td>
          <td>${r.max !== null ? r.max : `${r.so_nhom} nhóm`}</td>
        </tr>
      `).join('');

      renderSampleTable(mauList);
      populatePresetDropdown(mauList);
    } catch (_) {}
  }

  function renderSampleTable(mauList) {
    const tbody = document.getElementById('table-mau-body');
    if (!tbody) return;
    tbody.innerHTML = mauList.map((m, idx) => {
      const c = m.chi_so;
      const badgeCls = m.chan_doan_thuc_te === 'ckd' ? 'ckd' : 'notckd';
      return `
        <tr>
          <td>#${m.id_benh_nhan}</td>
          <td><span class="badge ${badgeCls}">${m.chan_doan_thuc_te.toUpperCase()}</span></td>
          <td>${m.so_o_khuyet}/24</td>
          <td>${c.age ?? '?'}</td>
          <td>${c.sg ?? '?'}</td>
          <td>${c.al ?? '?'}</td>
          <td>${c.hemo ?? '?'}</td>
          <td>${c.sc ?? '?'}</td>
          <td>${c.htn ?? '?'} / ${c.dm ?? '?'}</td>
          <td><button type="button" class="btn btn-secondary btn-use-sample" data-idx="${idx}" style="padding: 0.35rem 0.75rem; font-size: 0.78rem;">Sử dụng mẫu này</button></td>
        </tr>
      `;
    }).join('');

    tbody.querySelectorAll('.btn-use-sample').forEach((btn) => {
      btn.addEventListener('click', () => {
        const idx = Number(btn.dataset.idx);
        const sample = cacheMau[idx];
        if (!sample) return;
        fillForm24(sample.chi_so);
        document.getElementById('m2-preset-select').value = String(idx);
        loadedScreens[2] = true;
        switchScreen('2');
        setStatus('success', `Đã nạp hồ sơ Bệnh nhân #${sample.id_benh_nhan} (${sample.chan_doan_thuc_te.toUpperCase()}, khuyết ${sample.so_o_khuyet}/24 ô).`, 3500);
      });
    });
  }

  function populatePresetDropdown(mauList) {
    const sel = document.getElementById('m2-preset-select');
    if (!sel) return;
    sel.innerHTML = mauList.map((m, idx) =>
      `<option value="${idx}">Bệnh nhân #${m.id_benh_nhan} — ${m.chan_doan_thuc_te.toUpperCase()} (Khuyết ${m.so_o_khuyet}/24 ô)</option>`
    ).join('');
  }

  /* ==================== MÀN HÌNH 2: CHẨN ĐOÁN 24 CHỈ SỐ ==================== */
  async function loadScreen2Presets() {
    if (!cacheMau.length) {
      try {
        cacheMau = await apiFetch('/api/mau', {}, 'Đang tải danh sách hồ sơ mẫu...');
        populatePresetDropdown(cacheMau);
      } catch (_) {
        return;
      }
    }
    loadedScreens[2] = true;
    if (cacheMau[0]) fillForm24(cacheMau[0].chi_so);
  }

  function fillForm24(chiSo) {
    FEATURE_KEYS.forEach((key) => {
      const el = document.getElementById(`inp-${key}`);
      if (!el) return;
      const val = chiSo[key];
      if (val === null || val === undefined || val === '') {
        el.value = '';
      } else {
        el.value = String(val);
      }
    });
  }

  document.getElementById('btn-load-preset')?.addEventListener('click', () => {
    const idx = Number(document.getElementById('m2-preset-select')?.value || 0);
    if (cacheMau[idx]) {
      fillForm24(cacheMau[idx].chi_so);
      setStatus('success', `Đã nạp hồ sơ mẫu #${cacheMau[idx].id_benh_nhan}.`, 2500);
    }
  });

  document.getElementById('btn-clear-form')?.addEventListener('click', () => {
    fillForm24({});
    setStatus('success', 'Đã xóa trắng 24 ô xét nghiệm (tất cả là khuyết ?).', 2500);
  });

  document.getElementById('btn-predict')?.addEventListener('click', async () => {
    const chiSo = {};
    FEATURE_KEYS.forEach((key) => {
      const el = document.getElementById(`inp-${key}`);
      const raw = el ? el.value.trim() : '';
      chiSo[key] = raw === '' ? null : raw;
    });
    const moHinh = document.getElementById('m2-model-select')?.value || 'knn_pca';

    try {
      const res = await apiFetch('/api/du_doan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ chi_so: chiSo, mo_hinh: moHinh }),
      }, 'Đang nội suy Z-score KNN và đối chiếu 4 mô hình...');

      const badge = document.getElementById('m2-result-badge');
      badge.className = `badge ${res.ket_qua === 'ckd' ? 'ckd' : 'notckd'}`;
      badge.textContent = res.ket_qua === 'ckd' ? 'DƯƠNG TÍNH (CKD)' : 'ÂM TÍNH (NOT CKD)';

      document.getElementById('m2-result-title').textContent = res.chan_doan_tieng_viet;
      document.getElementById('m2-result-model').textContent = `Mô hình hiển thị: ${res.mo_hinh_duoc_chon}`;
      document.getElementById('m2-prob-ckd').textContent = `${res.xac_suat_ckd}%`;
      document.getElementById('m2-prob-notckd').textContent = `${res.xac_suat_notckd}%`;
      document.getElementById('m2-latency').textContent = res.thoi_gian_suy_luan_ms;
      document.getElementById('m2-imputed-cnt').textContent = res.so_o_da_dien;

      document.getElementById('m2-warnings-list').innerHTML = (res.canh_bao_lam_sang || [])
        .map((w) => `<li>${w}</li>`)
        .join('');

      const cmpOrder = ['baseline_da_so', 'knn_goc_24_chieu', 'knn_sklearn', 'knn_pca_5_chieu'];
      document.getElementById('m2-compare-body').innerHTML = cmpOrder
        .filter((k) => res.so_sanh_canh_nhau && res.so_sanh_canh_nhau[k])
        .map((k) => {
          const item = res.so_sanh_canh_nhau[k];
          const bCls = item.ket_qua === 'ckd' ? 'ckd' : 'notckd';
          return `
            <tr>
              <td><strong>${item.ten || k}</strong></td>
              <td><span class="badge ${bCls}">${item.ket_qua.toUpperCase()}</span></td>
              <td><strong>${item.xac_suat_ckd}%</strong></td>
            </tr>
          `;
        }).join('');
    } catch (_) {}
  });

  /* ==================== MÀN HÌNH 3: HUẤN LUYỆN & DỪNG ==================== */
  document.getElementById('btn-train')?.addEventListener('click', async () => {
    const payload = {
      n_neighbors: Number(document.getElementById('m3-k-knn').value || 5),
      weights: document.getElementById('m3-weights').value,
      chien_luoc_dien: document.getElementById('m3-impute').value,
      k_pca: Number(document.getElementById('m3-k-pca').value || 5),
      test_size: Number(document.getElementById('m3-test-size').value || 0.2),
    };
    try {
      await apiFetch('/api/train', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      document.getElementById('btn-train').disabled = true;
      document.getElementById('btn-stop-train').disabled = false;
      if (trainTimer) clearInterval(trainTimer);
      trainTimer = setInterval(pollTrainStatus, 350);
    } catch (_) {}
  });

  document.getElementById('btn-stop-train')?.addEventListener('click', async () => {
    try {
      const resp = await apiFetch('/api/train/stop', { method: 'POST' });
      document.getElementById('m3-progress-status').textContent = resp.thong_bao;
      setStatus('success', resp.thong_bao, 3000);
    } catch (_) {}
  });

  async function pollTrainStatus() {
    try {
      const st = await apiFetch('/api/train/status');
      document.getElementById('m3-progress-bar').style.width = `${st.tien_do}%`;
      document.getElementById('m3-progress-pct').textContent = `${st.tien_do}%`;
      document.getElementById('m3-progress-status').textContent = st.thong_bao;
      if (st.nhat_ky && st.nhat_ky.length) {
        const box = document.getElementById('m3-log-box');
        box.textContent = st.nhat_ky.join('\n');
        box.scrollTop = box.scrollHeight;
      }
      if (!st.dang_chay) {
        clearInterval(trainTimer);
        trainTimer = null;
        document.getElementById('btn-train').disabled = false;
        document.getElementById('btn-stop-train').disabled = true;
        if (st.ket_qua) renderTrainResult(st.ket_qua);
      }
    } catch (_) {
      clearInterval(trainTimer);
      trainTimer = null;
      document.getElementById('btn-train').disabled = false;
      document.getElementById('btn-stop-train').disabled = true;
    }
  }

  function renderTrainResult(kq) {
    document.getElementById('m3-acc').textContent = `${kq.accuracy}%`;
    document.getElementById('m3-f1').textContent = `${kq.f1}%`;
    document.getElementById('m3-prec').textContent = `${kq.precision}%`;
    document.getElementById('m3-rec').textContent = `${kq.recall}%`;
    document.getElementById('m3-auc').textContent = `${kq.auc}%`;
    document.getElementById('m3-time').textContent = `${kq.thoi_gian_giay}s`;

    const cm = kq.confusion_matrix || [[0, 0], [0, 0]];
    document.getElementById('m3-cm-tn').textContent = `${cm[0][0]} (TN)`;
    document.getElementById('m3-cm-fp').textContent = `${cm[0][1]} (FP)`;
    document.getElementById('m3-cm-fn').textContent = `${cm[1][0]} (FN)`;
    document.getElementById('m3-cm-tp').textContent = `${cm[1][1]} (TP)`;

    const perBody = document.getElementById('m3-per-class-body');
    perBody.innerHTML = (kq.per_class_metrics || []).map((row) => `
      <tr>
        <td><strong>${row.lop}</strong></td>
        <td>${row.precision}%</td>
        <td>${row.recall}%</td>
        <td><strong>${row.f1}%</strong></td>
        <td>${row.support}</td>
      </tr>
    `).join('');
  }

  /* ==================== MÀN HÌNH 4: PCA & KHÔNG GIAN CON ==================== */
  async function loadScreen4(k) {
    try {
      const [pcaData, gocList] = await Promise.all([
        apiFetch(`/api/pca?k=${k}`, {}, `Đang cập nhật không gian PCA k = ${k}...`),
        apiFetch('/api/goc_chinh'),
      ]);
      loadedScreens[4] = true;

      document.getElementById('m4-k-label').textContent = `k = ${pcaData.k_duoc_chon}`;
      document.getElementById('m4-pc1-var').textContent = `${pcaData.phuong_sai_pc1}%`;
      document.getElementById('m4-pc2-var').textContent = `${pcaData.phuong_sai_pc2}%`;
      document.getElementById('m4-cum-var').textContent = `${pcaData.tong_phuong_sai_k}%`;

      veScreePlot('chart-scree', pcaData.scree_data, pcaData.k_duoc_chon);
      vePerfCurvePCA('chart-pca-perf', pcaData.perf_curve, pcaData.k_duoc_chon);
      veScatterPCA2D('chart-pca-scatter', pcaData.diem_scatter);

      document.getElementById('table-loadings-body').innerHTML = (pcaData.loadings || []).map((r) => `
        <tr>
          <td><strong>${r.dac_trung.toUpperCase()}</strong></td>
          <td>${r.pc1}</td>
          <td>${r.pc2}</td>
          <td><strong>${r.do_lon_pc1}</strong></td>
        </tr>
      `).join('');

      document.getElementById('table-goc-chinh-body').innerHTML = (gocList || []).map((g) => `
        <tr>
          <td><strong>k = ${g.k}</strong></td>
          <td>${Number(g.goc_drop_median).toFixed(2)}°</td>
          <td>${Number(g.goc_drop_knn).toFixed(2)}°</td>
          <td>${Number(g.goc_median_knn).toFixed(2)}°</td>
        </tr>
      `).join('');
    } catch (_) {}
  }

  document.getElementById('m4-k-slider')?.addEventListener('input', (e) => {
    const kVal = Number(e.target.value);
    document.getElementById('m4-k-label').textContent = `k = ${kVal}`;
    loadScreen4(kVal);
  });

  /* ==================== MÀN HÌNH 5: BẢNG TỔNG KẾT & SORT + CSV ==================== */
  async function loadScreen5() {
    try {
      const data = await apiFetch('/api/results', {}, 'Đang tải bảng kết quả 50 lượt CV & 8 Baselines...');
      loadedScreens[5] = true;
      cacheBaselines = data.baselines || [];

      veDuongCong3Nhanh('chart-3-nhanh', data.ba_nhanh || []);
      veBarBaselinesWithError('chart-baselines-bar', cacheBaselines);
      renderBaselinesTable();

      const selCsv = document.getElementById('m5-csv-select');
      const files = data.danh_sach_csv || ['so_sanh_baselines.csv'];
      selCsv.innerHTML = files.map((f) => `<option value="${f}">${f}</option>`).join('');
    } catch (_) {}
  }

  function renderBaselinesTable() {
    const sorted = [...cacheBaselines].sort((a, b) => {
      const va = a[sortState.key];
      const vb = b[sortState.key];
      if (typeof va === 'string') return sortState.asc ? va.localeCompare(vb) : vb.localeCompare(va);
      return sortState.asc ? Number(va) - Number(vb) : Number(vb) - Number(va);
    });

    document.getElementById('table-baselines-body').innerHTML = sorted.map((r) => `
      <tr>
        <td><strong>${r.mo_hinh}</strong></td>
        <td>${(r.accuracy_mean * 100).toFixed(2)}% ± ${(r.accuracy_std * 100).toFixed(2)}%</td>
        <td><strong>${(r.f1_mean * 100).toFixed(2)}% ± ${(r.f1_std * 100).toFixed(2)}%</strong></td>
        <td>${(r.recall_mean * 100).toFixed(2)}%</td>
        <td>${(r.precision_mean * 100).toFixed(2)}%</td>
        <td>${Number(r.p_value_wilcoxon).toExponential(2)}</td>
      </tr>
    `).join('');
  }

  document.querySelectorAll('#table-baselines th.sortable').forEach((th) => {
    th.addEventListener('click', () => {
      const key = th.dataset.sort;
      if (sortState.key === key) {
        sortState.asc = !sortState.asc;
      } else {
        sortState.key = key;
        sortState.asc = key === 'mo_hinh' || key === 'p_value_wilcoxon';
      }
      renderBaselinesTable();
    });
  });

  document.getElementById('btn-download-csv')?.addEventListener('click', () => {
    const file = document.getElementById('m5-csv-select')?.value || 'so_sanh_baselines.csv';
    window.location.href = `/api/download_csv?ten_tep=${encodeURIComponent(file)}`;
  });

  /* ==================== MÀN HÌNH 6: ĐẶC THÙ ĐỀ TÀI DA-04 ==================== */
  let selectedPatientId = null;

  async function loadScreen6() {
    try {
      cacheDacThu = await apiFetch('/api/dac_thu', {}, 'Đang tải bản đồ ô khuyết 400×24 & góc chính...');
      loadedScreens[6] = true;
      if (selectedPatientId === null && cacheDacThu.cac_id_khuyet_nhieu?.length) {
        selectedPatientId = cacheDacThu.cac_id_khuyet_nhieu[0];
      }
      renderScreen6Canvas();
      renderSelectedPatientDetail(selectedPatientId);
      runDropSimulation();
    } catch (_) {}
  }

  function renderSelectedPatientDetail(pid) {
    if (!cacheDacThu || pid === null || !cacheDacThu.thong_tin_benh_nhan?.[pid]) return;
    const info = cacheDacThu.thong_tin_benh_nhan[pid];
    const titleEl = document.getElementById('m6-detail-title');
    const badgeEl = document.getElementById('m6-detail-badge');
    const cntEl = document.getElementById('m6-detail-missing-count');
    const colsEl = document.getElementById('m6-detail-missing-cols');
    const gridEl = document.getElementById('m6-detail-grid');
    if (!titleEl || !gridEl) return;

    titleEl.textContent = `Hồ sơ Bệnh nhân #${info.id}`;
    badgeEl.className = `badge ${info.phan_lop === 'ckd' ? 'ckd' : 'notckd'}`;
    badgeEl.textContent = info.phan_lop === 'ckd' ? 'CKD (Dương tính)' : 'NOT CKD (Âm tính)';
    cntEl.textContent = `Khuyết ${info.so_o_khuyet}/24 chỉ số${info.so_o_khuyet >= 5 ? ' — Thuộc nhóm MNAR (≥ 5 ô)' : ''}`;

    const missingCols = info.cac_cot_khuyet || [];
    if (missingCols.length) {
      colsEl.style.color = '#fda4af';
      colsEl.textContent = `Các ô bị khuyết (?): ${missingCols.map((c) => c.toUpperCase()).join(', ')}`;
    } else {
      colsEl.style.color = '#6ee7b7';
      colsEl.textContent = 'Hồ sơ hoàn chỉnh 24/24 chỉ số (không có ô khuyết — thuộc 158 ca chân lý gốc).';
    }

    const vals = info.gia_tri || {};
    gridEl.innerHTML = (cacheDacThu.feature_names || []).map((col) => {
      const v = vals[col];
      const isMiss = v === null || v === undefined;
      return `
        <div style="padding: 0.35rem 0.5rem; border-radius: 6px; background: ${isMiss ? 'rgba(244, 63, 94, 0.16)' : '#0f172a'}; border: 1px solid ${isMiss ? 'rgba(251, 113, 133, 0.55)' : 'rgba(148, 163, 184, 0.2)'}; display: flex; justify-content: space-between; gap: 0.35rem;">
          <span style="color: #94a3b8; font-weight: 600;">${col.toUpperCase()}</span>
          <strong style="color: ${isMiss ? '#fda4af' : '#f8fafc'};">${isMiss ? '? (Khuyết)' : v}</strong>
        </div>
      `;
    }).join('');
  }

  function renderScreen6Canvas() {
    if (!cacheDacThu) return;
    const onlyHeavy = Boolean(document.getElementById('m6-filter-missing')?.checked);
    veMaTranKhuyetCanvas(
      'canvas-missing-map',
      cacheDacThu.ma_tran_khuyet,
      cacheDacThu.thong_tin_benh_nhan,
      cacheDacThu.feature_names,
      onlyHeavy,
      selectedPatientId
    );
    veScatter3HeTrucCanvas('canvas-3-branches', cacheDacThu.diem_3_nhanh, cacheDacThu.goc_lech_k2, {
      mode: document.getElementById('m6-pca-mode')?.value || 'overlay',
      showDrop: Boolean(document.getElementById('m6-show-drop')?.checked),
      showMedian: Boolean(document.getElementById('m6-show-median')?.checked),
      showKnn: Boolean(document.getElementById('m6-show-knn')?.checked),
    });
  }

  document.getElementById('canvas-missing-map')?.addEventListener('click', (e) => {
    if (!cacheDacThu) return;
    const pid = layIdBenhNhanTuToaDoCanvas('canvas-missing-map', e.clientX, cacheDacThu.ma_tran_khuyet.length);
    if (pid === null) return;
    selectedPatientId = pid;
    renderScreen6Canvas();
    renderSelectedPatientDetail(pid);
  });

  document.getElementById('m6-btn-send-m2')?.addEventListener('click', () => {
    if (!cacheDacThu || selectedPatientId === null) return;
    const info = cacheDacThu.thong_tin_benh_nhan?.[selectedPatientId];
    if (!info || !info.gia_tri) return;
    fillForm24(info.gia_tri);
    loadedScreens[2] = true;
    switchScreen('2');
    setStatus('success', `Đã nạp Bệnh nhân #${info.id} (${info.phan_lop.toUpperCase()}, khuyết ${info.so_o_khuyet}/24 ô) từ Bản đồ khuyết sang Màn hình 2.`, 3500);
  });

  document.getElementById('m6-filter-missing')?.addEventListener('change', renderScreen6Canvas);
  document.getElementById('m6-pca-mode')?.addEventListener('change', renderScreen6Canvas);
  document.getElementById('m6-show-drop')?.addEventListener('change', renderScreen6Canvas);
  document.getElementById('m6-show-median')?.addEventListener('change', renderScreen6Canvas);
  document.getElementById('m6-show-knn')?.addEventListener('change', renderScreen6Canvas);

  async function runDropSimulation() {
    const pct = Number(document.getElementById('m6-drop-slider')?.value || 10);
    const method = document.getElementById('m6-method-select')?.value || 'knn';
    document.getElementById('m6-drop-val').textContent = `${pct}%`;
    try {
      const sim = await apiFetch('/api/mo_phong_xoa_them', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ti_le_xoa: pct / 100.0, phuong_phap: method }),
      });
      document.getElementById('m6-sim-angle').textContent = `${sim.goc_lech_do}°`;
      document.getElementById('m6-sim-nrmse').textContent = `${sim.rmse_chuan_hoa} σ`;
      document.getElementById('m6-sim-cat').textContent = `${sim.ti_le_sai_hm_pct}%`;
      document.getElementById('m6-sim-cells').textContent = `${sim.so_o_bi_xoa} ô`;
    } catch (_) {}
  }

  document.getElementById('m6-drop-slider')?.addEventListener('input', (e) => {
    document.getElementById('m6-drop-val').textContent = `${e.target.value}%`;
  });
  document.getElementById('m6-drop-slider')?.addEventListener('change', runDropSimulation);
  document.getElementById('m6-method-select')?.addEventListener('change', runDropSimulation);

  // Khởi động mặc định Màn hình 1
  loadScreen1();
});
