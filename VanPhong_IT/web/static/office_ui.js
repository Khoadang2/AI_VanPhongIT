/* Lớp giao diện thêm vào index.html: bảng việc theo quy trình, thanh số liệu, tạo việc, mô phỏng, bàn giao giữa các bàn.
   Chỉ dùng biến toàn cục đã có của index.html (A, scene, THREE, say, handle, tx, tz, dist). Không đổi logic 3D cũ. */
(function () {
  'use strict';
  const G = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const PRIO = { low: 'Thấp', medium: 'Vừa', high: 'Cao', critical: 'Khẩn' };
  const STATUS = { in_progress: 'Đang làm', done: 'Xong', error: 'Lỗi', interrupted: 'Dừng giữa chừng', queued_in_run: 'Chờ' };
  const S = { tab: 'all', open: null, board: { tasks: [], stats: {}, running: false }, prio: 'medium', panel: true };

  const css = document.createElement('style');
  css.textContent = `
  #ou{position:fixed;left:14px;top:84px;width:332px;max-height:calc(100vh - 230px);z-index:4;display:flex;flex-direction:column;
    background:#0b1220d9;backdrop-filter:blur(14px);border:1px solid #47556999;border-radius:18px;box-shadow:0 12px 32px #0009;color:#e2e8f0;font:13px system-ui,sans-serif}
  #ou.min #ouBody{display:none}
  #ouHd{display:flex;align-items:center;justify-content:space-between;padding:12px 14px;border-bottom:1px solid #47556966;font-weight:600}
  #ouBody{display:flex;flex-direction:column;min-height:0}
  #ou button{font:inherit;color:inherit;cursor:pointer}
  .ouBtn{padding:7px 12px;border-radius:10px;border:1px solid #475569;background:#1e293b}
  .ouBtn:hover{background:#334155}.ouBtn.pri{background:#38bdf8;border-color:#38bdf8;color:#04121f;font-weight:600}
  #ouTabs{display:flex;gap:4px;padding:8px 10px}
  #ouTabs button{flex:1;padding:6px 0;border:0;border-radius:8px;background:transparent;color:#94a3b8}
  #ouTabs button.on{background:#1e293b;color:#f8fafc}
  #ouList{overflow:auto;padding:4px 10px 12px;display:flex;flex-direction:column;gap:8px}
  .ouCard{padding:10px 12px;border:1px solid #334155;border-radius:12px;background:#111a2e;cursor:pointer}
  .ouCard:hover{border-color:#38bdf8}
  .ouRow{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:11px;color:#94a3b8}
  .ouTitle{margin:6px 0;font-size:13px;color:#f1f5f9}
  .ouBar{height:5px;border-radius:5px;background:#1e293b;overflow:hidden}.ouBar i{display:block;height:100%;background:#38bdf8}
  .ouBar.done i{background:#22c55e}.ouBar.error i{background:#f87171}
  .ouTag{padding:1px 7px;border-radius:6px;background:#1e293b;font-size:10px}
  .ouTag.high,.ouTag.critical{color:#fbbf24}.ouTag.done{color:#4ade80}.ouTag.error,.ouTag.interrupted{color:#f87171}
  .ouSec{margin:14px 0 6px;font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:#64748b}
  .ouStage{display:flex;align-items:center;gap:8px;padding:4px 0;color:#64748b}
  .ouStage b{margin-left:auto;font-weight:400;font-size:11px}
  .ouDot{width:12px;height:12px;border-radius:50%;border:2px solid #475569;flex:none}
  .ouStage.done{color:#e2e8f0}.ouStage.done .ouDot{background:#22c55e;border-color:#22c55e}
  .ouStage.active{color:#fff}.ouStage.active .ouDot{border-color:#a78bfa;box-shadow:0 0 0 3px #a78bfa44}
  .ouStage.error .ouDot{background:#f87171;border-color:#f87171}.ouStage.skipped{opacity:.4}
  .ouLi{padding:3px 0;color:#cbd5e1;line-height:1.4}.ouLi.done{text-decoration:line-through;color:#64748b}
  .ouLi small{display:block;color:#64748b;font-size:10px}
  #ouModal{position:fixed;inset:0;z-index:30;display:none;align-items:center;justify-content:center;background:#020617aa}
  #ouModal>div{width:min(460px,94vw);background:#111a2e;border:1px solid #475569;border-radius:18px;padding:20px;color:#e2e8f0;font:13px system-ui,sans-serif}
  #ouModal input,#ouModal textarea{width:100%;box-sizing:border-box;margin:6px 0 8px;padding:10px;border-radius:10px;border:1px solid #475569;background:#0b1220;color:#f8fafc;font:inherit}
  #ouModal .pr{display:flex;gap:6px;margin:6px 0 14px}.pr button{flex:1;padding:7px;border-radius:9px;border:1px solid #334155;background:#0b1220;color:#cbd5e1;cursor:pointer}
  .pr button.on{background:#334155;color:#fff}
  .ouNote{margin-top:12px;color:#64748b;font-size:11px}
  #ouChip{position:fixed;left:14px;top:84px;z-index:4;display:none;align-items:center;gap:10px;max-width:332px;padding:10px 14px;border-radius:14px;
    border:1px solid #22c55e88;background:#0b1220e6;backdrop-filter:blur(14px);color:#e2e8f0;font:13px system-ui,sans-serif;text-align:left;cursor:pointer;box-shadow:0 8px 24px #0008}
  #ouChip:hover{border-color:#4ade80}#ouChip b{color:#4ade80}#ouChip small{display:block;margin-top:2px;color:#94a3b8;font-size:11px}
  #ouView{position:fixed;inset:0;z-index:31;display:none;align-items:center;justify-content:center;background:#020617cc}
  #ouView>div{width:min(980px,94vw);height:min(720px,88vh);display:flex;flex-direction:column;background:#0b1220;border:1px solid #475569;border-radius:16px;color:#e2e8f0;font:13px system-ui,sans-serif;overflow:hidden}
  #ouVHd{display:flex;gap:8px;align-items:center;padding:10px 14px;border-bottom:1px solid #334155}
  #ouVHd .t{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#ouVHd .t small{color:#64748b;margin-left:6px}
  #ouVHd button{font:inherit;color:inherit;cursor:pointer}
  #ouVBody{flex:1;min-height:0;overflow:auto}
  #ouVBody pre{margin:0;padding:14px;font:12px/1.5 ui-monospace,Consolas,monospace;white-space:pre-wrap;word-break:break-word;color:#cbd5e1}
  #ouVBody iframe{display:block;width:100%;height:100%;border:0;background:#fff}
  .ouFile{display:flex;align-items:center;gap:6px;padding:6px 0}
  .ouFile>span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .ouFile small{display:block;color:#64748b;font-size:10px;overflow:hidden;text-overflow:ellipsis}
  .ouFinal{padding:10px;border:1px solid #334155;border-radius:10px;background:#0b1220;color:#cbd5e1;white-space:pre-wrap;line-height:1.45;max-height:220px;overflow:auto;font-size:12px;margin-bottom:6px}
  @media(max-width:900px){#ou,#ouChip{display:none!important}}`;
  document.head.appendChild(css);

  const root = document.createElement('div');
  root.innerHTML = `<div id="ou"><div id="ouHd"><span>Bảng việc</span><span><button class="ouBtn pri" id="ouNew">+ Việc mới</button> <button class="ouBtn" id="ouMin" aria-label="Thu gọn">−</button></span></div>
  <div id="ouBody"><div id="ouTabs"></div><div id="ouList"></div></div></div>
  <button id="ouChip" type="button"></button>
  <div id="ouView"><div><div id="ouVHd"></div><div id="ouVBody"></div></div></div>
  <div id="ouModal"><div><b style="font-size:15px">Việc mới</b>
  <label>Tiêu đề<input id="mT" maxlength="200" placeholder="Ví dụ: Xây API xác thực JWT"></label>
  <label>Mô tả<textarea id="mD" rows="3" placeholder="Bối cảnh, tiêu chí chấp nhận..."></textarea></label>
  <div>Mức ưu tiên</div><div class="pr" id="mP"></div>
  <div style="display:flex;gap:8px;justify-content:flex-end"><button class="ouBtn" id="mX">Hủy</button><button class="ouBtn pri" id="mOk">Giao việc</button></div>
  <div class="ouNote" id="mNote"></div></div></div>`;
  document.body.appendChild(root);

  async function api(method, url, body) {
    const r = await fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined });
    let d = {}; try { d = await r.json(); } catch (e) { }
    if (!r.ok) throw new Error(d.error || ('Lỗi ' + r.status));
    return d;
  }
  const person = (k) => (typeof A !== 'undefined' && A[k]) ? A[k].person : (k === 'dieu_phoi' ? 'An' : k);

  function locate(k) {
    const a = typeof A !== 'undefined' ? A[k] : null; if (!a || !a.g) return;
    tx = a.g.position.x; tz = a.g.position.z; dist = Math.min(dist, 26);
  }
  window.ouLocate = locate;

  function filtered() {
    const t = S.board.tasks;
    if (S.tab === 'active') return t.filter((x) => x.status === 'in_progress');
    if (S.tab === 'queued') return t.filter((x) => x.status === 'queued_in_run');
    if (S.tab === 'done') return t.filter((x) => x.status === 'done');
    return t;
  }
  function renderTabs() {
    const t = S.board.tasks, c = { all: t.length, active: t.filter((x) => x.status === 'in_progress').length,
      queued: t.filter((x) => x.status === 'queued_in_run').length, done: t.filter((x) => x.status === 'done').length };
    G('ouTabs').innerHTML = [['all', 'Tất cả'], ['active', 'Đang làm'], ['queued', 'Chờ'], ['done', 'Xong']]
      .map(([k, l]) => `<button data-t="${k}" class="${S.tab === k ? 'on' : ''}">${l} ${c[k]}</button>`).join('');
    G('ouTabs').style.display = S.open ? 'none' : 'flex';
  }
  function cardHtml(t) {
    return `<div class="ouCard" data-id="${esc(t.id)}"><div class="ouRow"><span>${esc(t.id)} <span class="ouTag ${esc(t.status)}">${esc(STATUS[t.status] || t.status)}</span></span><span class="ouTag ${esc(t.priority)}">${esc(PRIO[t.priority] || t.priority)}</span></div>
    <div class="ouTitle">${esc(t.title)}</div><div class="ouBar ${esc(t.status)}"><i style="width:${t.progress | 0}%"></i></div><div class="ouRow" style="margin-top:4px"><span>${esc(t.created)}</span><span>${t.progress | 0}%</span></div>${t.status === 'done' ? `<button class="ouBtn pri" data-demo="${esc(t.id)}" style="width:100%;margin-top:8px">▶ Demo</button>` : ''}</div>`;
  }
  /* Nút Demo trên thẻ: mở thẳng sản phẩm chạy được (trang HTML trước, rồi file .py ưu tiên tên demo/main), không có thì mở chi tiết */
  function viewerMsg(title, html) {
    V.seq++; G('ouView').style.display = 'flex';
    G('ouVHd').innerHTML = `<span class="t">${esc(title)}</span><button class="ouBtn" id="ouVX">Đóng</button>`;
    G('ouVBody').innerHTML = `<div style="padding:18px;font-size:13px;line-height:1.7;color:#cbd5e1">${html}</div>`;
  }
  function demo(t) {
    if (t.files === undefined) return viewerMsg('Server đang chạy bản cũ', 'Server không trả danh sách file của việc này, nghĩa là <b>server.py</b> và <b>workflow.py</b> mới chưa chạy. Hãy tắt server (Ctrl+C trong terminal), chạy lại, rồi tải lại trang bằng Ctrl+F5. Lượt chạy gần nhất sẽ được nạp lại từ thư mục logs/.');
    const f = t.files, h = f.find((x) => /\.html?$/i.test(x.path));
    const py = f.filter((x) => /\.py$/i.test(x.path)), p = py.find((x) => /demo|main|run/i.test(x.name)) || py[0];
    if (h) { V.path = h.path; V.mode = 'run'; showViewer(); }
    else if (p) { V.path = p.path; V.mode = 'exec'; showViewer(); }
    else if (f.length) { V.path = f[0].path; V.mode = 'code'; showViewer(); }       // có file nhưng không chạy được: cho xem mã
    else viewerMsg('Không có gì để chạy', 'Việc này không ghi file nào (agent chỉ trả lời hoặc viết báo cáo bằng văn bản). Giao lại kèm yêu cầu cụ thể, ví dụ: <i>viết file workspace/demo/index.html để chạy thử</i> hoặc <i>viết demo_jwt.py tạo token, làm mới token rồi in kết quả</i>.');
  }
  function detailHtml(t) {
    const st = t.stages.map((s) => `<div class="ouStage ${esc(s.state)}"><span class="ouDot"></span>${esc(s.label)}<b>${esc(s.person || '')}</b></div>`).join('');
    const cards = t.cards.map((c) => `<div class="ouLi ${c.state === 'done' ? 'done' : ''}">${c.state === 'done' ? '☑' : c.state === 'working' ? '▶' : c.state === 'error' ? '✗' : '☐'} ${esc(c.text)}<small>${esc(person(c.agent))}</small></div>`).join('') || '<div class="ouLi">Chưa chia việc</div>';
    const fi = t.findings.length ? `<div class="ouSec">Phát hiện từ nghiên cứu</div>` + t.findings.map((f) => `<div class="ouLi">• ${esc(f)}</div>`).join('') : '';
    const tl = t.timeline.slice().reverse().map((e) => `<div class="ouLi">${esc(e.text)}<small>${esc(e.time)}</small></div>`).join('');
    const fl = (t.files || []).map((f) => `<div class="ouFile"><span>${esc(f.name)}<small>${esc(f.path)}${f.agent ? ' · ' + esc(person(f.agent)) : ''}</small></span>
      <button class="ouBtn" data-view="${esc(f.path)}">Xem</button>${/\.html?$/i.test(f.path) ? `<button class="ouBtn pri" data-run="${esc(f.path)}">Chạy thử</button>` : ''}${/\.py$/i.test(f.path) ? `<button class="ouBtn pri" data-exec="${esc(f.path)}">Chạy</button>` : ''}</div>`).join('');
    const runnable = (t.files || []).some((f) => /\.(html?|py)$/i.test(f.path));
    const prod = t.finished && (t.final || fl) ? `<div class="ouSec">Sản phẩm</div>${t.final ? `<div class="ouFinal">${esc(t.final)}</div>` : ''}${fl ? (runnable ? '' : '<div class="ouNote">Không có trang HTML hay file Python để chạy, bấm Xem để đọc mã.</div>') : '<div class="ouNote">Việc này không tạo file nào.</div>'}${fl}` : '';
    const loc = t.agent ? `<button class="ouBtn" data-loc="${esc(t.agent)}">Định vị ${esc(person(t.agent))}</button>` : '';
    return `<div><button class="ouBtn" id="ouBack">← Danh sách</button></div>
    <div class="ouRow" style="margin-top:10px"><span>${esc(t.id)} <span class="ouTag ${esc(t.status)}">${esc(STATUS[t.status] || t.status)}</span></span><span class="ouTag ${esc(t.priority)}">${esc(PRIO[t.priority] || t.priority)}</span></div>
    <div class="ouTitle" style="font-size:15px">${esc(t.title)}</div><div class="ouBar ${esc(t.status)}"><i style="width:${t.progress | 0}%"></i></div>
    <div style="margin-top:8px">${loc}</div>
    ${prod}<div class="ouSec">Quy trình</div>${st}${t.reworks ? `<div class="ouNote">Làm lại ${t.reworks} lần sau nghiệm thu.</div>` : ''}
    <div class="ouSec">Thẻ việc · ${t.cards.length}</div>${cards}${fi}<div class="ouSec">Dòng thời gian</div>${tl}`;
  }
  function render() {
    renderTabs();
    const L = G('ouList'), cur = S.board.tasks.find((x) => x.id === S.open);
    if (S.open && cur) L.innerHTML = detailHtml(cur);
    else {
      S.open = null;
      const rows = filtered();
      L.innerHTML = rows.length ? rows.map(cardHtml).join('') : '<div class="ouNote">Chưa có việc.</div>';
    }
  }

  root.addEventListener('click', async (e) => {
    const el = e.target.closest('button,.ouCard'); if (!el) return;
    try {
      if (el.dataset.t) { S.tab = el.dataset.t; render(); }
      else if (el.classList.contains('ouCard')) { S.open = el.dataset.id; render(); }
      else if (el.id === 'ouBack') { S.open = null; render(); }
      else if (el.dataset.loc) locate(el.dataset.loc);
      else if (el.dataset.demo) { const t = S.board.tasks.find((x) => x.id === el.dataset.demo); if (t) demo(t); }
      else if (el.dataset.view) { V.path = el.dataset.view; V.mode = 'code'; showViewer(); }
      else if (el.dataset.run) { V.path = el.dataset.run; V.mode = 'run'; showViewer(); }
      else if (el.dataset.exec) { V.path = el.dataset.exec; V.mode = 'exec'; showViewer(); }
      else if (el.dataset.vm) { V.mode = el.dataset.vm; showViewer(); }
      else if (el.id === 'ouVX') closeViewer();
      else if (el.id === 'ouChip') expand(chipId);
      else if (el.id === 'ouMin') { G('ou').classList.toggle('min'); el.textContent = G('ou').classList.contains('min') ? '+' : '−'; }
      else if (el.id === 'ouNew') openModal();
    } catch (err) { alert(err.message); }
  });

  function openModal() {
    G('mP').innerHTML = Object.keys(PRIO).map((k) => `<button data-p="${k}" class="${S.prio === k ? 'on' : ''}">${PRIO[k]}</button>`).join('');
    G('mNote').textContent = ''; G('ouModal').style.display = 'flex'; G('mT').focus();
  }
  G('ouModal').addEventListener('click', async (e) => {
    const b = e.target.closest('button');
    if (e.target.id === 'ouModal' || (b && b.id === 'mX')) { G('ouModal').style.display = 'none'; return; }
    if (!b) return;
    if (b.dataset.p) { S.prio = b.dataset.p; [...G('mP').children].forEach((x) => x.classList.toggle('on', x.dataset.p === S.prio)); }
    else if (b.id === 'mOk') {
      const t = G('mT').value.trim(), d = G('mD').value.trim(); if (!t) { G('mNote').textContent = 'Cần nhập tiêu đề.'; return; }
      try { const r = await api('POST', '/api/run', { request: d ? t + '. Mô tả: ' + d : t, priority: S.prio, files: [] });
        G('ouModal').style.display = 'none'; G('mT').value = ''; G('mD').value = ''; if (r.queued) say(A.dieu_phoi, 'Đã xếp hàng: việc thứ ' + r.queued + ' chờ', 4); poll();
      } catch (err) { G('mNote').textContent = err.message; }
    }
  });
  G('ouModal').addEventListener('keydown', (e) => { if (e.key === 'Escape') G('ouModal').style.display = 'none'; });

  /* ---- bàn giao: khi người này xong và người kế tiếp bắt đầu, hạt sáng bay theo đường cong giữa hai bàn ---- */
  const ARCS = []; let lastDone = null;
  function arc(from, to) {
    if (typeof scene === 'undefined' || typeof THREE === 'undefined' || !A[from] || !A[to]) return;
    const p0 = A[from].g.position.clone().setY(1.6), p2 = A[to].g.position.clone().setY(1.6);
    const p1 = p0.clone().add(p2).multiplyScalar(.5).setY(4.2), pts = [];
    for (let i = 0; i < 14; i++) {
      const m = new THREE.Mesh(new THREE.SphereGeometry(.07, 8, 6), new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true }));
      m.visible = false; scene.add(m); pts.push(m);
    }
    ARCS.push({ pts, p0, p1, p2, t0: performance.now() });
  }
  (function anim() {
    const now = performance.now();
    for (let i = ARCS.length - 1; i >= 0; i--) {
      const a = ARCS[i], T = (now - a.t0) / 1400;
      a.pts.forEach((m, j) => {
        const u = T - j * .04; if (u < 0 || u > 1) { m.visible = false; return; }
        m.visible = true; m.material.opacity = 1 - u * .6;
        m.position.set((1 - u) * (1 - u) * a.p0.x + 2 * (1 - u) * u * a.p1.x + u * u * a.p2.x,
          (1 - u) * (1 - u) * a.p0.y + 2 * (1 - u) * u * a.p1.y + u * u * a.p2.y,
          (1 - u) * (1 - u) * a.p0.z + 2 * (1 - u) * u * a.p1.z + u * u * a.p2.z);
      });
      if (T > 1.6) { a.pts.forEach((m) => { scene.remove(m); m.geometry.dispose(); m.material.dispose(); }); ARCS.splice(i, 1); }
    }
    requestAnimationFrame(anim);
  })();
  if (typeof handle === 'function') {
    const base = handle;
    handle = function (ev) {
      if (ev.type === 'start') lastDone = null;
      if (ev.type === 'task_start' && lastDone && lastDone !== ev.agent && A[lastDone] && A[ev.agent]) {
        arc(lastDone, ev.agent);
        if (typeof say === 'function') say(A[lastDone], 'Bàn giao cho ' + A[ev.agent].person, 3);
      }
      if (ev.type === 'task_done') lastDone = ev.agent;
      return base.apply(this, arguments);
    };
  }

  /* ---- xem file sản phẩm, chạy thử trang HTML trong khung cách ly (sandbox, không đọc được token của trang này) ---- */
  const V = { path: '', mode: 'code', seq: 0 };
  async function showViewer() {
    const isHtml = /\.html?$/i.test(V.path), isPy = /\.py$/i.test(V.path), body = G('ouVBody'), seq = ++V.seq;
    G('ouView').style.display = 'flex';
    G('ouVHd').innerHTML = `<span class="t">${esc(V.path.split('/').pop())}<small>${esc(V.path)}</small></span>`
      + (isHtml ? `<button class="ouBtn ${V.mode === 'run' ? 'pri' : ''}" data-vm="run">Chạy thử</button><button class="ouBtn ${V.mode === 'code' ? 'pri' : ''}" data-vm="code">Mã nguồn</button>` : '')
      + (isPy ? `<button class="ouBtn ${V.mode === 'exec' ? 'pri' : ''}" data-vm="exec">Chạy</button><button class="ouBtn ${V.mode === 'code' ? 'pri' : ''}" data-vm="code">Mã nguồn</button>` : '')
      + '<button class="ouBtn" id="ouVX">Đóng</button>';
    body.innerHTML = '<div class="ouNote" style="padding:14px">Đang tải…</div>';
    try {
      if (V.mode === 'exec') {
        body.innerHTML = '<div class="ouNote" style="padding:14px">Đang chạy (tối đa 30 giây)…</div>';
        const r = await api('POST', '/api/run_file', { path: V.path });
        if (seq === V.seq) body.innerHTML = '<div class="ouNote" style="padding:14px 14px 0">Kết quả chạy ' + esc(V.path) + ' (môi trường đã lọc biến bí mật, chặn mạng):</div><pre>' + esc(r.output) + '</pre>';
        return;
      }
      const d = await api('GET', '/api/file?path=' + encodeURIComponent(V.path) + (V.mode === 'run' ? '&bundle=1' : ''));
      if (seq !== V.seq) return;
      if (V.mode === 'run') {
        body.innerHTML = '<iframe sandbox="allow-scripts allow-forms" title="Chạy thử"></iframe>';
        body.firstChild.srcdoc = d.text;
      } else body.innerHTML = '<pre>' + esc(d.text) + '</pre>';
    } catch (err) {
      if (seq === V.seq) body.innerHTML = '<div style="padding:16px;line-height:1.7;color:#cbd5e1">' + (err.message === 'Lỗi 404' ? 'Server chưa có chức năng xem file: đang chạy bản cũ. Tắt server, chạy lại rồi tải lại trang (Ctrl+F5).' : esc(err.message)) + '</div>';
    }
  }
  const closeViewer = () => { V.seq++; G('ouView').style.display = 'none'; G('ouVBody').innerHTML = ''; };
  G('ouView').addEventListener('click', (e) => { if (e.target.id === 'ouView') closeViewer(); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && G('ouView').style.display === 'flex') { closeViewer(); e.stopPropagation(); } }, true);

  /* ---- xong việc: bảng tự thu nhỏ thành một thẻ, bấm vào để mở chi tiết và sản phẩm ---- */
  const doneSeen = new Set(); let primed = false, wasRunning = false, chipId = null;
  const key = (t) => t.id + '|' + t.created;
  function collapseTo(t) {
    chipId = t.id;
    const n = (t.files || []).length;
    G('ouChip').innerHTML = `<span style="font-size:18px">✅</span><span><b>${esc(t.id)} xong</b> · ${esc(String(t.title).slice(0, 60))}<small>${n ? n + ' file' : 'Chi tiết'} · bấm để xem và chạy thử</small></span>`;
    G('ouChip').style.display = 'flex'; G('ou').style.display = 'none';
  }
  function expand(openId) {
    G('ouChip').style.display = 'none'; G('ou').style.display = ''; G('ou').classList.remove('min'); G('ouMin').textContent = '−';
    if (openId) { S.tab = 'all'; S.open = openId; render(); G('ouList').scrollTop = 0; }
    chipId = null;
  }

  let busy = false;
  async function poll() {
    if (busy) return; busy = true;
    try {
      const b = await api('GET', '/api/board'); S.board = b;
      if (b.running && !wasRunning && chipId) expand(null);                 // việc mới bắt đầu: hiện lại bảng để theo dõi
      const done = b.tasks.filter((t) => t.status === 'done');
      let fresh = null;
      if (!primed) {                                                           // mở trang khi việc đã xong sẵn: thu nhỏ việc mới nhất thành thẻ
        done.forEach((t) => doneSeen.add(key(t))); primed = true;
        if (!b.running && b.tasks[0] && b.tasks[0].status === 'done') fresh = b.tasks[0];
      }
      else if (!b.running) { fresh = done.find((t) => !doneSeen.has(key(t))); done.forEach((t) => doneSeen.add(key(t))); }
      wasRunning = b.running;
      render();
      if (fresh) collapseTo(fresh);
    } catch (e) { /* server khởi động lại: thử lại ở nhịp sau */ }
    busy = false;
  }
  render(); poll(); setInterval(poll, 1500);
})();