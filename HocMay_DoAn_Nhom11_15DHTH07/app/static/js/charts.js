/*
  Thư viện biểu đồ khoa học Chart.js cho DA-04 (100% Offline)
  Đầy đủ nhãn trục + đơn vị, dải sai lệch chuẩn (± std) và đường đánh dấu k PCA.
*/

const _CHARTS = {};

function _destroyChart(id) {
  if (_CHARTS[id]) {
    _CHARTS[id].destroy();
    delete _CHARTS[id];
  }
}

function _baseTooltipOpts() {
  return {
    backgroundColor: 'rgba(15, 23, 42, 0.96)',
    titleColor: '#f8fafc',
    bodyColor: '#e2e8f0',
    borderColor: 'rgba(148, 163, 184, 0.45)',
    borderWidth: 1,
    padding: 10,
  };
}

const verticalKMarkerPlugin = {
  id: 'verticalKMarker',
  afterDatasetsDraw(chart, args, pluginOptions) {
    if (!pluginOptions || pluginOptions.activeIndex === undefined || pluginOptions.activeIndex === null) return;
    const xScale = chart.scales.x;
    const yScale = chart.scales.y;
    if (!xScale || !yScale) return;
    let xPixel;
    if (pluginOptions.isLinearX) {
      xPixel = xScale.getPixelForValue(pluginOptions.activeIndex);
    } else {
      xPixel = xScale.getPixelForValue(pluginOptions.activeIndex);
    }
    if (xPixel < xScale.left || xPixel > xScale.right) return;
    const ctx = chart.ctx;
    ctx.save();
    ctx.beginPath();
    ctx.setLineDash([5, 4]);
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#fbbf24';
    ctx.moveTo(xPixel, yScale.top);
    ctx.lineTo(xPixel, yScale.bottom);
    ctx.stroke();
    ctx.fillStyle = '#fef3c7';
    ctx.font = 'bold 11px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(pluginOptions.label || 'k đang chọn', xPixel, yScale.top + 12);
    ctx.restore();
  },
};

const horizontalErrorBarPlugin = {
  id: 'horizontalErrorBars',
  afterDatasetsDraw(chart, args, pluginOptions) {
    if (!pluginOptions || !Array.isArray(pluginOptions.stds)) return;
    const xScale = chart.scales.x;
    const meta = chart.getDatasetMeta(0);
    if (!meta || !meta.data) return;
    const ctx = chart.ctx;
    ctx.save();
    ctx.strokeStyle = '#f8fafc';
    ctx.lineWidth = 1.6;
    meta.data.forEach((bar, idx) => {
      const meanVal = chart.data.datasets[0].data[idx];
      const stdVal = pluginOptions.stds[idx] || 0;
      const xLow = xScale.getPixelForValue(Math.max(0, meanVal - stdVal));
      const xHigh = xScale.getPixelForValue(Math.min(100, meanVal + stdVal));
      const yPos = bar.y;
      ctx.beginPath();
      ctx.moveTo(xLow, yPos);
      ctx.lineTo(xHigh, yPos);
      ctx.moveTo(xLow, yPos - 4);
      ctx.lineTo(xLow, yPos + 4);
      ctx.moveTo(xHigh, yPos - 4);
      ctx.lineTo(xHigh, yPos + 4);
      ctx.stroke();
    });
    ctx.restore();
  },
};

/* Màn hình 1a: Phân bố hai lớp */
function vePhanBoLop(canvasId, phanBo) {
  _destroyChart(canvasId);
  const el = document.getElementById(canvasId);
  if (!el) return;
  const ckd = phanBo.ckd || 250;
  const notckd = phanBo.notckd || 150;
  _CHARTS[canvasId] = new Chart(el.getContext('2d'), {
    type: 'bar',
    data: {
      labels: ['Mắc bệnh thận mạn (CKD = 1)', 'Không mắc bệnh (Not CKD = 0)'],
      datasets: [{
        label: 'Số bệnh nhân (mẫu)',
        data: [ckd, notckd],
        backgroundColor: ['rgba(251, 113, 133, 0.78)', 'rgba(52, 211, 153, 0.78)'],
        borderColor: ['#fb7185', '#34d399'],
        borderWidth: 1.5,
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: _baseTooltipOpts(),
      },
      scales: {
        x: {
          title: { display: true, text: 'Nhãn chẩn đoán lâm sàng', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1' },
          grid: { display: false },
        },
        y: {
          beginAtZero: true,
          max: 280,
          title: { display: true, text: 'Số lượng bệnh nhân (người)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1' },
          grid: { color: 'rgba(148, 163, 184, 0.14)' },
        },
      },
    },
  });
}

/* Màn hình 1b: Bar Chart số ô khuyết theo 24 thuộc tính */
function veBarThieuDuLieu(canvasId, missingDict) {
  _destroyChart(canvasId);
  const el = document.getElementById(canvasId);
  if (!el) return;
  const entries = Object.entries(missingDict)
    .filter(([k]) => k !== 'classification')
    .sort((a, b) => b[1] - a[1]);

  _CHARTS[canvasId] = new Chart(el.getContext('2d'), {
    type: 'bar',
    data: {
      labels: entries.map(([k]) => k.toUpperCase()),
      datasets: [{
        label: 'Số ô khuyết (?)',
        data: entries.map(([, v]) => v),
        backgroundColor: entries.map(([, v]) =>
          v > 80 ? 'rgba(251, 113, 133, 0.85)' : v > 30 ? 'rgba(251, 191, 36, 0.85)' : 'rgba(96, 165, 250, 0.78)'
        ),
        borderRadius: 4,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: _baseTooltipOpts(),
      },
      scales: {
        x: {
          title: { display: true, text: 'Tên 24 chỉ số xét nghiệm', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1', font: { size: 10 }, maxRotation: 60, minRotation: 35 },
          grid: { display: false },
        },
        y: {
          beginAtZero: true,
          title: { display: true, text: 'Số ô thiếu / 400 mẫu (ô)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1' },
          grid: { color: 'rgba(148, 163, 184, 0.14)' },
        },
      },
    },
  });
}

/* Màn hình 4a: Scree Plot 24 thành phần kèm vạch đánh dấu k đang chọn */
function veScreePlot(canvasId, screeData, activeK) {
  _destroyChart(canvasId);
  const el = document.getElementById(canvasId);
  if (!el) return;

  _CHARTS[canvasId] = new Chart(el.getContext('2d'), {
    type: 'bar',
    data: {
      labels: screeData.map((d) => d.pc),
      datasets: [
        {
          label: 'Tích lũy (%)',
          data: screeData.map((d) => d.phuong_sai_tich_luy),
          type: 'line',
          borderColor: '#22d3ee',
          backgroundColor: '#22d3ee',
          borderWidth: 2.5,
          tension: 0.25,
          pointRadius: 2.5,
          yAxisID: 'y',
        },
        {
          label: 'Phương sai riêng (%)',
          data: screeData.map((d) => d.phuong_sai_rieng),
          backgroundColor: screeData.map((_, i) =>
            i < activeK ? 'rgba(59, 130, 246, 0.85)' : 'rgba(148, 163, 184, 0.28)'
          ),
          borderRadius: 4,
          yAxisID: 'y',
        },
      ],
    },
    plugins: [verticalKMarkerPlugin],
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#cbd5e1' } },
        tooltip: _baseTooltipOpts(),
        verticalKMarker: { activeIndex: activeK - 1, label: `k = ${activeK}` },
      },
      scales: {
        x: {
          title: { display: true, text: 'Thành phần chính (PC1 .. PC24)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1', font: { size: 10 } },
          grid: { display: false },
        },
        y: {
          beginAtZero: true,
          max: 105,
          title: { display: true, text: 'Phương sai giải thích (%)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1', callback: (v) => `${v}%` },
          grid: { color: 'rgba(148, 163, 184, 0.14)' },
        },
      },
    },
  });
}

/* Màn hình 4b: Đường cong F1 & Acc theo số chiều k (từ 50 lượt CV) */
function vePerfCurvePCA(canvasId, perfCurve, activeK) {
  _destroyChart(canvasId);
  const el = document.getElementById(canvasId);
  if (!el || !perfCurve || !perfCurve.length) return;

  const idxMatch = perfCurve.findIndex((d) => d.k === activeK);
  _CHARTS[canvasId] = new Chart(el.getContext('2d'), {
    type: 'line',
    data: {
      labels: perfCurve.map((d) => `k=${d.k}`),
      datasets: [
        {
          label: 'Nhánh 3: KNN + PCA — F1 (%)',
          data: perfCurve.map((d) => d.knn_f1),
          borderColor: '#34d399',
          backgroundColor: 'rgba(52, 211, 153, 0.15)',
          borderWidth: 2.5,
          tension: 0.25,
          pointRadius: 3.5,
        },
        {
          label: 'Nhánh 2: Median + PCA — F1 (%)',
          data: perfCurve.map((d) => d.median_f1),
          borderColor: '#fbbf24',
          borderWidth: 2,
          borderDash: [4, 3],
          tension: 0.25,
          pointRadius: 3,
        },
        {
          label: 'Nhánh 1: Bỏ dòng + PCA — F1 (%)',
          data: perfCurve.map((d) => d.drop_f1),
          borderColor: '#fb7185',
          borderWidth: 2,
          borderDash: [2, 2],
          tension: 0.25,
          pointRadius: 3,
        },
      ],
    },
    plugins: [verticalKMarkerPlugin],
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#cbd5e1', font: { size: 11 } } },
        tooltip: _baseTooltipOpts(),
        verticalKMarker: idxMatch >= 0 ? { activeIndex: idxMatch, label: `k=${activeK}` } : null,
      },
      scales: {
        x: {
          title: { display: true, text: 'Số chiều không gian con PCA (k)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1' },
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
        },
        y: {
          min: 90,
          max: 100.5,
          title: { display: true, text: 'Điểm F1-Score (%) [CV 50 lượt]', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1', callback: (v) => `${v}%` },
          grid: { color: 'rgba(148, 163, 184, 0.14)' },
        },
      },
    },
  });
}

/* Màn hình 4c: Scatter 2D PC1 vs PC2 cho 400 bệnh nhân */
function veScatterPCA2D(canvasId, points) {
  _destroyChart(canvasId);
  const el = document.getElementById(canvasId);
  if (!el || !points) return;

  const ckdPts = points.filter((p) => p.nhan === 'ckd').map((p) => ({ x: p.x, y: p.y, meta: p }));
  const okPts = points.filter((p) => p.nhan !== 'ckd').map((p) => ({ x: p.x, y: p.y, meta: p }));

  _CHARTS[canvasId] = new Chart(el.getContext('2d'), {
    type: 'scatter',
    data: {
      datasets: [
        {
          label: '▲ Mắc bệnh thận mạn (CKD, n=250)',
          data: ckdPts,
          backgroundColor: 'rgba(251, 113, 133, 0.78)',
          borderColor: '#f43f5e',
          pointStyle: 'triangle',
          pointRadius: 5,
          pointHoverRadius: 7,
        },
        {
          label: '● Không bệnh (Not CKD, n=150)',
          data: okPts,
          backgroundColor: 'rgba(56, 189, 248, 0.80)',
          borderColor: '#0284c7',
          pointStyle: 'circle',
          pointRadius: 4,
          pointHoverRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { labels: { color: '#cbd5e1' } },
        tooltip: {
          ..._baseTooltipOpts(),
          callbacks: {
            label(ctx) {
              const m = ctx.raw.meta;
              return `BN #${m.id} (${m.nhan}): PC1=${m.x}, PC2=${m.y} | Hemo=${m.hemo ?? '?'}, SC=${m.sc ?? '?'}, Khuyết=${m.so_khuyet}/24`;
            },
          },
        },
      },
      scales: {
        x: {
          title: { display: true, text: 'Thành phần chính PC1 (đơn vị chuẩn hóa Z)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1' },
          grid: { color: 'rgba(148, 163, 184, 0.14)' },
        },
        y: {
          title: { display: true, text: 'Thành phần chính PC2 (đơn vị chuẩn hóa Z)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1' },
          grid: { color: 'rgba(148, 163, 184, 0.14)' },
        },
      },
    },
  });
}

/* Màn hình 5a: Đường cong F1 theo k PCA (3 nhánh KÈM DẢI ± 1 STD) */
function veDuongCong3Nhanh(canvasId, baNhanhData) {
  _destroyChart(canvasId);
  const el = document.getElementById(canvasId);
  if (!el) return;

  const dropRows = baNhanhData.filter((r) => r.nhanh === 'drop');
  const medRows = baNhanhData.filter((r) => r.nhanh === 'median');
  const knnRows = baNhanhData.filter((r) => r.nhanh === 'knn');
  const labels = knnRows.map((r) => `k=${r.k_pca}`);

  const makeRibbon = (rows, label, lineColor, bandColor) => {
    const upper = rows.map((r) => Math.min(100.0, Number(((r.f1_mean + r.f1_std) * 100).toFixed(2))));
    const mean = rows.map((r) => Number((r.f1_mean * 100).toFixed(2)));
    const lower = rows.map((r) => Math.max(85.0, Number(((r.f1_mean - r.f1_std) * 100).toFixed(2))));
    return [
      {
        label: `${label} (+std)`,
        data: upper,
        borderColor: 'transparent',
        backgroundColor: bandColor,
        pointRadius: 0,
        fill: '+1',
        tension: 0.25,
      },
      {
        label,
        data: mean,
        borderColor: lineColor,
        backgroundColor: bandColor,
        borderWidth: 2.5,
        pointRadius: 3.5,
        fill: '+1',
        tension: 0.25,
      },
      {
        label: `${label} (-std)`,
        data: lower,
        borderColor: 'transparent',
        backgroundColor: 'transparent',
        pointRadius: 0,
        fill: false,
        tension: 0.25,
      },
    ];
  };

  _CHARTS[canvasId] = new Chart(el.getContext('2d'), {
    type: 'line',
    data: {
      labels,
      datasets: [
        ...makeRibbon(dropRows, '1. Bỏ dòng khuyết (n=158)', '#fb7185', 'rgba(251, 113, 133, 0.14)'),
        ...makeRibbon(medRows, '2. Điền Trung vị/Mốt (n=400)', '#fbbf24', 'rgba(251, 191, 36, 0.14)'),
        ...makeRibbon(knnRows, '3. Điền KNN Z-score (n=400)', '#34d399', 'rgba(52, 211, 153, 0.16)'),
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: {
            color: '#cbd5e1',
            filter: (item) => !item.text.includes('(+std)') && !item.text.includes('(-std)'),
          },
        },
        tooltip: _baseTooltipOpts(),
      },
      scales: {
        x: {
          title: { display: true, text: 'Số chiều không gian con PCA (k)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1' },
          grid: { color: 'rgba(148, 163, 184, 0.1)' },
        },
        y: {
          min: 85,
          max: 100.5,
          title: { display: true, text: 'F1-Score Trung bình ± Std (%)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1', callback: (v) => `${v}%` },
          grid: { color: 'rgba(148, 163, 184, 0.14)' },
        },
      },
    },
  });
}

/* Màn hình 5b: Biểu đồ cột ngang 8 Mô hình Đối chiếu KÈM THANH SAI SỐ (± std) */
function veBarBaselinesWithError(canvasId, baselinesData) {
  _destroyChart(canvasId);
  const el = document.getElementById(canvasId);
  if (!el || !baselinesData || !baselinesData.length) return;

  const sorted = [...baselinesData].sort((a, b) => b.f1_mean - a.f1_mean);
  const stds = sorted.map((r) => Number((r.f1_std * 100).toFixed(2)));

  _CHARTS[canvasId] = new Chart(el.getContext('2d'), {
    type: 'bar',
    data: {
      labels: sorted.map((r) => r.mo_hinh.replace(/^\d+\.\s*/, '')),
      datasets: [{
        label: 'F1-Score (%)',
        data: sorted.map((r) => Number((r.f1_mean * 100).toFixed(2))),
        backgroundColor: sorted.map((r) =>
          r.mo_hinh.includes('PCA') ? 'rgba(52, 211, 153, 0.85)'
          : r.mo_hinh.includes('đa số') ? 'rgba(251, 113, 133, 0.78)'
          : 'rgba(96, 165, 250, 0.78)'
        ),
        borderColor: '#1e293b',
        borderWidth: 1,
        borderRadius: 4,
      }],
    },
    plugins: [horizontalErrorBarPlugin],
    options: {
      indexAxis: 'y',
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: _baseTooltipOpts(),
        horizontalErrorBars: { stds },
      },
      scales: {
        x: {
          min: 70,
          max: 101,
          title: { display: true, text: 'F1-Score ± Độ lệch chuẩn (% trên 50 lượt CV)', color: '#cbd5e1', font: { weight: 'bold' } },
          ticks: { color: '#cbd5e1', callback: (v) => `${v}%` },
          grid: { color: 'rgba(148, 163, 184, 0.14)' },
        },
        y: {
          ticks: { color: '#cbd5e1', font: { size: 11 } },
          grid: { display: false },
        },
      },
    },
  });
}
