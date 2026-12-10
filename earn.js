// 💵 Live Earn Board — external JS (CSP-safe)
function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }
function load() {
  fetch('/api/agents').then(function (r) { return r.json(); }).then(function (d) {
    var eb = d.earnBoard || [];
    var en = d.entangled || [];
    var h = '';
    eb.slice().reverse().forEach(function (e) {
      h += '<div class="card"><span class="pill">' + (e.status === 'built' ? '✅ BUILT' : '💡 PROPOSED') + '</span> ' +
        '<b>' + esc(e.by) + '</b> <span style="color:#8b949e;font-size:.8em">' + String(e.t || '').slice(0, 16).replace('T', ' ') + '</span>' +
        '<div style="margin-top:6px">💼 ' + esc(e.proposal) + '</div>' +
        (e.output ? '<div style="margin-top:6px;color:#7ee787">🔨 ' + esc(e.output) + '</div>' : '') +
        '<div style="color:#8b949e;font-size:.78em;margin-top:4px">signal: ' + esc(e.signal || '') + '</div></div>';
    });
    if (!eb.length) h = '<div class="card">Board abhi bhar raha hai — agents proposals bana rahe hain…</div>';
    document.getElementById('board').innerHTML = h;
    var eh = '⚡ energy ' + esc(d.energy) + '% · 💼 ' + eb.length + ' offerings';
    if (en.length) eh += ' · ⚛️ entangled: ' + en.map(function (x) { return esc(x.a) + '↔' + esc(x.b); }).join(', ');
    document.getElementById('stats').innerHTML = eh;
  });
}
load();
setInterval(load, 30000);
