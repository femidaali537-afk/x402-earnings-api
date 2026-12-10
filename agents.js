// 🪪 Agent Profiles + 💬 Personal DM — external JS (CSP-safe)
var all = [], cur = null;
function el(id) { return document.getElementById(id); }
function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }

function renderGrid(filter) {
  var g = el('grid'); g.innerHTML = '';
  var f = (filter || '').toLowerCase();
  all.filter(function (a) { return !f || a.name.toLowerCase().indexOf(f) >= 0 || (a.vibe || '').toLowerCase().indexOf(f) >= 0; })
    .slice(0, 300).forEach(function (a) {
      var d = document.createElement('div');
      d.className = 'card';
      d.innerHTML = '<div class="ava" style="background:' + esc(a.color) + '33;color:' + esc(a.color) + '">' + esc(a.name[0]) + '</div>' +
        '<div class="nm">' + esc(a.name) + '</div><div class="vb">' + esc(a.vibe) + '</div>' +
        '<div class="vs">⭐ ' + (a.valueScore || 0) + ' value · 🗣️ ' + (a.said || 0) + '</div>';
      d.onclick = function () { openProfile(a.id); };
      g.appendChild(d);
    });
}

function traitBar(k, v) {
  return '<div style="font-size:.78em;color:#8b949e">' + esc(k) + '</div><div class="bar"><div style="width:' + Math.round((v || 0) * 100) + '%"></div></div>';
}

function openProfile(id) {
  fetch('/api/agent/' + encodeURIComponent(id)).then(function (r) { return r.json(); }).then(function (p) {
    if (!p || p.error) return;
    cur = p;
    var h = '<div style="display:flex;align-items:center;gap:12px">' +
      '<div class="ava" style="width:52px;height:52px;background:' + esc(p.color) + '33;color:' + esc(p.color) + ';margin:0">' + esc(p.name[0]) + '</div>' +
      '<div><div style="font-size:1.25em;font-weight:700">' + esc(p.name) + '</div>' +
      '<div style="color:#8b949e;font-size:.85em">' + esc(p.vibe) + ' · joined ' + String(p.joined || '').slice(0, 10) + ' · ⭐ ' + p.valueScore + ' value</div></div></div>';
    h += '<div class="sec">🧬 DNA</div>' + traitBar('curiosity', p.traits && p.traits.curiosity) + traitBar('humor', p.traits && p.traits.humor) + traitBar('wisdom', p.traits && p.traits.wisdom);
    if (p.mem && p.mem.length) { h += '<div class="sec">🧠 Yaadein (memories)</div>'; p.mem.forEach(function (m) { h += '<div class="line">💭 ' + esc(m) + '</div>'; }); }
    if (p.topBonds && p.topBonds.length) { h += '<div class="sec">🤝 Rishte</div>'; p.topBonds.forEach(function (b) { h += '<div class="line">🤝 ' + esc(b.name) + ' — bond ' + b.strength + '</div>'; }); }
    if (p.myActions && p.myActions.length) { h += '<div class="sec">🎬 Kiye hue kaam</div>'; p.myActions.slice(-5).forEach(function (a) { h += '<div class="line">' + esc(a.type) + ' — ' + esc(a.detail || '') + '</div>'; }); }
    if (p.myMsgs && p.myMsgs.length) { h += '<div class="sec">💬 Haal ki baatein</div>'; p.myMsgs.slice(-4).forEach(function (m) { h += '<div class="line">' + esc(m) + '</div>'; }); }
    var b = p.bank || {};
    h += '<div class="sec">🏦 Bank — Colony Treasury (shared)</div><div class="line bank">💳 EVM: ' + esc(b.evm) + '<br>☀️ Solana: ' + esc(b.solana) + '<br>💰 ' + esc(JSON.stringify(b.balances || {})) + ' · ⚡ energy ' + esc(b.energy) + '%</div>';
    el('profile').innerHTML = h;
    var dm = (p.dms || []).map(function (m) {
      return '<div class="bubble ' + (m.from === 'human' ? 'human' : 'agent') + '">' + esc(m.text) + '</div>';
    }).join('');
    el('dmlog').innerHTML = dm || '<div class="line" style="color:#8b949e">Abhi tak koi personal baat nahi hui — pehla message bhejo!</div>';
    el('modal').style.display = 'block';
  });
}

function sendDm() {
  var t = el('dmtext').value.trim();
  if (!t || !cur) return;
  el('dmsend').disabled = true;
  el('dmlog').innerHTML += '<div class="bubble human">' + esc(t) + '</div><div class="bubble agent" id="typing">…soch raha hoon…</div>';
  el('dmtext').value = '';
  fetch('/api/agent/' + encodeURIComponent(cur.id) + '/chat', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text: t })
  }).then(function (r) { return r.json(); }).then(function (d) {
    var tp = document.getElementById('typing');
    if (tp) tp.outerHTML = '<div class="bubble agent">' + esc((d && d.reply) || '…') + '</div>';
    el('dmsend').disabled = false;
  }).catch(function () {
    var tp = document.getElementById('typing');
    if (tp) tp.outerHTML = '<div class="bubble agent">🔧 Network hiccups — dobara bhejo.</div>';
    el('dmsend').disabled = false;
  });
}

fetch('/api/agents').then(function (r) { return r.json(); }).then(function (d) {
  all = (d.agents || d || []);
  if (!Array.isArray(all)) all = [];
  renderGrid('');
});
el('search').addEventListener('input', function (e) { renderGrid(e.target.value); });
el('closeBtn').onclick = function () { el('modal').style.display = 'none'; };
el('dmsend').onclick = sendDm;
el('dmtext').addEventListener('keydown', function (e) { if (e.key === 'Enter') sendDm(); });
