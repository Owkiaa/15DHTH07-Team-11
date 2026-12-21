/*
  Module HTML5 Canvas tùy biến cho Màn hình 6 (Đặc thù Đề tài DA-04):
  1. Bản đồ Ma trận Ô khuyết (400 bệnh nhân x 24 xét nghiệm) hỗ trợ bấm chọn dòng để xem hồ sơ.
  2. Đối chiếu Không gian 2D PCA (k=2) của 3 nhánh:
     - Chế độ Chồng 3 đám mây trên cùng mặt phẳng 2D (hình dạng khác nhau: ● tròn / ▲ tam giác / ■ vuông + nút bật/tắt).
     - Chế độ 3 khung tách song song (phân biệt CKD ▲ vs Not CKD ● bằng cả hình dạng lẫn màu sắc).
*/

const _MISSING_MAP_GEOM = {
  displayW: 920,
  displayH: 290,
  padLeft: 88,
  padRight: 24,
  padTop: 36,
  padBottom: 38,
};

function layIdBenhNhanTuToaDoCanvas(canvasId, clientX, nRows = 400) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return null;
  const rect = canvas.getBoundingClientRect();
  if (rect.width <= 0) return null;
  const xCss = ((clientX - rect.left) / rect.width) * _MISSING_MAP_GEOM.displayW;
  const plotW = _MISSING_MAP_GEOM.displayW - _MISSING_MAP_GEOM.padLeft - _MISSING_MAP_GEOM.padRight;
  if (xCss < _MISSING_MAP_GEOM.padLeft || xCss > _MISSING_MAP_GEOM.padLeft + plotW) return null;
  const idx = Math.floor(((xCss - _MISSING_MAP_GEOM.padLeft) / plotW) * nRows);
  return Math.max(0, Math.min(nRows - 1, idx));
}

function veMaTranKhuyetCanvas(
  canvasId,
  matKhuyet,
  thongTinBn,
  featureNames,
  chiHienKhuyetNhieu = false,
  selectedId = null
) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !matKhuyet || !matKhuyet.length) return;

  const ctx = canvas.getContext('2d');
  const dpr = window.devicePixelRatio || 1;
  const { displayW, displayH, padLeft, padRight, padTop, padBottom } = _MISSING_MAP_GEOM;

  canvas.width = displayW * dpr;
  canvas.height = displayH * dpr;
  canvas.style.width = `${displayW}px`;
  canvas.style.height = `${displayH}px`;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

  ctx.fillStyle = '#060911';
  ctx.fillRect(0, 0, displayW, displayH);

  const plotW = displayW - padLeft - padRight;
  const plotH = displayH - padTop - padBottom;

  const nRows = matKhuyet.length;
  const nCols = featureNames.length;
  const colW = plotW / nRows;
  const rowH = plotH / nCols;

  for (let i = 0; i < nRows; i++) {
    const info = thongTinBn[i];
    const isHighlight = info.so_o_khuyet >= 5;
    if (chiHienKhuyetNhieu && !isHighlight) continue;

    const x = padLeft + i * colW;
    for (let j = 0; j < nCols; j++) {
      const y = padTop + j * rowH;
      const missing = matKhuyet[i][j] === 1;
      if (missing) {
        ctx.fillStyle = info.phan_lop === 'ckd' ? '#fb7185' : '#fbbf24';
      } else {
        ctx.fillStyle = isHighlight ? 'rgba(59, 130, 246, 0.25)' : 'rgba(56, 189, 248, 0.20)';
      }
      ctx.fillRect(x, y, Math.max(colW, 1.5), Math.max(rowH - 0.5, 1.5));
    }
  }

  // Đánh dấu bệnh nhân đang được bấm chọn
  if (selectedId !== null && selectedId >= 0 && selectedId < nRows) {
    const sx = padLeft + (selectedId + 0.5) * colW;
    ctx.strokeStyle = '#22d3ee';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(sx, padTop - 4);
    ctx.lineTo(sx, padTop + plotH + 4);
    ctx.stroke();

    ctx.fillStyle = '#22d3ee';
    ctx.font = 'bold 10px system-ui, sans-serif';
    ctx.textAlign = sx > displayW - 95 ? 'right' : 'left';
    ctx.textBaseline = 'bottom';
    ctx.fillText(`BN #${selectedId}`, sx > displayW - 95 ? sx - 4 : sx + 4, padTop - 6);
  }

  // Nhãn trục Y: 24 chỉ số
  ctx.fillStyle = '#cbd5e1';
  ctx.font = '600 10px system-ui, sans-serif';
  ctx.textAlign = 'right';
  ctx.textBaseline = 'middle';
  for (let j = 0; j < nCols; j += 2) {
    const y = padTop + (j + 0.5) * rowH;
    ctx.fillText(featureNames[j].toUpperCase(), padLeft - 8, y);
  }

  // Nhãn trục X: Chỉ số bệnh nhân 0..399
  ctx.textAlign = 'center';
  ctx.textBaseline = 'top';
  [0, 100, 200, 250, 300, 399].forEach((id) => {
    const x = padLeft + (id / nRows) * plotW;
    ctx.fillText(`#${id}`, x, padTop + plotH + 6);
  });
  ctx.fillStyle = '#94a3b8';
  ctx.font = 'bold 11px system-ui, sans-serif';
  ctx.fillText('Chỉ số Bệnh nhân (ID 0–249: CKD | ID 250–399: Not CKD — Nhấn chuột để xem hồ sơ)', padLeft + plotW / 2, padTop + plotH + 22);

  // Chú giải trên cùng
  ctx.fillStyle = '#f8fafc';
  ctx.font = 'bold 11.5px system-ui, sans-serif';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'top';
  ctx.fillText('Hồng = Ô khuyết ở CKD | Vàng = Ô khuyết ở Not CKD | Xanh = Giá trị đầy đủ | Vạch cyan = BN đang chọn', padLeft, 10);
}

function _drawShape(ctx, shape, x, y, r, filled, strokeColor, fillColor) {
  ctx.beginPath();
  if (shape === 'circle') {
    ctx.arc(x, y, r, 0, Math.PI * 2);
  } else if (shape === 'triangle') {
    ctx.moveTo(x, y - r * 1.25);
    ctx.lineTo(x + r * 1.15, y + r * 0.95);
    ctx.lineTo(x - r * 1.15, y + r * 0.95);
    ctx.closePath();
  } else if (shape === 'square') {
    ctx.rect(x - r, y - r, r * 2, r * 2);
  }
  if (filled) {
    ctx.fillStyle = fillColor;
    ctx.fill();
  }
  ctx.strokeStyle = strokeColor;
  ctx.lineWidth = filled ? 0.7 : 1.3;
  ctx.stroke();
}

function veScatter3HeTrucCanvas(
  canvasId,
  diem3Nhanh,
  gocLechK2,
  options = { mode: 'overlay', showDrop: true, showMedian: true, showKnn: true }
) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !diem3Nhanh) return;

  const mode = options.mode || 'overlay';
  const visibleBranches = {
    drop: options.showDrop !== false,
    median: options.showMedian !== false,
    knn: options.showKnn !== false,
  };

  const ctx = canvas.getContext('2d');
  const dpr = window.devicePixelRatio || 1;
  const displayW = 720;
  const displayH = 320;

  canvas.width = displayW * dpr;
  canvas.height = displayH * dpr;
  canvas.style.width = `${displayW}px`;
  canvas.style.height = `${displayH}px`;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

  ctx.fillStyle = '#060911';
  ctx.fillRect(0, 0, displayW, displayH);

  if (mode === 'overlay') {
    const padLeft = 52;
    const padRight = 22;
    const padTop = 44;
    const padBottom = 42;
    const plotW = displayW - padLeft - padRight;
    const plotH = displayH - padTop - padBottom;

    ctx.fillStyle = '#0f172a';
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.32)';
    ctx.lineWidth = 1;
    ctx.fillRect(padLeft, padTop, plotW, plotH);
    ctx.strokeRect(padLeft, padTop, plotW, plotH);

    // Tiêu đề & góc lệch k=2
    ctx.fillStyle = '#f8fafc';
    ctx.font = 'bold 12px system-ui, sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText(
      `Chồng 3 đám mây PCA (k=2) — Góc lệch: Drop↔Median ${gocLechK2.drop_vs_median}° | Drop↔KNN ${gocLechK2.drop_vs_knn}° | Median↔KNN ${gocLechK2.median_vs_knn}°`,
      padLeft,
      18
    );
    ctx.fillStyle = '#cbd5e1';
    ctx.font = '600 10.5px system-ui, sans-serif';
    ctx.fillText(
      'Ký hiệu chống mù màu: ● Tròn = Bỏ dòng | ▲ Tam giác = Trung vị | ■ Vuông = KNN Z-score (Đậm = CKD, Rỗng viền = Not CKD)',
      padLeft,
      35
    );

    const activeKeys = ['knn', 'median', 'drop'].filter((k) => visibleBranches[k]);
    if (!activeKeys.length) {
      ctx.fillStyle = '#cbd5e1';
      ctx.font = 'bold 13px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('Hãy chọn ít nhất 1 nhánh điền khuyết ở hộp kiểm phía trên để hiển thị.', padLeft + plotW / 2, padTop + plotH / 2);
      return;
    }

    let minX = -6, maxX = 6, minY = -5, maxY = 5;
    activeKeys.forEach((k) => {
      (diem3Nhanh[k] || []).forEach((pt) => {
        if (pt.x < minX) minX = pt.x;
        if (pt.x > maxX) maxX = pt.x;
        if (pt.y < minY) minY = pt.y;
        if (pt.y > maxY) maxY = pt.y;
      });
    });

    const mapX = (v) => padLeft + 16 + ((v - minX) / Math.max(maxX - minX, 1e-6)) * (plotW - 32);
    const mapY = (v) => padTop + plotH - 14 - ((v - minY) / Math.max(maxY - minY, 1e-6)) * (plotH - 28);

    // Lưới trục tọa độ 0
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.25)';
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.moveTo(mapX(0), padTop);
    ctx.lineTo(mapX(0), padTop + plotH);
    ctx.moveTo(padLeft, mapY(0));
    ctx.lineTo(padLeft + plotW, mapY(0));
    ctx.stroke();
    ctx.setLineDash([]);

    const branchStyle = {
      knn: { shape: 'square', fill: 'rgba(244, 114, 182, 0.58)', stroke: '#f472b6', r: 3.1 },
      median: { shape: 'triangle', fill: 'rgba(251, 191, 36, 0.58)', stroke: '#fbbf24', r: 3.4 },
      drop: { shape: 'circle', fill: 'rgba(56, 189, 248, 0.72)', stroke: '#38bdf8', r: 3.2 },
    };

    activeKeys.forEach((k) => {
      const st = branchStyle[k];
      (diem3Nhanh[k] || []).forEach((pt) => {
        const isCkd = pt.nhan === 'ckd';
        _drawShape(ctx, st.shape, mapX(pt.x), mapY(pt.y), st.r, isCkd, st.stroke, st.fill);
      });
    });

    // Nhãn trục X & Y
    ctx.fillStyle = '#cbd5e1';
    ctx.font = 'bold 11px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Thành phần chính thứ nhất — PC1 (đơn vị chuẩn hóa Z)', padLeft + plotW / 2, padTop + plotH + 22);

    ctx.save();
    ctx.translate(18, padTop + plotH / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText('Thành phần chính PC2', 0, 0);
    ctx.restore();
    return;
  }

  // Chế độ 2: Tách 3 khung song song (mỗi khung phân biệt CKD ▲ và Not CKD ●)
  const panels = [
    { key: 'drop', title: `1. Bỏ dòng (n=${diem3Nhanh.drop.length})`, sub: `Lệch KNN: ${gocLechK2.drop_vs_knn}°` },
    { key: 'median', title: `2. Điền Trung vị (n=${diem3Nhanh.median.length})`, sub: `Lệch Drop: ${gocLechK2.drop_vs_median}°` },
    { key: 'knn', title: `3. Điền KNN Z-score (n=${diem3Nhanh.knn.length})`, sub: `Lệch Median: ${gocLechK2.median_vs_knn}°` },
  ];

  const padX = 18;
  const gap = 16;
  const panelW = (displayW - padX * 2 - gap * 2) / 3;
  const panelTop = 44;
  const panelH = displayH - panelTop - 38;

  panels.forEach((p, idx) => {
    const ox = padX + idx * (panelW + gap);
    ctx.fillStyle = '#0f172a';
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.3)';
    ctx.lineWidth = 1;
    ctx.fillRect(ox, panelTop, panelW, panelH);
    ctx.strokeRect(ox, panelTop, panelW, panelH);

    ctx.fillStyle = '#f8fafc';
    ctx.font = 'bold 12px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(p.title, ox + panelW / 2, 16);
    ctx.fillStyle = '#22d3ee';
    ctx.font = '600 11px system-ui, sans-serif';
    ctx.fillText(p.sub, ox + panelW / 2, 33);

    if (!visibleBranches[p.key]) {
      ctx.fillStyle = '#94a3b8';
      ctx.font = '600 11px system-ui, sans-serif';
      ctx.fillText('(Đã ẩn nhánh này)', ox + panelW / 2, panelTop + panelH / 2);
      return;
    }

    const pts = diem3Nhanh[p.key] || [];
    if (!pts.length) return;
    let minX = -6, maxX = 6, minY = -5, maxY = 5;
    pts.forEach((pt) => {
      if (pt.x < minX) minX = pt.x;
      if (pt.x > maxX) maxX = pt.x;
      if (pt.y < minY) minY = pt.y;
      if (pt.y > maxY) maxY = pt.y;
    });

    const mapX = (v) => ox + 12 + ((v - minX) / Math.max(maxX - minX, 1e-6)) * (panelW - 24);
    const mapY = (v) => panelTop + panelH - 12 - ((v - minY) / Math.max(maxY - minY, 1e-6)) * (panelH - 24);

    ctx.strokeStyle = 'rgba(148, 163, 184, 0.25)';
    ctx.setLineDash([3, 3]);
    ctx.beginPath();
    ctx.moveTo(mapX(0), panelTop);
    ctx.lineTo(mapX(0), panelTop + panelH);
    ctx.moveTo(ox, mapY(0));
    ctx.lineTo(ox + panelW, mapY(0));
    ctx.stroke();
    ctx.setLineDash([]);

    pts.forEach((pt) => {
      if (pt.nhan === 'ckd') {
        _drawShape(ctx, 'triangle', mapX(pt.x), mapY(pt.y), 3.0, true, '#f43f5e', 'rgba(251, 113, 133, 0.80)');
      } else {
        _drawShape(ctx, 'circle', mapX(pt.x), mapY(pt.y), 2.7, true, '#0284c7', 'rgba(56, 189, 248, 0.82)');
      }
    });

    ctx.fillStyle = '#cbd5e1';
    ctx.font = '600 10px system-ui, sans-serif';
    ctx.fillText('▲ CKD  |  ● Not CKD (PC1 vs PC2)', ox + panelW / 2, panelTop + panelH + 18);
  });
}
