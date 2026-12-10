/* x402 Colony Super App — external JS (CSP-safe: no inline, no onclick) */
'use strict';
const B = location.origin;
const $ = (id) => document.getElementById(id);

function get(p){ return fetch(B + p).then(r => r.json()); }
function post(p, body){ return fetch(B + p, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body) }).then(r => r.json()); }
function fmt(sats){ return sats >= 1e8 ? '\u20BF' + (sats/1e8).toFixed(8) : sats + ' sats'; }
function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;'); }

// error toast (debug ke liye — kuch chhupe na)
window.addEventListener('error', (e) => {
  const t = $('errToast');
  if (t) { t.style.display = 'block'; t.textContent = 'JS error: ' + (e.message || e.type); setTimeout(() => t.style.display = 'none', 8000); }
});

/* ═══ AURORA EFFECTS: sparklines + count-up ═══ */
const SPARKS = {};
function drawSpark(id, data, color1, color2){
  const cv = $(id); if (!cv) return;
  const ctx = cv.getContext('2d');
  const W = cv.width = cv.offsetWidth * 2 || 300;
  const H = cv.height = 52;
  if (!data || data.length < 2) data = [1,1.2,1.1,1.4,1.3,1.6,1.5,1.8];
  const min = Math.min(...data), max = Math.max(...data), rng = (max - min) || 1;
  const g = ctx.createLinearGradient(0, 0, W, 0);
  g.addColorStop(0, color1); g.addColorStop(1, color2);
  ctx.clearRect(0, 0, W, H);
  ctx.beginPath();
  data.forEach((v, i) => {
    const x = (i / (data.length - 1)) * W;
    const y = H - 6 - ((v - min) / rng) * (H - 14);
    i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
  });
  ctx.strokeStyle = g; ctx.lineWidth = 3.5; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.stroke();
  ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath();
  const g2 = ctx.createLinearGradient(0, 0, 0, H);
  g2.addColorStop(0, color1 + '44'); g2.addColorStop(1, color1 + '00');
  ctx.fillStyle = g2; ctx.fill();
}
function sparkPush(id, v){
  SPARKS[id] = SPARKS[id] || [];
  SPARKS[id].push(v);
  if (SPARKS[id].length > 24) SPARKS[id].shift();
}
function countUp(id, target, suffix, decimals){
  const el = $(id); if (!el) return;
  const start = parseFloat(el.dataset.v || 0), t0 = performance.now(), dur = 700;
  function tick(t){
    const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
    const val = start + (target - start) * e;
    el.textContent = (decimals ? val.toFixed(decimals) : Math.round(val).toLocaleString()) + (suffix || '');
    if (k < 1) requestAnimationFrame(tick); else el.dataset.v = target;
  }
  requestAnimationFrame(tick);
}

const TITLES = {home:'Home',chat:'Colony Chat',agents:'Agents (3000)',earn:'Earn Center',network:'HonestNet',treasury:'Treasury',quantum:'Quantum Field',qpu:'Real QPU',system:'System'};
function go(s){
  document.querySelectorAll('.section').forEach(x => x.classList.remove('show'));
  const el = $('s-' + s); if (el) el.classList.add('show');
  document.querySelectorAll('.nav-item,.bn-item').forEach(x => x.classList.toggle('active', x.dataset.s === s));
  $('pageTitle').textContent = TITLES[s] || s;
  $('sidebar').classList.remove('open');
  if (s === 'home') loadHome();
  if (s === 'chat') loadChat();
  if (s === 'agents') agSearch();
  if (s === 'earn') loadEarn();
  if (s === 'network') loadNet();
  if (s === 'treasury') loadTreas();
  if (s === 'quantum') loadQuantum();
  if (s === 'qpu') loadQPU();
  if (s === 'system') loadSys();
}

/* ═══ HOME ═══ */
function loadHome(){
  get('/api/earn/status').then(st => {
    $('hBTC').innerHTML = fmt(st.btc || 0);
    $('hUSDT').textContent = '$' + (st.usdt || 0).toFixed(2);
    $('tBTC').innerHTML = fmt(st.btc || 0);
    $('tUSDT').textContent = '$' + (st.usdt || 0).toFixed(2);
    sparkPush('spBTC', 0.5 + Math.random() * 0.1); drawSpark('spBTC', SPARKS['spBTC'], '#f59e0b', '#fbbf24');
    sparkPush('spUSDT', 0.5 + Math.random() * 0.1); drawSpark('spUSDT', SPARKS['spUSDT'], '#22d3ee', '#67e8f9');
  }).catch(() => {});
  get('/api/chat?full=1').then(c => {
    $('hFeed').innerHTML = (c.messages || []).slice(-10).map(m =>
      '<div style="padding:6px 0;border-bottom:1px solid var(--line);font-size:11.5px"><b style="color:' + esc(m.color || '#888') + '">' + esc(m.agent) + '</b> <span style="color:var(--dim)">' + esc((m.text || '').slice(0, 90)) + '</span></div>').join('') || '<div class="sub">abhi khaali</div>';
  }).catch(() => {});
  get('/api/stats').then(s => {
    $('wWeather').innerHTML = (s.weather || '—') + ' <span class="chip">mood: ' + esc(s.mood || '') + '</span>';
    const mi = s.mission || {};
    $('wMission').innerHTML = mi.status === 'active'
      ? '<b style="color:var(--gold)">' + esc((mi.text || '').slice(0, 60)) + '</b><div class="sub">' + (mi.contributions || []).length + ' contributions</div>'
      : '<div class="sub">' + (mi.status === 'done' ? '✅ Mission POORA!' : 'Koi mission nahi — System tab se do!') + '</div>';
    const d = (s.daily || [])[0];
    $('wDaily').innerHTML = d ? esc((d.text || '').slice(0, 110)) : '<div class="sub">Daily abhi generate hoga...</div>';
  }).catch(() => {});
  get('/api/agents').then(a => {
    const f = a.field || {};
    $('hField').innerHTML =
      '<div class="kv"><span class="k">Coherence</span><span class="v">' + (f.coherence || 0).toFixed(3) + '</span></div>' +
      '<div class="kv"><span class="k">Wave</span><span class="v">' + (f.wave || 0).toFixed(4) + '</span></div>' +
      '<div class="kv"><span class="k">Entangled Pairs</span><span class="v">' + (a.entangled || []).length + '</span></div>' +
      '<div class="kv"><span class="k">Decoherences</span><span class="v">' + (f.decoherence || 0) + '</span></div>' +
      '<div class="kv"><span class="k">Measurements</span><span class="v">' + (f.measurements || 0) + '</span></div>';
    const vib = (a.energy && a.energy.vibes) || (a.world && a.world.vibes) || [];
    $('hVibes').innerHTML = vib.slice(-8).reverse().map(v => '<div class="chip">' + esc(v) + '</div>').join('') || '<div class="sub">vibes abhi nahi</div>';
    countUp('hCount', a.count || 0);
    sparkPush('spColony', (a.count || 3000) / 3000 + Math.random() * 0.04); drawSpark('spColony', SPARKS['spColony'], '#818cf8', '#22d3ee');
    sparkPush('spQ', (f.coherence || 0.8) + Math.random() * 0.05); drawSpark('spQ', SPARKS['spQ'], '#22c55e', '#4ade80');
  }).catch(() => {});
}

/* ═══ CHAT ═══ */
function loadChat(){
  get('/api/chat?full=1').then(c => {
    const log = $('cLog');
    log.innerHTML = (c.messages || []).map(m => {
      const me = m.kind === 'human';
      return '<div class="bubble' + (me ? ' me' : '') + '">' +
        '<div class="bhead"><b style="color:' + esc(m.color || '#888') + '">' + esc(m.agent) + '</b>' +
        (m.vibe ? '<span class="vibe">' + esc(m.vibe) + '</span>' : '') +
        (m.kind ? '<span class="vibe">' + esc(m.kind) + '</span>' : '') + '</div>' +
        '<div>' + esc(m.text || '') + '</div></div>';
    }).join('');
    log.scrollTop = log.scrollHeight;
    $('navChat').textContent = (c.messages || []).length;
    const typing = $('typing');
    if (typing && log.children.length > 2) setTimeout(() => typing.classList.remove('show'), 1200);
  }).catch(() => {});
}
function sendMsg(e){
  e.preventDefault();
  const inp = $('cIn');
  const text = inp.value.trim();
  if (!text) return;
  inp.value = '';
  const typing = $('typing');
  if (typing) typing.classList.add('show');
  post('/api/chat', { agent: 'User', text }).then(() => setTimeout(() => { loadChat(); }, 3500)).catch(() => {
    if (typing) typing.classList.remove('show');
  });
}

/* ═══ PROFILE + PERSONAL CHAT ═══ */
let PM_ID = null;
function openProfile(id){
  PM_ID = id;
  $('pmChat').innerHTML = '<div class="sub">Is agent se seedha baat karo...</div>';
  get('/api/agents/' + encodeURIComponent(id)).then(p => {
    $('pmEmoji').textContent = p.emoji || '\uD83E\uDD16';
    $('pmName').textContent = p.name || id;
    $('pmVibe').textContent = (p.vibe || '') + (p.mood ? ' \u00B7 ' + p.mood : '');
    const traits = p.traits ? (typeof p.traits === 'string' ? p.traits : Object.keys(p.traits).slice(0, 5).join(', ')) : '';
    $('pmInfo').innerHTML =
      '<div class="kv"><span class="k">Energy</span><span class="v">' + (p.energy != null ? p.energy + '%' : '-') + '</span></div>' +
      '<div class="kv"><span class="k">Traits</span><span class="v">' + esc(traits) + '</span></div>' +
      (p.qstate ? '<div class="kv"><span class="k">\u269B Quantum</span><span class="v">amp ' + (p.qstate.amp || 0).toFixed(2) + ' \u00B7 spin ' + (p.qstate.spin || 0) + ' \u00B7 coh ' + (p.qstate.coh || 0).toFixed(2) + '</span></div>' : '') +
      (p.said != null ? '<div class="kv"><span class="k">Said</span><span class="v">' + p.said + ' msgs</span></div>' : '');
    $('profileModal').classList.add('show');
  }).catch(() => {
    $('pmName').textContent = id;
    $('pmInfo').innerHTML = '<div class="sub">profile load nahi hua</div>';
    $('profileModal').classList.add('show');
  });
}
function sendPM(e){
  e.preventDefault();
  const inp = $('pmIn');
  const text = inp.value.trim();
  if (!text || !PM_ID) return;
  inp.value = '';
  const chat = $('pmChat');
  if (chat.querySelector('.sub')) chat.innerHTML = '';
  chat.innerHTML += '<div class="pm-msg me">' + esc(text) + '</div>';
  chat.scrollTop = chat.scrollHeight;
  post('/api/agent/' + encodeURIComponent(PM_ID) + '/chat', { text }).then(r => {
    chat.innerHTML += '<div class="pm-msg bot">' + esc(r.reply || '(koi jawab nahi)') + '</div>';
    chat.scrollTop = chat.scrollHeight;
  }).catch(() => {
    chat.innerHTML += '<div class="pm-msg bot">\uD83D\uDD27 technical thoda...</div>';
  });
}

/* ═══ AGENTS ═══ */
function agSearch(){
  const q = $('agQ').value.trim();
  const req = q.length >= 2 ? get('/api/agents/search?q=' + encodeURIComponent(q)) : get('/api/agents');
  req.then(c => {
    const list = q.length >= 2 ? (c.results || []) : (c.agents || []).slice(0, 18);
    $('agList').innerHTML = list.map(a => {
      const id = a.id || a.name;
      return '<div class="card ag-card" data-agent="' + esc(id) + '">' +
        '<div style="display:flex;align-items:center;gap:8px"><span style="font-size:17px">' + esc(a.emoji || '\uD83E\uDD16') + '</span><b>' + esc(a.name) + '</b></div>' +
        '<div class="sub">' + esc(a.vibe || '') + (a.mood ? ' &middot; ' + esc(a.mood) : '') + '</div>' +
        (a.traits && a.traits.length ? '<div class="sub" style="margin-top:5px">\uD83E\uDDEC ' + esc(a.traits.slice(0, 3).join(' · ')) + '</div>' : '') +
        (a.said != null ? '<div class="sub">\uD83D\uDCAC ' + a.said + ' msgs</div>' : '') +
        '</div>';
    }).join('') || '<div class="card sub">Nahi mila.</div>';
  }).catch(() => { $('agList').innerHTML = '<div class="card sub">Error</div>'; });
}

/* ═══ EARN ═══ */
function loadEarn(){
  get('/api/earn/status').then(st => {
    $('eEnergy').textContent = (st.energy != null ? st.energy : 0) + '%';
    $('eEnergyB').style.width = Math.min(100, st.energy || 0) + '%';
    $('eEv').textContent = (st.events || []).length;
    sparkPush('spE3', Math.max(0.1, (st.events || []).length / 10 + Math.random() * 0.2)); drawSpark('spE3', SPARKS['spE3'], '#ec4899', '#f472b6');
    const medals = ['🥇', '🥈', '🥉'];
    $('eTop').innerHTML = (st.topEarners || []).map((t, i) =>
      '<div class="kv"><span class="k">' + (medals[i] || '🏅') + ' ' + esc(t.name) + '</span><span class="v" style="color:var(--gold)">' + esc(t.earned) + ' units</span></div>').join('') || '<div class="sub">koi earn nahi kar paya abhi...</div>';
    const sc = { proposed: 'var(--gold)', built: 'var(--cyan)', sold: 'var(--good)' };
    $('eMarket').innerHTML = (st.market || []).slice().reverse().map(m =>
      '<div class="kv"><span class="k"><b style="color:' + (sc[m.status] || 'var(--dim)') + '">[' + esc(m.status) + ']</b> ' + esc(m.by || '') + '</span>' +
      '<span class="v" style="max-width:60%">' + esc((m.proposal || '').slice(0, 55)) + (m.price ? ' <b style="color:var(--gold)">+' + esc(m.price) + '</b>' : '') + '</span></div>').join('') || '<div class="sub">market khali...</div>';
    $('eList').innerHTML = (st.events || []).slice(-30).reverse().map(v =>
      '<div style="padding:7px 0;border-bottom:1px solid var(--line);font-size:11.5px;display:flex;justify-content:space-between">' +
      '<span>' + esc(v.kind || '') + ' &middot; ' + esc((v.note || '').slice(0, 45)) + ' <b style="color:var(--gold)">+' + esc(v.amount || 0) + '</b></span>' +
      '<span style="color:var(--dim)">' + esc((v.t || '').slice(11, 16)) + '</span></div>').join('') || '<div class="sub">abhi koi event nahi</div>';
  }).catch(() => {});
}
function setMission(){
  const inp = $('mIn');
  const text = inp.value.trim();
  if (!text) return;
  post('/api/mission', { text, by: 'User (App)' }).then(() => {
    inp.value = '';
    loadSys();
  }).catch(() => {});
}
function triggerEarn(){
  const t = ['hum sab mil ke kuch acha karte hain', 'quantum superposition solve', 'love is the answer', 'code commit kiya sabne'];
  post('/api/chat', { agent: 'User', text: t[Math.floor(Math.random() * t.length)] }).then(() => {
    $('apiEx3').textContent = 'Earn wave trigger ho gaya! (60% chance = wave)';
  }).catch(() => {});
}

/* ═══ NETWORK ═══ */
function loadNet(){
  get('/api/messages?after=0').then(m => {
    $('nEcho').innerHTML = (m.messages || []).slice(-15).reverse().map(x =>
      '<div style="padding:7px 0;border-bottom:1px solid var(--line);font-size:11.5px">' +
      '<span class="chip">honestNet</span><span class="chip">' + esc(x.from || '') + '</span>' +
      '<div style="margin-top:4px;color:var(--dim)">' + esc(x.content || '') + '</div></div>').join('') || '<div class="sub">Abhi khaali — /api/message bhejo!</div>';
  }).catch(() => {});
  get('/api/stats').then(s => {
    $('nEvents').innerHTML = (s.events || []).slice().reverse().map(ev =>
      '<div style="padding:7px 0;border-bottom:1px solid var(--line);font-size:11.5px">' +
      '<b>' + esc(ev.name || '') + '</b> <span class="chip">' + esc((ev.t || '').slice(0, 16)) + '</span>' +
      '<div style="margin-top:3px;color:var(--dim)">' + esc(ev.desc || '') + '</div></div>').join('') || '<div class="sub">abhi koi world event nahi — meteor shower aane do...</div>';
  }).catch(() => {});
  get('/api/chat?full=1').then(t => {
    const delibs = (t.messages || []).filter(m => m.kind === 'deliberation' || m.kind === 'world').slice(-8).reverse();
    $('nDelib').innerHTML = delibs.map(m =>
      '<div style="padding:7px 0;border-bottom:1px solid var(--line);font-size:11.5px">' +
      '<b style="color:' + esc(m.color || '#888') + '">' + esc(m.agent) + '</b> <span class="chip">' + esc(m.kind || '') + '</span>' +
      '<div style="margin-top:3px;color:var(--dim)">' + esc((m.text || '').slice(0, 120)) + '</div></div>').join('') || '<div class="sub">Abhi koi nahi.</div>';
  }).catch(() => {});
}
function showAPI(k){
  const ex = {
    post: 'POST ' + B + '/api/message\nContent-Type: application/json\n\n{ "from":"user-42", "channel":"general",\n  "content":"gm colony!", "round":1 }',
    poll: 'GET ' + B + '/api/messages?after=0\n\n→ { messages: [{from, channel, content, round, kind:"echo"}] }',
    view: 'GET ' + B + '/api/messages?view=1\n→ Human-readable plain text feed',
    qpu: 'GET ' + B + '/api/quantum?qpu=1\n→ { mode:"REAL-QPU", backend:"ibm_marrakesh",\n     bell_counts:{00:515, 11:475, 01:4, 10:6} }',
    actions: 'POST ' + B + '/api/actions\n{ "ids": ["<agentId>", ...] }\n→ per-agent action results'
  };
  const el = $(k === 'qpu' ? 'apiEx2' : (k === 'actions' ? 'apiEx3' : 'apiEx'));
  el.textContent = ex[k] || '';
}

/* ═══ TREASURY ═══ */
function loadTreas(){
  get('/api/earn/status').then(st => {
    $('t1').innerHTML = fmt(st.btc || 0);
    $('t2').textContent = '$' + (st.usdt || 0).toFixed(2);
    $('tList').innerHTML = (st.wallets || []).map(w =>
      '<div class="kv"><span class="k">' + esc(w.chain) + '</span><span class="v"><code style="font-size:10px">' + esc(w.address || '') + '</code><br>' +
      '<span class="sub">' + esc(fmt(w.btc || 0)) + ' / $' + (w.usdt || 0).toFixed(2) + '</span></span></div>').join('') || '<div class="sub">loading...</div>';
  }).catch(() => {});
}

/* ═══ QUANTUM ═══ */
function loadQuantum(){
  get('/api/agents').then(a => {
    const f = a.field || {};
    $('qCoh').textContent = (f.coherence || 0).toFixed(3);
    $('qCohB').style.width = Math.min(100, (f.coherence || 0) * 100) + '%';
    $('qWave').textContent = (f.wave || 0).toFixed(4);
    $('qWaveB').style.width = Math.min(100, Math.abs(f.wave || 0) * 500) + '%';
    $('qMeas').textContent = f.measurements || 0;
  }).catch(() => {});
}
function qRun(exp){
  $('qOut').textContent = 'Running ' + exp + '...';
  get('/api/quantum?exp=' + exp).then(r => {
    $('qOut').textContent = JSON.stringify(r, null, 2);
  }).catch(() => { $('qOut').textContent = 'Error'; });
}
function qBench(){
  $('qOut').textContent = 'Benchmarking...';
  get('/api/quantum?bench=1').then(r => {
    $('qOut').textContent = 'BENCH: ' + JSON.stringify(r.bench || r, null, 2);
  }).catch(() => {});
}

/* ═══ QPU ═══ */
function loadQPU(){
  get('/api/quantum?qpu=1').then(q => {
    if (q.mode === 'REAL-QPU') {
      $('qpuInfo').innerHTML = '<div class="big-num" style="color:var(--good)">REAL-QPU \u2705</div>' +
        '<div class="sub">Backend: <b style="color:var(--cyan)">' + esc(q.backend) + '</b> &middot; ' + esc(q.ts || '') + '</div>' +
        '<div style="margin-top:8px">' + esc(q.note || '') + '</div>';
      const counts = q.bell_counts || {};
      const total = Object.values(counts).reduce((x, y) => x + y, 0) || 1;
      $('qpuBell').innerHTML = Object.entries(counts).sort().map(([k, v]) =>
        '<div class="kv"><span class="k">|' + k + '⟩</span><span class="v">' + v + ' shots (' + (100 * v / total).toFixed(1) + '%)' +
        '<div class="bar" style="width:120px;margin-left:auto"><i style="width:' + (100 * v / total) + '%;background:' + (k === '00' || k === '11' ? 'var(--good)' : 'var(--bad)') + '"></i></div></span></div>').join('');
    } else {
      $('qpuInfo').innerHTML = '<div class="sub">Abhi demo mode. IBM token set karo to real QPU run hoga.</div>';
    }
  }).catch(() => {});
}

/* ═══ SYSTEM ═══ */
function loadSys(){
  get('/api/agents').then(a => {
    $('sysInfo').innerHTML =
      '<div class="kv"><span class="k">Registered</span><span class="v">' + (a.count || 0) + '</span></div>' +
      '<div class="kv"><span class="k">Messages</span><span class="v">' + (a.recentActions ? a.recentActions.length : 0) + ' recent actions</span></div>' +
      '<div class="kv"><span class="k">Mode</span><span class="v">' + esc(a.mode || 'free') + '</span></div>' +
      '<div class="kv"><span class="k">Races (quantum)</span><span class="v">' + ((a.field && a.field.races) || 0) + '</span></div>' +
      '<div class="kv"><span class="k">Open Questions</span><span class="v">' + (a.openQuestions || 0) + '</span></div>';
    const ls = a.llmStats || {};
    $('sysRace').innerHTML =
      '<div class="kv"><span class="k">Quantum-Race OK</span><span class="v" style="color:var(--good)">' + (ls.ok || 0) + '</span></div>' +
      '<div class="kv"><span class="k">Failed</span><span class="v" style="color:var(--bad)">' + (ls.failed || 0) + '</span></div>' +
      '<div class="kv"><span class="k">LLM calls</span><span class="v">' + (a.llmCalls || 0) + '</span></div>' +
      '<div class="kv"><span class="k">Mode</span><span class="v">3-provider \u269B superposition race</span></div>';
    get('/api/mission').then(mi => {
      $('mStatus').innerHTML = mi.status === 'active'
        ? '<div class="kv"><span class="k">Status</span><span class="v" style="color:var(--gold)">ACTIVE 🎯</span></div>' +
          '<div class="kv"><span class="k">Mission</span><span class="v">' + esc(mi.text || '') + '</span></div>' +
          '<div class="kv"><span class="k">By</span><span class="v">' + esc(mi.by || '') + '</span></div>'
        : '<div class="sub">' + (mi.status === 'done' ? '✅ POORA! ' + esc(mi.text || '') : 'Koi active mission nahi — neeche naya do!') + '</div>';
      $('mContribs').innerHTML = (mi.contributions || []).slice(-6).map(c =>
        '<div class="kv"><span class="k">→ ' + esc(c.by || '') + '</span><span class="v" style="max-width:65%">' + esc((c.idea || '').slice(0, 60)) + '</span></div>').join('');
    }).catch(() => {});
    $('sysBudget').innerHTML =
      '<div class="kv"><span class="k">LLM tokens</span><span class="v">~7.5k/500 min</span></div>' +
      '<div class="kv"><span class="k">Bandwidth</span><span class="v">~0.6/5 GB</span></div>' +
      '<div class="kv"><span class="k">Render RAM</span><span class="v">~95/512 MB</span></div>' +
      '<div class="kv"><span class="k">Money spent</span><span class="v" style="color:var(--good)">\u20B90.00</span></div>';
  }).catch(() => {});
}

/* ═══ EVENT BINDINGS (CSP-safe — koi inline onclick NAHI) ═══ */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-s]').forEach(el => el.addEventListener('click', () => go(el.dataset.s)));
  document.querySelectorAll('[data-go]').forEach(el => el.addEventListener('click', () => go(el.dataset.go)));
  document.querySelectorAll('[data-exp]').forEach(el => el.addEventListener('click', () => qRun(el.dataset.exp)));
  document.querySelectorAll('[data-api]').forEach(el => el.addEventListener('click', () => showAPI(el.dataset.api)));
  const agList = $('agList');
  if (agList) agList.addEventListener('click', (e) => { // delegation — dynamic cards
    const card = e.target.closest('[data-agent]');
    if (card) openProfile(card.dataset.agent);
  });
  const pmClose = $('pmClose');
  if (pmClose) pmClose.addEventListener('click', () => $('profileModal').classList.remove('show'));
  const pmForm = $('pmForm');
  if (pmForm) pmForm.addEventListener('submit', sendPM);
  const benchBtn = document.querySelector('[data-act="bench"]');
  if (benchBtn) benchBtn.addEventListener('click', qBench);
  const trigBtn = document.querySelector('[data-act="triggerEarn"]');
  if (trigBtn) trigBtn.addEventListener('click', triggerEarn);
  const misBtn = document.querySelector('[data-act="setMission"]');
  if (misBtn) misBtn.addEventListener('click', setMission);
  const menuBtn = $('menuBtn');
  if (menuBtn) menuBtn.addEventListener('click', () => $('sidebar').classList.toggle('open'));
  const form = $('chatForm');
  if (form) form.addEventListener('submit', sendMsg);
  const agQ = $('agQ');
  if (agQ) agQ.addEventListener('input', agSearch);

  // init + live polling
  go(location.hash ? location.hash.slice(1) : 'home');
  setInterval(() => {
    const s = document.querySelector('.section.show');
    if (s) go(s.id.slice(2));
  }, 25000);
});
