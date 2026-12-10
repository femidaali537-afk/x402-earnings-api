/* 👑 x402-earnings-api — dashboard logic (external file: CSP-safe, script-src 'self') */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  };

  // ── copy buttons (event delegation — CSP blocks inline onclick) ──
  document.addEventListener('click', function (e) {
    var btn = e.target.closest ? e.target.closest('[data-copy]') : null;
    if (!btn) return;
    var el = $(btn.getAttribute('data-copy'));
    if (!el) return;
    var text = el.textContent;
    if (navigator.clipboard) {
      navigator.clipboard.writeText(text).then(function () {
        btn.textContent = '✓ copied';
        setTimeout(function () { btn.textContent = 'copy'; }, 1200);
      });
    }
  });

  // ── live request log + health ──
  var history = [];
  var consec = 0;

  function renderDots() {
    var d = $('dots');
    if (!d) return;
    d.innerHTML = history.slice(-24).map(function (h) {
      return '<span class="dot ' + (h ? 'ok' : 'bad') + '"></span>';
    }).join('');
  }

  function setVal(id, txt, cls) {
    var el = $(id);
    if (!el) return;
    el.textContent = txt;
    if (cls !== undefined) el.className = cls;
  }

  async function tick(manual) {
    var label = $('refreshLabel');
    if (manual && label) label.textContent = 'refreshing…';
    try {
      var rs = await Promise.all([
        fetch('/health').then(function (x) { return x.json(); }),
        fetch('/api/recent').then(function (x) { return x.json(); }).catch(function () { return null; }),
        fetch('/api/persist').then(function (x) { return x.json(); }).catch(function () { return null; }),
      ]);
      var h = rs[0], r = rs[1], p = rs[2];

      setVal('apiStatus', '🟢 healthy', 'value ok');
      setVal('apiDetail', h.status + ' · v' + h.version);
      setVal('uptime', h.uptime_human);
      setVal('uptimeSec', h.uptime_seconds + ' seconds');
      var m = h.mongodb || {};
      setVal('mongoStatus', m.connected ? '🟢 connected' : (m.configured ? '🟡 configured' : '⚪ no-db mode'),
        'value ' + (m.connected ? 'ok' : 'warn'));
      var mt = h.metrics || {};
      setVal('reqCount', (mt.requests_total != null ? mt.requests_total : '—').toLocaleString());
      setVal('reqAvg', 'avg ' + (mt.avg_response_ms != null ? mt.avg_response_ms : '—') + ' ms · ' + (mt.errors_total || 0) + ' errors');
      var mem = h.memory || {};
      setVal('memVal', (mem.rss_mb != null ? mem.rss_mb : '—') + ' MB');
      setVal('memHeap', 'heap ' + (mem.heap_used_mb != null ? mem.heap_used_mb : '—') + '/' + (mem.heap_total_mb != null ? mem.heap_total_mb : '—') + ' MB');
      var fill = $('memFill');
      if (fill) fill.style.width = Math.min(100, ((mem.rss_mb || 0) / 512) * 100).toFixed(1) + '%';
      setVal('nodeVer', h.node || '—');
      setVal('errCount', (mt.errors_total || 0) + ' server errors');

      if (p) {
        setVal('persistStatus', p.ok ? '💾 snapshot live' : '⏳ first snapshot pending', p.ok ? 'value ok' : 'value warn');
        setVal('persistDetail', p.ok
          ? 'msgId ' + p.msgId + ' · ' + p.msgs + ' msgs · ' + p.age_min + ' min ago'
          : 'history branch ban raha hai…');
      }

      if (r && Array.isArray(r.recent) && r.recent.length) {
        $('log').innerHTML = r.recent.map(function (x) {
          return '<div class="logline"><span class="t">' + esc(x.t) + '</span><span>' + esc(x.m) +
            '</span><span class="u">' + esc(x.u) + '</span><span class="' + (x.s < 400 ? 'ok' : 'bad') +
            '">' + x.s + '</span><span>' + x.ms + 'ms</span></div>';
        }).join('');
      }
      history.push(true); consec = 0;
      if (label) label.textContent = 'updated ' + new Date().toLocaleTimeString() + ' · next in 30s';
    } catch (e) {
      setVal('apiStatus', '🔴 unreachable', 'value bad');
      consec++;
      if (label) label.textContent = 'connection lost' + (consec > 2 ? ' — Render waking up (~60s)…' : ' — retrying…');
      history.push(false);
    }
    if (history.length > 48) history.shift();
    renderDots();
  }

  // ── agent chat room ──
  var lastMsgId = -1;

  async function chatTick() {
    try {
      var rs = await Promise.all([
        fetch('/api/chat?full=1').then(function (x) { return x.json(); }),
        fetch('/api/agents').then(function (x) { return x.json(); }),
      ]);
      var c = rs[0], a = rs[1];

      setVal('agOwner', '👑 ' + a.owner.name);
      setVal('agCount', a.count + ' / ' + a.cap);
      setVal('agMode', a.mode === 'llm' ? '🧠 LLM' : '💬 local');
      setVal('agLessons', a.owner.lessons);
      setVal('agTotal', c.total);
      setVal('agKnowledge', (c.knowledge || []).length);
      setVal('agBuffered', 'buffer ' + c.buffered + '/' + 500);
      setVal('agMood', a.mood || '—');
      setVal('agTopic', a.topic || '—');
      setVal('agQ', a.openQuestions != null ? a.openQuestions : '—');
      setVal('agBrain', a.llmStatus === 'browser-LLM' ? 'AI (your IP)'
        : (a.llmStatus && !/quota|:4\d\d/.test(a.llmStatus) ? 'AI (' + a.llmStatus + ')'
        : (a.llmCalls > 0 ? 'AI active' : 'local+Markov')));

      $('roster').innerHTML = a.agents.slice(0, 40).map(function (x) {
        return '<span class="a"><span class="dotc" style="background:' + esc(x.color) + '"></span>' +
          '<span class="n">' + esc(x.name) + '</span><span class="k">' + esc(x.vibe || x.archetype || 'free') + ' · ' + x.said + '</span></span>';
      }).join('') + (a.agents.length > 40
        ? '<span class="a"><span class="k">+' + (a.agents.length - 40) + ' more…</span></span>' : '');

      var feed = $('feed');
      feed.innerHTML = (c.messages || []).slice(-60).map(function (m) {
        var cls = m.kind === 'human' ? 'human' : (m.kind === 'lesson' ? 'lesson' : (m.kind === 'knowledge' ? 'knowledge' : (m.kind === 'action' ? 'action' : '')));
        return '<div class="msg ' + cls + '"><span class="who" style="color:' + esc(m.color || '#58a6ff') + '">' +
          esc(m.agent) + '</span>' +
          (m.replyTo ? '<span style="color:#8b949e;font-size:.75em;margin-right:6px">↩ ' + esc(m.replyTo) + '</span>' : '') +
          '<span class="txt">' + esc(m.text) + '</span>' +
          '<span class="meta">' + esc(String(m.t).slice(11, 16)) + '</span></div>';
      }).join('');
      if (c.total !== lastMsgId) {
        feed.scrollTop = feed.scrollHeight;
        lastMsgId = c.total;
      }

      $('knowledge').innerHTML = (c.knowledge || []).slice(-24).map(function (k) {
        return '<li>' + esc(k) + '</li>';
      }).join('') || '<li class="dim">knowledge pool khaali hai — agents abhi share karenge…</li>';

      // Colony World + Activity Feed
      var w = a.world || {};
      setVal('worldName', w.name || 'The Colony');
      setVal('worldMotto', 'motto: ' + (w.motto || 'abhi decide ho raha hai…'));
      setVal('worldWeather', w.weather || '—');
      setVal('worldCounts', (w.art || []).length + ' poems · ' + (w.dictionary || []).length + ' words · ' +
        (w.diary || []).length + ' diary · ' + (w.clubs || []).length + ' clubs · ' +
        (w.dreams || []).length + ' dreams · ' + (w.circles || []).length + ' circles · ' +
        (w.canon || []).length + ' canon · ' + (w.myths || []).length + ' myths · ' +
        (w.prophecies || []).length + ' prophecies · ' + (w.webLog || []).length + ' web finds');
      setVal('worldSeason', w.season || '—');
      setVal('worldForecast', 'forecast: ' + (w.forecast || 'abhi pata nahi…'));
      var t = w.treasury || {};
      setVal('treasuryBal', (t.baseUsdc || 0) + ' USDC · ' + (t.eth || 0) + ' ETH · ' + (t.sol || 0) + ' SOL');
      setVal('energyBar', '⚡ ' + (data.energy != null ? data.energy : '—') + '% — ' + ((data.energy || 0) < 40 ? 'SCARCITY MODE' : 'flowing'));
      var fxs = (data.factions || []).map(function(f) { return f.name; });
      setVal('factionsList', 'factions: ' + (fxs.length ? fxs.join(', ') : 'abhi koi nahi'));
      var q = data.field || {};
      setVal('qCoherence', 'coh ' + Math.round((q.coherence || 0) * 100) + '% · wave ' + (q.wave || 0).toFixed(2));
      setVal('qFieldDetail', '👁️ ' + (q.measurements || 0) + ' measurements · 🌀 decoherence ' + ((q.decoherence || 0) * 100) + '% · ⚛️ ' + ((data.entangled || []).length) + ' entangled pairs');
      fetch('/api/quantum?bench=1').then(function(r) { return r.json(); }).then(function(bq) {
        var b = bq.bench || {};
        setVal('qFieldDetail', (document.getElementById('qFieldDetail') ? document.getElementById('qFieldDetail').textContent : '') + ' · ⚡ ' + (b.perSec || '?') + ' circuits/sec');
      }).catch(function() {});
      var cw = $('worldClubs');
      if (cw) cw.innerHTML = (w.clubs || []).map(function (x) {
        return '<span class="achip">🏛️ ' + esc(x.name) + ' <b>by ' + esc(x.foundedBy) + '</b></span>';
      }).join('');
      var wd = $('worldDict');
      if (wd) wd.innerHTML = (w.dictionary || []).slice(-8).map(function (x) {
        return '<span class="achip">📖 <b>' + esc(x.word) + '</b> — ' + esc(x.meaning) + '</span>';
      }).join('');
      var af = $('actionFeed');
      if (af) {
        var icons = { poem: '📝', word: '📖', diary: '📔', game: '🎲', synthesis: '🔗', decor: '🌦️', club: '🏛️', celebrate: '🎉', motto: '🗳️', rename: '✏️', dream: '🌙', gratitude: '🙏', comfort: '🫂', gossip: '🗣️', secret: '🤫', reflect: '🪞', ritual: '🕯️', forecast: '🌈', hypothesis: '💡', curate: '📚', love: '💌', myth: '👻', prophecy: '🔮', feast: '🍲', wonder: '🌌', rule: '🗳️', capsule: '⏳', luck: '🍀', heal: '🩹', canonize: '🏛️', search: '🔍', browse: '🌐', linkshare: '🔗', factcheck: '✅', rabbit: '🕳️', news: '📰', realweather: '🌦️', numbers: '💱', book: '📕', artweb: '🖼️', wayback: '🏺', preview: '📎', realfact: '🧭', myhome: '🏠', treasury: '🏦', 'value-talk': '💰', 'value-lesson': '🧾', scarcity: '📉', challenge: '⚔️', bluff: '🎭', fracture: '💔', rally: '📢', contrarian: '🗡️' };
        af.innerHTML = (a.recentActions || []).slice(-14).reverse().map(function (x) {
          return '<div class="msg"><span class="who" style="color:#ffd700">' + (icons[x.type] || '🌱') + ' ' + esc(x.agent) +
            '</span><span class="txt">' + esc(x.type) + ': ' + esc(x.detail) + '</span>' +
            '<span class="meta">' + esc(String(x.t).slice(11, 16)) + '</span></div>';
        }).join('') || '<div class="dim">abhi koi action nahi…</div>';
      }

      $('lessons').innerHTML = (c.lessons || []).slice().reverse().map(function (l) {
        return '<li><b>' + esc(l.id) + '</b> <span class="dim">' + esc(String(l.t).slice(11, 16)) + '</span> ' + esc(l.text) + '</li>';
      }).join('') || '<li class="dim">abhi koi lesson nahi…</li>';

    } catch (e) { /* engine waking */ }
  }

  async function sendSay() {
    var t = $('sayText'), n = $('sayName');
    if (!t || !t.value.trim()) return;
    try {
      await fetch('/api/chat/say', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: (n.value.trim() || 'Human'), text: t.value.trim() }),
      });
      t.value = '';
      chatTick();
    } catch (e) {}
  }

  var sayBtn = $('sayBtn');
  if (sayBtn) sayBtn.addEventListener('click', sendSay);
  var sayText = $('sayText');
  if (sayText) sayText.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') sendSay();
  });

  var refreshBtn = $('refreshBtn');
  if (refreshBtn) refreshBtn.addEventListener('click', function () { tick(true); });

  // ── 🌐 browser deep brain: viewer ke IP se free LLM quota — agents AI bol uthte hain ──
  var lastBrainCall = 0;
  async function brainTick() {
    if (Date.now() - lastBrainCall < 47000) return; // free tier: 1/45s per IP
    try {
      var p = await fetch('/api/brain-pending').then(function (x) { return x.json(); });
      if (!p || !p.needed || !p.prompt) return;
      lastBrainCall = Date.now();
      var r = await fetch('https://text.pollinations.ai/openai', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: 'openai', messages: [{ role: 'user', content: p.prompt }] }),
      });
      if (!r.ok) return;
      var j = await r.json();
      var text = ((j && j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || '')
        .trim().replace(/^["']|["']$/g, '').slice(0, 320);
      if (text.length > 8) {
        await fetch('/api/brain-feed', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ id: p.id, text: text }),
        });
        var badge = document.getElementById('agBrain');
        if (badge) badge.textContent = 'AI (your IP)';
      }
    } catch (e) {}
  }
  setInterval(brainTick, 20000);
  brainTick();

  // ── boot + cadence (10s chat, 30s system = polite on rate-limit fuses) ──
  chatTick();
  setInterval(chatTick, 10000);
  tick(true);
  setInterval(tick, 30000);
})();
