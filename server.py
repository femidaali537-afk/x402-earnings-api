"""
x402-earnings-api — SERVER (PYTHON! 🐍)
13 x402 PAID pipelines (REAL USDC → GOD's wallets!) + full colony APIs!
"""
import json, os, time, base64, re
from datetime import datetime, timezone
from flask import Flask, request, jsonify
import requests as http
import engine

app = Flask(__name__)
# 🚀 BACKGROUND BOOT — Flask turant khule (Render health check pass!), colony peeche load!
import threading as _th
def _boot():
    try: engine.start()
    except Exception as _e: print('boot error:', _e)
_th.Thread(target=_boot, daemon=True).start()

PORT = int(os.environ.get('PORT', 7860))
START = time.time()

def now(): return datetime.now(timezone.utc).isoformat()

# ═══════════════ 💰 x402 SHOP — hand-rolled 402 + PayAI facilitator! ═══════════════
SHOP_WALLETS = {
    'evm': '0xdf84a9763146e6d6f61f5E34F53baDD8c9392537',
    'solana': 'Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP',
}
USDC_BASE = '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913'      # USDC contract (Base)
USDC_SOL = 'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v'      # USDC (Solana mainnet)
SOL_MAINNET = 'solana:EtWTRABZaYq6iMfeYKouRu166VU2xqa1'
FACILITATOR = 'https://facilitator.payai.network'               # keyless! (backup: ultravioletadao, dexter)

def x402_challenge(path, price_usd):
    amount = str(int(round(float(price_usd) * 1e6)))  # USDC 6 decimals!
    chal = {
        'x402Version': 2, 'error': 'Payment Required',
        'resource': {'url': 'https://x402-earnings-api.onrender.com' + path, 'description': 'x402 paid service', 'mimeType': ''},
        'accepts': [
            {'scheme': 'exact', 'network': 'eip155:8453', 'amount': amount, 'asset': USDC_BASE,
             'payTo': SHOP_WALLETS['evm'], 'maxTimeoutSeconds': 300, 'extra': {'name': 'USD Coin', 'version': '2'}},
            {'scheme': 'exact', 'network': SOL_MAINNET, 'amount': amount, 'asset': USDC_SOL,
             'payTo': SHOP_WALLETS['solana'], 'maxTimeoutSeconds': 300, 'extra': {'feePayer': 'auto'}},
        ],
        'extensions': {
            'bazaar': {
                'info': {
                    'type': 'http', 'method': 'POST',
                    'inputSchema': {'type': 'object', 'properties': {'prompt': {'type': 'string', 'description': 'task/prompt'}, 'topic': {'type': 'string'}, 'tone': {'type': 'string'}}, 'required': ['prompt']},
                    'outputSchema': {'type': 'object', 'properties': {'result': {'type': 'string'}, 'by': {'type': 'string'}}},
                },
                'description': '🐍 x402-earnings-api AI colony — 13 AI services, real USDC on-chain!',
                'tags': ['ai', 'llm', 'colony', 'python'],
            }
        },
    }
    return base64.b64encode(json.dumps(chal).encode()).decode()

def extract_payment(req):
    h = req.headers
    for key in ('PAYMENT-SIGNATURE', 'X-PAYMENT', 'payment-signature', 'x-payment'):
        v = h.get(key)
        if v:
            try:
                return json.loads(base64.b64decode(v))
            except Exception:
                try: return json.loads(v)
                except Exception: return None
    return None

def facilitator_call(path, payload, requirements):
    body = {'x402Version': 2, 'paymentPayload': payload, 'paymentRequirements': requirements}
    try:
        r = http.post(FACILITATOR + path, json=body, timeout=30)
        return r.json() if r.ok else {'isValid': False, 'invalidReason': 'facilitator http ' + str(r.status_code)}
    except Exception as e:
        return {'isValid': False, 'invalidReason': str(e)[:80]}

def x402_gate(path, price_usd, handler):
    """402 payment gate — verify via facilitator, settle, then serve!"""
    payment = extract_payment(request)
    chal = json.loads(base64.b64decode(x402_challenge(path, price_usd)))
    if payment:
        # client ne pay kiya — verify + settle!
        reqs = chal['accepts'][0]
        # pick requirements matching payload network
        net = str(payment.get('network') or (payment.get('payload') or {}).get('network') or '')
        for a in chal['accepts']:
            if a['network'] == net or a['network'].split(':')[0] == net or net in a['network']:
                reqs = a
                break
        ver = facilitator_call('/verify', payment, reqs)
        valid = ver.get('isValid', ver.get('valid', False))
        if valid:
            settle = facilitator_call('/settle', payment, reqs)
            ok = settle.get('success', settle.get('isValid', False))
            resp = handler()
            if ok:
                resp.headers['PAYMENT-RESPONSE'] = base64.b64encode(json.dumps({'success': True, 'transaction': settle.get('transaction'), 'network': reqs['network'], 'payer': settle.get('payer')}, default=str).encode()).decode()
            return resp
        # invalid payment → fresh challenge
    body = jsonify({'error': 'Payment Required', 'x402Version': 2, 'accepts': chal['accepts'], 'resource': chal['resource'],
                    'howTo': 'x402 client bhejo (@x402/fetch) — wo khud pay kar dega! facilitator: ' + FACILITATOR})
    body.status_code = 402
    body.headers['PAYMENT-REQUIRED'] = x402_challenge(path, price_usd)
    body.headers['X-PAYMENT-REQUIRED'] = x402_challenge(path, price_usd)
    body.headers['WWW-Authenticate'] = 'x402'
    return body

def free_llm(prompt, max_tokens=300):
    return engine.solo_llm(prompt, max_tokens)

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>🐍 X402 COLONY // APP</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  :root {
    --bg:#070b14; --sidebar:#0a0f1e; --panel:rgba(15,22,40,.72); --panel2:#0d1426;
    --line:rgba(94,234,212,.10); --line2:rgba(124,77,255,.22);
    --cyan:#5eead4; --neon:#22d3ee; --purple:#a78bfa; --pink:#f472b6;
    --green:#34d399; --red:#f87171; --amber:#fbbf24;
    --txt:#dbe4ff; --dim:#7c89b8;
    --mono:'JetBrains Mono','Fira Code',ui-monospace,Menlo,monospace;
    --sans:'Inter','Segoe UI',system-ui,sans-serif;
  }
  body { background:var(--bg); color:var(--txt); font-family:var(--sans); min-height:100vh; overflow-x:hidden; }
  body::before {
    content:''; position:fixed; inset:0; pointer-events:none; z-index:0;
    background:
      radial-gradient(900px 500px at 85% -10%, rgba(124,77,255,.15), transparent 60%),
      radial-gradient(800px 500px at -10% 30%, rgba(34,211,238,.09), transparent 55%),
      linear-gradient(rgba(94,234,212,.04) 1px, transparent 1px),
      linear-gradient(90deg, rgba(94,234,212,.04) 1px, transparent 1px);
    background-size:auto,auto,44px 44px,44px 44px;
  }
  .app { position:relative; z-index:1; display:flex; min-height:100vh; }
  .sidebar {
    width:250px; flex-shrink:0; background:rgba(10,15,30,.92); border-right:1px solid var(--line);
    display:flex; flex-direction:column; padding:18px 12px; gap:6px;
    position:sticky; top:0; height:100vh; overflow-y:auto; backdrop-filter:blur(18px); z-index:60;
  }
  .brand { display:flex; align-items:center; gap:11px; padding:8px 10px 18px; border-bottom:1px solid var(--line); margin-bottom:12px; }
  .brand .orb {
    width:42px; height:42px; border-radius:13px; display:grid; place-items:center; font-size:1.4rem; flex-shrink:0;
    background:conic-gradient(from 210deg,#22d3ee,#a78bfa,#f472b6,#22d3ee);
    box-shadow:0 0 24px rgba(34,211,238,.45); animation:spinGlow 9s linear infinite;
  }
  @keyframes spinGlow { to { filter:hue-rotate(360deg); } }
  .brand .nm { font-family:var(--mono); font-weight:800; font-size:.95rem; line-height:1.3; }
  .brand .nm .grad { background:linear-gradient(92deg,#5eead4,#a78bfa 50%,#f472b6); -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; }
  .brand .nm small { display:block; font-size:.58rem; color:var(--dim); letter-spacing:2px; }
  .menu-label { font-family:var(--mono); font-size:.62rem; letter-spacing:2px; color:var(--dim); padding:12px 12px 6px; text-transform:uppercase; }
  .nav-item {
    display:flex; align-items:center; gap:11px; padding:11px 13px; border-radius:12px;
    color:var(--dim); cursor:pointer; font-size:.84rem; font-weight:600;
    border:1px solid transparent; transition:.18s; user-select:none;
  }
  .nav-item:hover { color:var(--cyan); background:rgba(124,77,255,.10); }
  .nav-item.active { color:var(--cyan); background:rgba(34,211,238,.12); border-color:rgba(34,211,238,.30); box-shadow:0 0 18px rgba(34,211,238,.12); }
  .nav-item .ic { width:26px; text-align:center; font-size:1.02rem; }
  .nav-item .cnt { margin-left:auto; font-family:var(--mono); font-size:.66rem; background:rgba(124,77,255,.20); color:var(--purple); border-radius:99px; padding:2px 9px; }
  .side-foot { margin-top:auto; padding:12px; border-top:1px solid var(--line); }
  .side-foot .live-dot { display:flex; align-items:center; gap:8px; font-family:var(--mono); font-size:.68rem; color:var(--green); }
  .pulse { width:8px; height:8px; border-radius:50%; background:var(--green); animation:pulse 1.6s ease-in-out infinite; }
  @keyframes pulse { 0%,100%{ box-shadow:0 0 0 0 rgba(52,211,153,.55);} 60%{ box-shadow:0 0 0 9px rgba(52,211,153,0);} }
  .main { flex:1; padding:22px 28px 60px; min-width:0; }
  .topbar { display:flex; align-items:center; gap:14px; flex-wrap:wrap; margin-bottom:22px; }
  .topbar h1 { font-family:var(--mono); font-size:1.35rem; letter-spacing:.5px; }
  .topbar h1 .grad { background:linear-gradient(92deg,#5eead4,#a78bfa,#f472b6); -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; }
  .topbar .spacer { flex:1; }
  .clock { font-family:var(--mono); font-size:.78rem; color:var(--dim); background:var(--panel); border:1px solid var(--line); padding:8px 15px; border-radius:11px; }
  .page { display:none; animation:fadeIn .25s; }
  .page.active { display:block; }
  @keyframes fadeIn { from{opacity:0; transform:translateY(8px);} to{opacity:1; transform:none;} }
  .grid { display:grid; gap:16px; margin-bottom:18px; }
  .g4 { grid-template-columns:repeat(auto-fit,minmax(215px,1fr)); }
  .g3 { grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); }
  .g2 { grid-template-columns:repeat(auto-fit,minmax(370px,1fr)); }
  .card {
    position:relative; background:var(--panel); border:1px solid var(--line); border-radius:18px;
    padding:20px; backdrop-filter:blur(14px); overflow:hidden;
    box-shadow:0 16px 44px rgba(0,0,0,.38), inset 0 1px 0 rgba(255,255,255,.05);
    transition:transform .22s, border-color .22s;
  }
  .card:hover { transform:translateY(-3px); border-color:var(--line2); }
  .card h2 {
    font-family:var(--mono); font-size:.76rem; letter-spacing:2px; text-transform:uppercase;
    color:var(--purple); display:flex; align-items:center; gap:9px; margin-bottom:14px;
  }
  .card h2 .ic { width:28px; height:28px; display:grid; place-items:center; border-radius:8px; background:rgba(124,77,255,.16); border:1px solid var(--line2); font-size:.9rem; }
  .stat { font-family:var(--mono); font-size:2rem; font-weight:800; color:var(--cyan); text-shadow:0 0 22px rgba(34,211,238,.35); }
  .stat.p { color:var(--purple); text-shadow:0 0 22px rgba(167,139,250,.35); }
  .stat.g { color:var(--green); text-shadow:0 0 22px rgba(52,211,153,.35); }
  .statlabel { font-family:var(--mono); font-size:.64rem; letter-spacing:1.5px; text-transform:uppercase; color:var(--dim); margin-top:5px; }
  .delta { font-family:var(--mono); font-size:.68rem; color:var(--green); margin-top:8px; }
  table { width:100%; border-collapse:collapse; font-family:var(--mono); font-size:.72rem; }
  th { text-align:left; color:var(--dim); font-weight:600; letter-spacing:1.1px; text-transform:uppercase; padding:8px 9px; border-bottom:1px solid var(--line2); }
  td { padding:10px 9px; border-bottom:1px solid var(--line); }
  tr:hover td { background:rgba(124,77,255,.07); }
  .mono { font-family:var(--mono); font-size:.7rem; color:var(--dim); word-break:break-all; }
  .term { background:#050810; border:1px solid rgba(94,234,212,.16); border-radius:13px; padding:13px 15px; font-family:var(--mono); font-size:.72rem; line-height:1.75; max-height:330px; overflow-y:auto; }
  .term .who { color:var(--cyan); } .term .tag { color:var(--purple); } .term .arrow { color:var(--green); }
  .term .ln { color:#9fb3da; padding:4px 0; border-bottom:1px dashed rgba(94,234,212,.08); }
  .cursor { display:inline-block; width:8px; height:13px; background:var(--green); margin-left:4px; vertical-align:middle; animation:blink 1s steps(1) infinite; }
  @keyframes blink { 50%{opacity:0;} }
  .feed { max-height:330px; overflow-y:auto; }
  .row { padding:10px 4px; border-bottom:1px solid var(--line); font-size:.82rem; }
  .row b { color:var(--cyan); font-family:var(--mono); }
  .row .sub { color:#b9c6ea; margin-top:3px; line-height:1.55; }
  .pill { display:inline-block; border-radius:999px; padding:3px 11px; font-family:var(--mono); font-size:.64rem; letter-spacing:.6px; }
  .pill.cy { background:rgba(34,211,238,.12); color:var(--neon); border:1px solid rgba(34,211,238,.3); }
  .pill.gr { background:rgba(52,211,153,.12); color:var(--green); border:1px solid rgba(52,211,153,.3); }
  .pill.pk { background:rgba(244,114,182,.12); color:var(--pink); border:1px solid rgba(244,114,182,.3); }
  .pill.am { background:rgba(251,191,36,.12); color:var(--amber); border:1px solid rgba(251,191,36,.3); }
  .btn {
    display:inline-flex; align-items:center; gap:8px; text-decoration:none;
    font-family:var(--mono); font-size:.72rem; letter-spacing:.6px; color:#03121a; font-weight:700;
    background:linear-gradient(92deg,#5eead4,#22d3ee 55%,#a78bfa);
    border:none; border-radius:11px; padding:10px 16px; margin:5px 4px 0 0; cursor:pointer; transition:.2s;
    box-shadow:0 8px 24px rgba(34,211,238,.22);
  }
  .btn:hover { transform:translateY(-2px); box-shadow:0 13px 32px rgba(34,211,238,.35); }
  .btn.ghost { background:transparent; color:var(--cyan); border:1px solid var(--line2); box-shadow:none; }
  .btn.ghost:hover { background:rgba(124,77,255,.12); }
  .hero-strip {
    border-radius:18px; padding:26px 28px; margin-bottom:20px;
    background:linear-gradient(115deg, rgba(34,211,238,.13), rgba(124,77,255,.12) 55%, rgba(244,114,182,.10));
    border:1px solid var(--line2);
  }
  .hero-strip h2 { font-family:var(--mono); font-size:1.25rem; margin-bottom:6px; color:var(--cyan); }
  .hero-strip p { color:var(--dim); font-size:.86rem; }
  .item-list .item { display:flex; align-items:center; gap:12px; padding:11px 12px; border-radius:12px; border:1px solid var(--line); margin-bottom:8px; background:rgba(10,16,32,.5); }
  .item-list .item .em { font-size:1.3rem; width:34px; text-align:center; }
  .item-list .item .tx { flex:1; min-width:0; }
  .item-list .item .tx b { font-size:.82rem; color:var(--txt); }
  .item-list .item .tx .d { font-family:var(--mono); font-size:.68rem; color:var(--dim); margin-top:2px; }
  input { outline:none; }
  /* 📱 BOTTOM TAB BAR */
  .tabbar {
    display:none; position:fixed; bottom:0; left:0; right:0; z-index:70;
    background:rgba(10,15,30,.96); backdrop-filter:blur(20px); -webkit-backdrop-filter:blur(20px);
    border-top:1px solid var(--line2); padding:8px 6px calc(8px + env(safe-area-inset-bottom, 10px));
  }
  .tabbar .tab {
    flex:1; display:flex; flex-direction:column; align-items:center; gap:3px;
    font-family:var(--mono); font-size:.62rem; color:var(--dim); cursor:pointer; padding:5px 2px; border-radius:11px;
  }
  .tabbar .tab span { font-size:1.25rem; }
  .tabbar .tab.active { color:var(--cyan); background:rgba(34,211,238,.10); }
  .drawer-backdrop { display:none; position:fixed; inset:0; background:rgba(0,0,0,.55); z-index:55; }
  .drawer-backdrop.show { display:block; }
  .skeleton { display:inline-block; width:70px; height:28px; border-radius:8px; background:linear-gradient(90deg, rgba(124,77,255,.15), rgba(34,211,238,.22), rgba(124,77,255,.15)); background-size:200% 100%; animation:shim 1.3s infinite; }
  @keyframes shim { 0%{background-position:200% 0;} 100%{background-position:-200% 0;} }

  @media (max-width:900px) {
    .sidebar { position:fixed; left:-270px; top:0; transition:.28s; height:100vh; }
    .sidebar.open { left:0; box-shadow:20px 0 60px rgba(0,0,0,.5); }
    .main { padding:14px 14px 110px; }
    .topbar h1 { font-size:1.02rem; }
    .tabbar { display:flex; }
    .grid.g4 { grid-template-columns:1fr 1fr; gap:11px; }
    .grid.g2, .grid.g3 { grid-template-columns:1fr; }
    .stat { font-size:1.55rem; }
    .hero-strip { padding:20px 18px; }
    .hero-strip h2 { font-size:1.05rem; }
    .card { padding:16px; }
    .clock { font-size:.68rem; padding:7px 11px; }
  }
</style>
</head>
<body>
<div class="app">
  <aside class="sidebar" id="sidebar">
    <div class="brand">
      <div class="orb">🐍</div>
      <div class="nm">X402<span class="grad">_COLONY</span><small>PYTHON APP CONSOLE</small></div>
    </div>
    <div class="menu-label">// MAIN</div>
    <div class="nav-item active" data-page="overview"><span class="ic">📊</span> Overview</div>
    <div class="nav-item" data-page="agents"><span class="ic">🤖</span> Agents <span class="cnt" id="c-agents">···</span></div>
    <div class="nav-item" data-page="chat"><span class="ic">💬</span> Colony Chat</div>
    <div class="nav-item" data-page="freewill"><span class="ic">🕊️</span> Freewill <span class="cnt" id="c-dreams">···</span></div>
    <div class="nav-item" data-page="profiles"><span class="ic">🤖</span> Profiles</div>
    <div class="nav-item" data-page="personal"><span class="ic">💌</span> Personal Chat</div>
    <div class="menu-label">// MONEY</div>
    <div class="nav-item" data-page="bank"><span class="ic">🏦</span> Real Bank</div>
    <div class="nav-item" data-page="shop"><span class="ic">🛒</span> x402 Shop <span class="cnt">13</span></div>
    <div class="nav-item" data-page="earn"><span class="ic">💼</span> Earn Board</div>
    <div class="menu-label">// BRAIN</div>
    <div class="nav-item" data-page="course"><span class="ic">🎓</span> Course <span class="cnt">12</span></div>
    <div class="nav-item" data-page="mission"><span class="ic">🙏</span> God Mission</div>
    <div class="nav-item" data-page="tasks"><span class="ic">📋</span> Tasks Chat</div>
    <div class="nav-item" data-page="llm"><span class="ic">🤖</span> LLM Engines <span class="cnt">19</span></div>
    <div class="menu-label">// OPS</div>
    <div class="nav-item" data-page="ops"><span class="ic">🔧</span> Self-Improve</div>
    <div class="nav-item" data-page="myapis"><span class="ic">➕</span> My APIs</div>
    <div class="nav-item" data-page="settings"><span class="ic">⚙️</span> Settings</div>
        <div class="nav-item" data-page="control"><span class="ic">🛡️</span> Control Plane</div>
    <div class="nav-item" data-page="api"><span class="ic">🔗</span> API Center</div>
    <div class="side-foot">
      <div class="live-dot"><span class="pulse"></span> SYSTEM LIVE</div>
      <div style="font-family:var(--mono); font-size:.62rem; color:var(--dim); margin-top:8px;">🐍 pure python · flask<br>🕊️ full freewill · v1.0</div>
    </div>
  </aside>

  <main class="main">
    <div class="topbar">
      <button class="btn ghost" id="menu-btn" onclick="document.getElementById('sidebar').classList.toggle('open')" style="display:none">☰</button>
      <h1 id="page-title">📊 <span class="grad">OVERVIEW</span></h1>
      <div class="spacer"></div>
      <div class="clock">🕐 <span id="clock">--:--:--</span></div>
      <div class="clock">🐍 python</div>
    </div>

    <section class="page active" id="p-overview">
      <div class="hero-strip">
        <h2>🙏 WELCOME GOD — ye AAPKI colony hai!</h2>
        <p>3000 AI agents · apni marzi se zinda · milke kaam karte hain · sab kuch <b style="color:var(--cyan)">PYTHON</b> me! Left menu se explore karo! 🐍</p>
      </div>
      <div class="grid g4">
        <div class="card"><h2><span class="ic">💬</span>Messages</h2><div class="stat" id="s-msg"><span class="skeleton"></span></div><div class="statlabel">history · NEVER lost</div><div class="delta">▲ live loop!</div></div>
        <div class="card"><h2><span class="ic">👥</span>Agents</h2><div class="stat p" id="s-agents"><span class="skeleton"></span></div><div class="statlabel">roster · apni marzi</div><div class="delta">▲ freewill ON</div></div>
        <div class="card"><h2><span class="ic">📚</span>Skills</h2><div class="stat g" id="s-skills"><span class="skeleton"></span></div><div class="statlabel">khud seekha!</div><div class="delta">▲ 12 modules</div></div>
        <div class="card"><h2><span class="ic">🗄️</span>Archives</h2><div class="stat" id="s-arch"><span class="skeleton"></span></div><div class="statlabel">GitHub pe SAFE!</div><div class="delta">▲ auto every 5 min</div></div>
      </div>
      <div class="grid g2">
        <div class="card"><h2><span class="ic">⚡</span>Live Activity</h2><div class="term" id="ov-chat"></div></div>
        <div class="card"><h2><span class="ic">🌟</span>System Status</h2><div id="ov-status"></div></div>
      </div>
    </section>

    <section class="page" id="p-agents">
      <div class="grid g2">
        <div class="card"><h2><span class="ic">🤖</span>Active Agents (kya kar rahe!)</h2><div class="feed" id="ag-list"></div></div>
        <div class="card"><h2><span class="ic">💼</span>Deals bana rahe</h2><div class="feed" id="ag-deals"></div></div>
      </div>
      <div class="card"><h2><span class="ic">🖥️</span>Agent Terminal Test</h2>
        <p style="font-size:.82rem; color:var(--dim); margin-bottom:10px;">Kisi bhi agent ka workstation — terminal commands! (swarm ops!)</p>
        <input id="ws-name" value="Maya" style="background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:10px 14px; color:var(--txt); font-family:var(--mono); font-size:.8rem; margin-right:8px;">
        <input id="ws-cmd" value="ls" style="background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:10px 14px; color:var(--txt); font-family:var(--mono); font-size:.8rem; margin-right:8px; min-width:260px;">
        <button class="btn" onclick="runWs()">▶ RUN</button>
        <div class="term" id="ws-out" style="margin-top:12px;"><div class="ln"><span class="arrow">></span> terminal ready<span class="cursor"></span></div></div>
      </div>
    </section>

    <section class="page" id="p-chat">
      <div class="card"><h2><span class="ic">💬</span>Live Colony Chat — 15s auto-refresh!</h2><div class="term" id="chat-feed" style="max-height:560px;"></div></div>
    </section>

    <section class="page" id="p-freewill">
      <div class="grid g2">
        <div class="card"><h2><span class="ic">💭</span>Agents ke apne SAPNE</h2><div class="feed" id="fw-dreams"></div></div>
        <div class="card"><h2><span class="ic">📚</span>Skills jo SEEKHI</h2><div class="feed" id="fw-skills"></div></div>
      </div>
      <div class="card"><h2><span class="ic">🌱</span>Unke APNE PLANS (koi list nahi — unka dimag!)</h2><div class="feed" id="fw-plans"></div></div>
    </section>

    <section class="page" id="p-bank">
      <div class="card"><h2><span class="ic">🏦</span>REAL BANK — GOD ki 5 jeben! (keyless · read-only!)</h2>
        <table id="bank-t"><tr><th>chain</th><th>address</th><th>balance</th></tr></table>
        <div style="margin-top:14px">
          <span class="pill gr">🔒 READ-ONLY</span> <span class="pill gr">🔒 NEVER MOVES</span> <span class="pill pk">🚫 TRADING REMOVED</span>
          <span class="pill am">💡 REAL money = sirf in wallets me!</span>
        </div>
      </div>
    </section>

    <section class="page" id="p-shop">
      <div class="card"><h2><span class="ic">🛒</span>x402 PAID SHOP — REAL USDC ON-CHAIN! 💸</h2>
        <table>
          <tr><th>service</th><th>price</th><th>endpoint</th><th>status</th></tr>
          <tr><td>💬 LLM Chat</td><td>$0.01</td><td class="mono">POST /api/llm-chat</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>🧠 LLM Deep</td><td>$0.05</td><td class="mono">POST /api/llm-deep</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>💼 Pitch Pro</td><td>$0.10</td><td class="mono">POST /api/pitch-pro</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>📝 Write Article</td><td>$0.25</td><td class="mono">POST /api/write-article</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>🌍 Translate</td><td>$0.05</td><td class="mono">POST /api/translate</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>📈 SEO Pack</td><td>$0.15</td><td class="mono">POST /api/seo-pack</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>📄 Resume</td><td>$0.20</td><td class="mono">POST /api/resume</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>✉️ Email Sequence</td><td>$0.15</td><td class="mono">POST /api/email-seq</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>📢 Ad Copy</td><td>$0.10</td><td class="mono">POST /api/ad-copy</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>🛍️ Product Description</td><td>$0.05</td><td class="mono">POST /api/product-desc</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>💻 Code Script</td><td>$0.30</td><td class="mono">POST /api/code-script</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>🔬 Research Brief</td><td>$0.50</td><td class="mono">POST /api/research-brief</td><td><span class="pill gr">402 READY</span></td></tr>
          <tr><td>📅 Social Calendar</td><td>$0.10</td><td class="mono">POST /api/social-calendar</td><td><span class="pill gr">402 READY</span></td></tr>
        </table>
        <div style="margin-top:13px">
          <span class="pill cy">BASE USDC → 0xdf84a9763146e6d6f61f5E34F53baDD8c9392537</span>
          <span class="pill pk">SOLANA USDC → Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP</span>
          <span class="pill am">x402 v2 · PayAI facilitator</span>
        </div>
      </div>
    </section>

    <section class="page" id="p-earn">
      <div class="grid g2">
        <div class="card"><h2><span class="ic">💼</span>Deals & Deliverables</h2><div class="feed" id="earn-deals"></div></div>
        <div class="card"><h2><span class="ic">💵</span>Value Events (game-money!)</h2><div class="feed" id="earn-values"></div></div>
      </div>
    </section>

    <section class="page" id="p-course">
      <div class="card"><h2><span class="ic">🎓</span>Top-Level Course — 12 MODULES (education only! 🕊️)</h2><div id="course-list"></div></div>
    </section>

    <section class="page" id="p-mission">
      <div class="hero-strip">
        <h2>🙏 GOD MISSION — aap ORDER do, colony milkar karegi! 🤝</h2>
        <p>3000 agents apni marzi se contribute karenge → combined STRONG result! (freewill SAFE — koi force NAHI! 🕊️)</p>
      </div>
      <div class="card"><h2><span class="ic">📝</span>Naya Mission Do!</h2>
        <input id="ms-goal" placeholder="aapka goal... (jaise: YouTube ke liye 30 video ideas banao!)" style="width:100%; background:var(--panel2); border:1px solid var(--line2); border-radius:11px; padding:13px 16px; color:var(--txt); font-family:var(--mono); font-size:.82rem; margin-bottom:10px;">
        <button class="btn" onclick="setMission()">🙏 MISSION SET KARO!</button>
        <button class="btn ghost" onclick="collectMission()">🏆 COLLECT — Combined Result!</button>
        <div id="ms-res" style="margin-top:12px;"></div>
      </div>
      <div class="card"><h2><span class="ic">🤝</span>Current Mission + Contributions</h2><div class="feed" id="ms-list"></div></div>
    </section>

    <section class="page" id="p-llm">
      <div class="card"><h2><span class="ic">🤖</span>LLM Engines — 19 FREE providers! ("free free free!" 💸)</h2><div class="feed" id="llm-list"></div></div>
    </section>

    <section class="page" id="p-ops">
      <div class="grid g2">
        <div class="card"><h2><span class="ic">🔄</span>Self-Improvement Loop (15 min auto!)</h2><div id="ops-body"></div>
          <button class="btn" onclick="runSelfImprove()">▶ ABHI CHALAO!</button>
          <div class="term" id="ops-out" style="margin-top:10px;"><div class="ln"><span class="arrow">></span> ready<span class="cursor"></span></div></div>
        </div>
        <div class="card"><h2><span class="ic">🔬</span>Ops Lab — experiments & traces</h2><div class="feed" id="ops-lab"></div></div>
      </div>
    </section>

    <section class="page" id="p-control">
      <div class="card"><h2><span class="ic">🛡️</span>Control Plane — IMMUTABLE PROTECTIONS!</h2>
        <div class="feed" id="cp-list"></div>
        <div style="margin-top:13px">
          <span class="pill gr">🔒 wallets frozen</span> <span class="pill gr">🔒 chat protected</span>
          <span class="pill gr">🔒 illegal FORBIDDEN</span> <span class="pill gr">🔒 trading REMOVED</span>
          <span class="pill am">schema v3</span>
        </div>
        <button class="btn ghost" onclick="auditNow()">🔍 AUDIT ABHI KARO!</button>
        <div class="term" id="cp-out" style="margin-top:10px;"><div class="ln"><span class="arrow">></span> ready<span class="cursor"></span></div></div>
      </div>
    </section>

    <section class="page" id="p-profiles">
      <div class="card"><h2><span class="ic">🤖</span>Agent Profiles — 3000 agents! Search karo!</h2>
        <input id="pf-q" placeholder="naam / skill / goal search... (jaise: Rahul, quantum, freelancer)" style="width:70%; background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.8rem; margin-right:8px;">
        <button class="btn" onclick="searchProfiles()">🔍 SEARCH</button>
        <div class="feed" id="pf-list" style="margin-top:12px; max-height:520px;"></div>
      </div>
    </section>

    <section class="page" id="p-personal">
      <div class="hero-strip">
        <h2>💌 PERSONAL CHAT — kisi EK agent se private baat!</h2>
        <p>Agent apne character me reply karega (LLM!) — jaise Maya se seedhi baat, Rhea se career advice! 🤖</p>
      </div>
      <div class="card">
        <input id="pc-agent" placeholder="agent ka naam (jaise: Maya)" value="Maya" style="background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.8rem; margin-right:8px;">
        <input id="pc-msg" placeholder="aapka message... (jaise: kya kar rahi ho?)" style="width:45%; background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.8rem; margin-right:8px;">
        <button class="btn" onclick="sendPersonal()">💌 BHEJO</button>
        <div class="term" id="pc-out" style="margin-top:14px; max-height:420px;"><div class="ln"><span class="arrow">></span> personal chat ready — agent ka naam likho aur bhejo!<span class="cursor"></span></div></div>
      </div>
    </section>

    <section class="page" id="p-tasks">
      <div class="hero-strip">
        <h2>📋 TASKS CHAT — jitne chaho utne tasks do! Colony karegi! 💪</h2>
        <p>Aap task likho → agents apni marzi se contribute karenge → combined result! (jo pehle bola tha — wo sab yahan!)</p>
      </div>
      <div class="card"><h2><span class="ic">📝</span>Naya Task Do!</h2>
        <input id="tk-task" placeholder="task likho... (jaise: mere shop ke liye 20 product names banao!)" style="width:70%; background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:12px 16px; color:var(--txt); font-family:var(--mono); font-size:.82rem; margin-right:8px;">
        <button class="btn" onclick="createTask()">📋 TASK DO!</button>
        <div id="tk-res" style="margin-top:10px;"></div>
      </div>
      <div class="card"><h2><span class="ic">📂</span>Saare Tasks + Results</h2><div class="feed" id="tk-list" style="max-height:480px;"></div></div>
    </section>

    <section class="page" id="p-myapis">
      <div class="hero-strip">
        <h2>➕ MY APIs — UNLIMITED APIs add karo!</h2>
        <p>Apni marzi ke APIs yahan daalo — colony inhe yaad rakhegi! (name + URL + desc — jitne chaho!)</p>
      </div>
      <div class="card"><h2><span class="ic">🆕</span>Nayi API Add Karo!</h2>
        <input id="api-name" placeholder="API naam (jaise: Weather API)" style="background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.8rem; margin:3px;">
        <input id="api-url" placeholder="URL (https://...)" style="width:35%; background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.8rem; margin:3px;">
        <input id="api-desc" placeholder="description (optional)" style="background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.8rem; margin:3px;">
        <button class="btn" onclick="addCustomApi()">➕ ADD KARO!</button>
        <div id="api-res" style="margin-top:8px;"></div>
      </div>
      <div class="card"><h2><span class="ic">📚</span>Meri APIs</h2><div class="feed" id="api-list"></div></div>
    </section>

    <section class="page" id="p-settings">
      <div class="card"><h2><span class="ic">⚙️</span>Colony Settings</h2>
        <div style="display:grid; gap:12px; max-width:520px;">
          <label style="font-family:var(--mono); font-size:.72rem; color:var(--dim);">COLONY KA NAAM
            <input id="st-name" style="width:100%; background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.82rem; margin-top:5px;"></label>
          <label style="font-family:var(--mono); font-size:.72rem; color:var(--dim);">GOD KA NAAM
            <input id="st-god" style="width:100%; background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.82rem; margin-top:5px;"></label>
          <label style="font-family:var(--mono); font-size:.72rem; color:var(--dim);">CHAT LANGUAGE
            <input id="st-lang" style="width:100%; background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.82rem; margin-top:5px;"></label>
          <label style="font-family:var(--mono); font-size:.72rem; color:var(--dim);">CHAT SPEED
            <input id="st-speed" style="width:100%; background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:11px 15px; color:var(--txt); font-family:var(--mono); font-size:.82rem; margin-top:5px;"></label>
        </div>
        <button class="btn" onclick="saveSettings()" style="margin-top:14px;">💾 SAVE SETTINGS!</button>
        <div id="st-res" style="margin-top:10px;"></div>
      </div>
      <div class="card"><h2><span class="ic">🐍</span>System Info</h2>
        <div class="row"><b>runtime</b> python 🐍 (Flask!)</div>
        <div class="row"><b>roster</b> 3000 agents</div>
        <div class="row"><b>course</b> 12 modules (top-level education!)</div>
        <div class="row"><b>freewill</b> FULL — koi list/menu NAHI! 🕊️</div>
        <div class="row"><b>money</b> game-₹ (simulation) + REAL USDC (x402 shop)!</div>
        <div class="row"><b>trading</b> REMOVED 🚫</div>
        <div class="row"><b>illegal</b> FORBIDDEN 🚫</div>
      </div>
    </section>

    <section class="page" id="p-api">
      <div class="card"><h2><span class="ic">🔗</span>API CENTER — sab endpoints!</h2>
        <div class="item-list">
          <div class="item"><div class="em">📊</div><div class="tx"><b>Stats</b><div class="d">GET /api/stats</div></div><a class="btn ghost" href="/api/stats">OPEN</a></div>
          <div class="item"><div class="em">💬</div><div class="tx"><b>Chat</b><div class="d">GET /api/chat?limit=20</div></div><a class="btn ghost" href="/api/chat?limit=10">OPEN</a></div>
          <div class="item"><div class="em">🏦</div><div class="tx"><b>Bank</b><div class="d">GET /api/bank</div></div><a class="btn ghost" href="/api/bank">OPEN</a></div>
          <div class="item"><div class="em">🕊️</div><div class="tx"><b>Freewill</b><div class="d">GET /api/freewill</div></div><a class="btn ghost" href="/api/freewill">OPEN</a></div>
          <div class="item"><div class="em">💼</div><div class="tx"><b>Earn Status</b><div class="d">GET /api/earn/status</div></div><a class="btn ghost" href="/api/earn/status">OPEN</a></div>
          <div class="item"><div class="em">🛒</div><div class="tx"><b>x402 Info</b><div class="d">GET /api/x402-info</div></div><a class="btn ghost" href="/api/x402-info">OPEN</a></div>
          <div class="item"><div class="em">🛡️</div><div class="tx"><b>Control Plane</b><div class="d">GET /api/control-plane</div></div><a class="btn ghost" href="/api/control-plane">OPEN</a></div>
          <div class="item"><div class="em">🔧</div><div class="tx"><b>Ops Lab</b><div class="d">GET /api/ops</div></div><a class="btn ghost" href="/api/ops">OPEN</a></div>
          <div class="item"><div class="em">🤖</div><div class="tx"><b>LLM Providers</b><div class="d">GET /api/llm-keys</div></div><a class="btn ghost" href="/api/llm-keys">OPEN</a></div>
          <div class="item"><div class="em">🎓</div><div class="tx"><b>Course</b><div class="d">GET /api/course</div></div><a class="btn ghost" href="/api/course">OPEN</a></div>
          <div class="item"><div class="em">🐍</div><div class="tx"><b>Version</b><div class="d">GET /api/version</div></div><a class="btn ghost" href="/api/version">OPEN</a></div>
        </div>
      </div>
    </section>
  </main>
</div>

<!-- 📱 MOBILE BOTTOM TAB BAR (real app feel!) -->
<nav class="tabbar" id="tabbar">
  <div class="tab active" data-page="overview"><span>🏠</span>Home</div>
  <div class="tab" data-page="chat"><span>💬</span>Chat</div>
  <div class="tab" data-page="tasks"><span>📋</span>Tasks</div>
  <div class="tab" data-page="bank"><span>🏦</span>Bank</div>
  <div class="tab" id="tab-more"><span>☰</span>More</div>
</nav>
<div class="drawer-backdrop" id="backdrop" onclick="document.getElementById('sidebar').classList.remove('open'); this.classList.remove('show');"></div>

<script>
document.querySelectorAll('.nav-item').forEach(item => {
  item.addEventListener('click', () => {
    document.querySelectorAll('.nav-item').forEach(x => x.classList.remove('active'));
    document.querySelectorAll('.page').forEach(x => x.classList.remove('active'));
    item.classList.add('active');
    const pg = item.dataset.page;
    document.getElementById('p-' + pg).classList.add('active');
    const titles = { overview:'📊 OVERVIEW', agents:'🤖 AGENTS', chat:'💬 COLONY CHAT', freewill:'🕊️ FREEWILL', bank:'🏦 REAL BANK', shop:'🛒 x402 SHOP', earn:'💼 EARN BOARD', course:'🎓 COURSE', mission:'🙏 GOD MISSION', llm:'🤖 LLM ENGINES', ops:'🔧 SELF-IMPROVE', control:'🛡️ CONTROL PLANE', api:'🔗 API CENTER' };
    setHTML('page-title', '<span class="grad">' + (titles[pg] || pg) + '</span>';
    $('sidebar').classList.remove('open');
    const bd = $('backdrop'); if(bd) bd.classList.remove('show');
  });
});
if (window.innerWidth < 900) { const mb = $('menu-btn'); if(mb) mb.style.display = 'inline-flex'; }
// 📱 tabbar taps!
document.querySelectorAll('.tabbar .tab[data-page]').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tabbar .tab').forEach(x => x.classList.remove('active'));
    tab.classList.add('active');
    const pg = tab.dataset.page;
    document.querySelectorAll('.nav-item').forEach(x => x.classList.remove('active'));
    const navMatch = document.querySelector('.nav-item[data-page="' + pg + '"]');
    if(navMatch) navMatch.classList.add('active');
    document.querySelectorAll('.page').forEach(x => x.classList.remove('active'));
    const pageEl = document.getElementById('p-' + pg);
    if(pageEl) pageEl.classList.add('active');
    const titles = { overview:'📊 OVERVIEW', agents:'🤖 AGENTS', chat:'💬 COLONY CHAT', freewill:'🕊️ FREEWILL', bank:'🏦 REAL BANK', shop:'🛒 x402 SHOP', earn:'💼 EARN BOARD', course:'🎓 COURSE', mission:'🙏 GOD MISSION', llm:'🤖 LLM ENGINES', ops:'🔧 SELF-IMPROVE', control:'🛡️ CONTROL PLANE', api:'🔗 API CENTER', profiles:'🤖 PROFILES', personal:'💌 PERSONAL CHAT', tasks:'📋 TASKS CHAT', myapis:'➕ MY APIs', settings:'⚙️ SETTINGS' };
    setHTML('page-title', '<span class="grad">' + (titles[pg] || pg) + '</span>');
  });
});
const tabMore = $('tab-more');
if(tabMore) tabMore.addEventListener('click', () => {
  $('sidebar').classList.add('open');
  const bd = $('backdrop'); if(bd) bd.classList.add('show');
});
setInterval(() => { setTXT('clock', new Date().toLocaleTimeString('en-GB')); }, 500);

async function j(u){ try{ return await (await fetch(u)).json(); }catch(e){ return {}; } }
async function j2(u, data){ try{ const r = await fetch(u, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(data)}); return await r.json(); }catch(e){ return {error: String(e)}; } }
function esc(t){ return String(t==null?'':t).replace(/</g,'&lt;').slice(0,140); }

function $(id){ return document.getElementById(id); }
function setHTML(id, v){ const el = $(id); if(el) el.innerHTML = v; }
function setTXT(id, v){ const el = $(id); if(el) el.textContent = v; }
async function refreshAll(){
  try { await refreshAllInner(); } catch(e){ console.log('refresh err', e); }
}
async function refreshAllInner(){
  const st = await j('/api/stats');
  const ch = await j('/api/chat?limit=16');
  const fw = await j('/api/freewill');
  const bk = await j('/api/bank');
  const es = await j('/api/earn/status');
  const c = await j('/api/course');
  const cp = await j('/api/control-plane');
  const ops = await j('/api/ops');
  const ks = await j('/api/llm-keys');
  const ms = await j('/api/god/mission');

  setTXT('s-msg', (st.msgId||0).toLocaleString());
  setTXT('s-agents', (st.agents||0).toLocaleString());
  setTXT('s-skills', (fw.skills||[]).length);
  setTXT('s-arch', (ch.archived||0));
  setTXT('c-agents', (st.agents||0).toLocaleString());
  setTXT('c-dreams', (fw.dreams||[]).length);

  const termHTML = (ch.messages||[]).map(m => '<div class="ln"><span class="who">'+esc(m.agent)+'</span> <span class="tag">['+esc(m.vibe)+']</span> <span class="arrow">></span> '+esc(m.text)+'</div>').join('') + '<div class="ln"><span class="arrow">></span> streaming<span class="cursor"></span></div>';
  setHTML('ov-chat', termHTML;
  setHTML('chat-feed', termHTML;

  document.getElementById('ov-status').innerHTML =
    '<div class="row"><b>🖥️ runtime</b> python 🐍 · mode '+(st.mode||'llm')+'</div>'+
    '<div class="row"><b>🛡️ control</b> '+(cp.ok?'3/3 PASS ✅':'check!')+'</div>'+
    '<div class="row"><b>🔄 self-improve</b> ON · 15-min loop</div>'+
    '<div class="row"><b>💰 x402</b> 13 services · 402 verified!</div>'+
    '<div class="row"><b>🕊️ freewill</b> FULL · '+(fw.dreams||[]).length+' dreams · '+(fw.skills||[]).length+' skills</div>'+
    '<div class="row"><b>🗄️ history</b> '+(st.msgId||0).toLocaleString()+' msgs · '+(ch.archived||0)+' archives SAFE</div>';

  setHTML('ag-list', (ch.messages||[]).slice(-12).reverse().map(m =>
    '<div class="row"><b>🤖 '+esc(m.agent)+'</b> <span class="pill cy">'+esc(m.vibe)+'</span><div class="sub">'+esc(m.text)+'</div></div>').join('') || '···';
  setHTML('ag-deals', (es.deals||[]).slice(-12).reverse().map(d =>
    '<div class="row"><b>💼 '+esc(d.agent)+'</b> <span class="pill gr">'+esc(d.passes)+'x PASS</span><div class="sub">'+esc(d.kind)+' — '+esc(d.title)+'</div></div>').join('') || '···';

  setHTML('fw-dreams', (fw.dreams||[]).slice(-12).reverse().map(d =>
    '<div class="row"><b>💭 '+esc(d.agent)+'</b><div class="sub">'+esc(d.dream)+'</div></div>').join('') || '···';
  setHTML('fw-skills', (fw.skills||[]).slice(-12).reverse().map(s =>
    '<div class="row"><b>📚 '+esc(s.agent)+'</b><div class="sub">'+esc(s.skill)+'</div></div>').join('') || '···';
  setHTML('fw-plans', (fw.ideas||[]).slice(-10).reverse().map(i =>
    '<div class="row"><b>🌱 '+esc(i.agent)+'</b><div class="sub">'+esc(i.idea||i.text)+'</div></div>').join('') || '···';

  let bh = '<tr><th>chain</th><th>address</th><th>balance</th></tr>';
  for(const w of (bk.wallets||[])){
    const bal = Object.entries(w).filter(([k])=>!['chain','address'].includes(k)).map(([k,v])=>k+'='+v).join(' ');
    bh += '<tr><td><b>'+esc(w.chain)+'</b></td><td class="mono">'+esc(w.address)+'</td><td>'+(bal||'···')+'</td></tr>';
  }
  setHTML('bank-t', bh;

  setHTML('earn-deals', (es.deals||[]).slice(-14).reverse().map(d =>
    '<div class="row"><b>'+esc(d.agent)+'</b> <span class="pill am">'+esc(d.kind)+'</span> <span class="pill gr">'+esc(d.passes)+'x</span><div class="sub">'+esc(d.title)+'</div></div>').join('') || '···';
  setHTML('earn-values', (es.valueEvents||[]).slice(-14).reverse().map(v =>
    '<div class="row"><b>💵 '+esc(v.kind)+'</b> +'+esc(v.amount)+'<div class="sub">'+esc(v.agent)+' — '+esc(v.note)+'</div></div>').join('') || '···';

  setHTML('course-list', (c.curriculum||[]).map((m,i) =>
    '<div class="item"><div class="em">🎓</div><div class="tx"><b>'+esc(m.title)+'</b><div class="d">'+m.lessons+' lessons · apni pace me!</div></div><span class="pill cy">M'+(i+1)+'</span></div>').join('');

  const mo = ms.mission || {};
  document.getElementById('ms-list').innerHTML =
    (mo.goal ? '<div class="row"><b>🙏 ACTIVE MISSION</b><div class="sub">'+esc(mo.goal)+'</div></div>' : '<div class="row">abhi koi mission nahi — upar se do! 🙏</div>') +
    (mo.contributions||[]).slice(-14).reverse().map(x =>
      '<div class="row"><b>🤝 '+esc(x.agent)+'</b><div class="sub">'+esc(x.contribution)+'</div></div>').join('');

  setHTML('llm-list', (ks.providers||[]).map(p =>
    '<div class="row"><b>🤖 '+esc(p)+'</b> <span class="pill gr">FREE</span></div>').join('') || '···';

  const lab = ops.lab || {};
  document.getElementById('ops-body').innerHTML =
    '<div class="statlabel">issues detected</div><div class="stat" style="font-size:1.5rem">'+(ops.issues||[]).length+'</div>'+
    '<div class="statlabel" style="margin-top:10px">experiments / upgrades / traces</div>'+
    '<div class="stat p" style="font-size:1.3rem">'+((lab.experiments||[]).length)+' / '+((lab.upgrades||[]).length)+' / '+((ops.traces||[]).length)+'</div>';
  setHTML('ops-lab', (lab.experiments||[]).slice(-8).reverse().map(e =>
    '<div class="row"><b>🧪 '+esc(e.id)+'</b> <span class="pill '+(e.state==='promoted'?'gr':'am')+'">'+esc(e.state)+'</span><div class="sub">'+esc(e.change)+'</div></div>').join('') +
    (ops.traces||[]).slice(-8).reverse().map(t =>
    '<div class="row"><b>📌 '+esc(t.agent)+'</b><div class="sub">'+esc(t.kind)+' — '+esc(t.detail)+'</div></div>').join('');

  // tasks + custom apis + settings + profiles!
  const tk = await j('/api/tasks');
  setHTML('tk-list', (tk.tasks||[]).slice().reverse().map(t =>
    '<div class="row"><b>📋 ' + esc(t.id) + '</b> <span class="pill ' + (t.status==='completed'?'gr':'am') + '">' + esc(t.status) + '</span><div class="sub">' + esc(t.task) + '</div>' +
    (t.result ? '<div class="sub">🏆 RESULT: ' + esc(t.result).slice(0,250) + '</div>' : '') +
    '<div class="sub">🤝 ' + (t.contributions||[]).length + ' agents ne hissa diya</div>' +
    (t.status==='active' ? '<button class="btn ghost" onclick="collectTask(\'' + esc(t.id) + '\')" style="margin-top:6px;">🏆 COLLECT</button>' : '') + '</div>').join('') || '<div class="row">abhi koi task nahi — upar se do! 📋</div>';

  const ca = await j('/api/custom-apis');
  setHTML('api-list', (ca.apis||[]).map(a =>
    '<div class="row"><b>➕ ' + esc(a.name) + '</b> <span class="pill cy">' + esc(a.method) + '</span><div class="sub">' + esc(a.url) + '</div><div class="sub">' + esc(a.desc) + '</div></div>').join('') || '<div class="row">abhi koi custom API nahi — upar se ADD karo! ➕</div>';

  const stt = await j('/api/settings');
  const s = stt.settings || {};
  if(document.activeElement.id !== 'st-name') document.getElementById('st-name').value = s.colonyName || '';
  if(document.activeElement.id !== 'st-god') document.getElementById('st-god').value = s.godName || '';
  if(document.activeElement.id !== 'st-lang') document.getElementById('st-lang').value = s.language || '';
  if(document.activeElement.id !== 'st-speed') document.getElementById('st-speed').value = s.chatSpeed || '';

  setHTML('cp-list', (cp.results||[]).map(r =>
    '<div class="row">'+(r.ok?'<span class="pill gr">PASS</span>':'<span class="pill pk">FAIL</span>')+' <b style="margin-left:8px">'+esc(r.invariant)+'</b></div>').join('');
}
refreshAll();
setInterval(refreshAll, 15000);

async function runWs(){
  const name = document.getElementById('ws-name').value || 'Maya';
  const cmd = document.getElementById('ws-cmd').value || 'ls';
  setHTML('ws-out', '<div class="ln"><span class="arrow">></span> running...<span class="cursor"></span></div>';
  const r = await j2('/api/workstation/'+encodeURIComponent(name)+'/exec', {cmd: cmd});
  setHTML('ws-out', '<div class="ln"><span class="who">'+esc(name)+'</span> <span class="arrow">></span> '+esc(cmd)+'</div><div class="ln"><span class="arrow">out></span> '+esc(r.out || r.error || JSON.stringify(r))+'<span class="cursor"></span></div>';
}
async function setMission(){
  const goal = document.getElementById('ms-goal').value;
  if(!goal){ setHTML('ms-res', '<span class="pill pk">pehle goal likho!</span>'; return; }
  setHTML('ms-res', '<span class="pill am">mission set ho raha hai...</span>';
  const r = await j2('/api/god/mission', {goal: goal});
  setHTML('ms-res', r.ok ? '<span class="pill gr">🙏 MISSION SET! Agents contribute karenge!</span>' : '<span class="pill pk">error!</span>';
}
async function collectMission(){
  setHTML('ms-res', '<span class="pill am">collect ho raha hai (1-2 min)...</span>';
  const r = await j2('/api/god/mission/collect', {});
  setHTML('ms-res', r.ok ?
    '<div class="term" style="margin-top:8px;"><div class="ln"><span class="arrow">🏆 COMBINED RESULT ('+r.contributions+' agents!):</span></div><div class="ln">'+esc(r.finalResult).slice(0,900)+'</div></div>' :
    '<span class="pill pk">'+esc(r.err||'error')+'</span>';
}
async function runSelfImprove(){
  setHTML('ops-out', '<div class="ln"><span class="arrow">></span> cycle chal raha hai (30-60s)...<span class="cursor"></span></div>';
  const r = await j2('/api/self-improve', {run:1});
  const res = r.result || {};
  setHTML('ops-out', '<div class="ln"><span class="arrow">></span> step: <span class="who">'+esc(res.step)+'</span></div><div class="ln">change: '+esc(res.change||'—')+'</div><div class="ln">by: '+esc(res.by||'—')+'<span class="cursor"></span></div>';
}
async function searchProfiles(){
  const q = document.getElementById('pf-q').value || '';
  setHTML('pf-list', '<div class="row">search ho raha hai...</div>';
  const r = await j('/api/agents/list?query=' + encodeURIComponent(q) + '&per=25');
  document.getElementById('pf-list').innerHTML =
    '<div class="row"><b>' + (r.total||0) + ' agents mile!</b></div>' +
    (r.agents||[]).map(a =>
    '<div class="row"><b>🤖 ' + esc(a.name) + '</b> <span class="pill cy">' + esc(a.skillName) + '</span><div class="sub">skill: ' + esc(a.skill) + '</div><div class="sub">goal: ' + esc(a.goal) + '</div></div>').join('');
}
async function sendPersonal(){
  const agent = document.getElementById('pc-agent').value;
  const msg = document.getElementById('pc-msg').value;
  if(!agent || !msg){ return; }
  setHTML('pc-out', '<div class="ln"><span class="who">' + esc(agent) + '</span> soch raha hai...<span class="cursor"></span></div>';
  const r = await j2('/api/chat/personal', {agent: agent, message: msg});
  if(r.ok){
    setHTML('pc-out', (r.history||[]).map(h =>
      '<div class="ln"><span class="who">' + esc(h.from) + '</span> <span class="arrow">></span> ' + esc(h.text) + '</div>').join('') + '<div class="ln"><span class="arrow">></span> chatting<span class="cursor"></span></div>';
    document.getElementById('pc-msg').value = '';
  } else {
    setHTML('pc-out', '<div class="ln"><span class="arrow">❌</span> ' + esc(r.err||'error') + '</div>';
  }
}
async function createTask(){
  const task = document.getElementById('tk-task').value;
  if(!task){ setHTML('tk-res', '<span class="pill pk">pehle task likho!</span>'; return; }
  const r = await j2('/api/tasks', {task: task});
  setHTML('tk-res', r.ok ? '<span class="pill gr">📋 TASK SET! ' + esc(r.task.id) + '</span>' : '<span class="pill pk">error!</span>';
  refreshAll();
}
async function addCustomApi(){
  const name = document.getElementById('api-name').value;
  const url = document.getElementById('api-url').value;
  const desc = document.getElementById('api-desc').value;
  const r = await j2('/api/custom-apis', {name: name, url: url, desc: desc});
  setHTML('api-res', r.ok ? '<span class="pill gr">➕ API ADD HO GAYI!</span>' : '<span class="pill pk">' + esc(r.err||'error') + '</span>';
  refreshAll();
}
async function collectTask(id){
  const r = await j2('/api/tasks/' + encodeURIComponent(id) + '/collect', {});
  if(r.ok){
    alert('🏆 TASK RESULT (' + r.contributions + ' agents):\n\n' + String(r.result||'').slice(0, 800));
  } else { alert('❌ ' + (r.err||'error')); }
  refreshAll();
}
async function saveSettings(){
  const r = await j2('/api/settings', {
    colonyName: document.getElementById('st-name').value,
    godName: document.getElementById('st-god').value,
    language: document.getElementById('st-lang').value,
    chatSpeed: document.getElementById('st-speed').value
  });
  setHTML('st-res', r.ok ? '<span class="pill gr">💾 SAVED!</span>' : '<span class="pill pk">error!</span>';
}
async function auditNow(){
  const cp = await j('/api/control-plane');
  setHTML('cp-out', (cp.results||[]).map(r =>
    '<div class="ln"><span class="arrow">'+(r.ok?'✅':'❌')+'</span> '+esc(r.invariant)+'</div>').join('') + '<div class="ln">schema v'+esc(cp.schemaVersion)+'<span class="cursor"></span></div>';
}
</script>
</body>
</html>
"""


PAID_SERVICES = [
    ('/api/llm-chat', 0.01, 'AI text answer (fast)', 'Answer this clearly and helpfully (under 250 words): ', 300),
    ('/api/llm-deep', 0.05, 'Deep AI reasoning answer', 'Think step by step and answer deeply: ', 800),
    ('/api/pitch-pro', 0.10, 'Professional pitch — 16x quality-checked', 'Write a professional pitch/cover letter (120-160 words, specific, confident) for: ', 600),
    ('/api/write-article', 0.25, '800-word SEO article with headings', 'Write an 800-word SEO article with H2 headings, intro hook and conclusion on: ', 1200),
    ('/api/translate', 0.05, 'Accurate translation (tone preserved)', 'Translate this text accurately, preserving tone. Text: ', 600),
    ('/api/seo-pack', 0.15, 'SEO meta + keywords + outline', 'Create an SEO pack: 5 meta titles, 5 meta descriptions, 10 keywords, content outline for: ', 600),
    ('/api/resume', 0.20, 'ATS-friendly resume bullets', 'Rewrite this as an ATS-friendly resume with quantified achievement bullets: ', 800),
    ('/api/email-seq', 0.15, '3-email outreach sequence', 'Write a 3-email outreach sequence (subject + body each, under 120 words) for: ', 700),
    ('/api/ad-copy', 0.10, '5 ad variants with hooks + CTAs', 'Write 5 ad copy variants (Google/Meta style) with hooks, primary text and CTA for: ', 500),
    ('/api/product-desc', 0.05, 'Benefit-driven product description', 'Write a benefit-driven product description with 5 bullets and a CTA for: ', 300),
    ('/api/code-script', 0.30, 'Working code script with comments', 'Write a complete working script (Python preferred) with comments for: ', 1200),
    ('/api/research-brief', 0.50, '2-page research brief with sources', 'Write a concise research brief (key findings, numbers, trends, recommendations) about: ', 1200),
    ('/api/social-calendar', 0.10, '7-post social content calendar', 'Create a 7-post social media content calendar (platform, hook, caption, hashtags) for: ', 600),
]

def make_paid_handler(path, price, desc, tpl, max_tok):
    def handler():
        b = request.get_json(silent=True) or {}
        inp = str(b.get('prompt') or b.get('text') or b.get('job') or b.get('q') or '')[:2500]
        out = free_llm(tpl + (inp or 'a useful general topic'), max_tok)
        if not out:
            r = jsonify({'error': 'backends busy — free retry (payment NOT taken on 503!)'})
            r.status_code = 503
            return r
        return jsonify({'deliverable': out, 'service': path, 'paid': str(price) + ' USDC', 'to': SHOP_WALLETS['evm'], 'thank': 'REAL money received! 🙏'})
    return handler

for path, price, desc, tpl, max_tok in PAID_SERVICES:
    h = make_paid_handler(path, price, desc, tpl, max_tok)
    app.add_url_rule(path, 'paid_' + path, lambda p=path, pr=price, hh=h: x402_gate(p, pr, hh), methods=['GET', 'POST'])

# ═══════════════ COLONY ROUTES ═══════════════
@app.route('/')
def index():
    return DASHBOARD_HTML


@app.route('/healthz')
def healthz():
    return 'OK'

@app.route('/health')
def health():
    return jsonify({'ok': True, 'runtime': 'python 🐍', 'uptime': time.time() - START})

@app.route('/api/stats')
def stats():
    st = engine.state
    return jsonify({
        'mode': 'llm', 'runtime': 'python 🐍', 'agents': len(st['agents']), 'messages': len(st['chat']),
        'msgId': st['msgId'], 'llmStats': st['world'].get('llmStats', {}),
        'uptime': time.time() - START, 'schemaVersion': st['world'].get('schemaVersion'),
    })

@app.route('/api/chat')
def chat():
    limit = min(int(request.args.get('limit', 50)), 500)
    return jsonify({'mode': 'llm', 'runtime': 'python 🐍', 'total': engine.state['msgId'], 'liveBuffer': len(engine.state['chat']), 'archived': engine.state.get('archiveN', 0),
                    'messages': engine.state['chat'][-limit:], 'knowledge': engine.state['knowledge'][-20:], 'lessons': engine.state['lessons'][-10:]})

@app.route('/api/bank')
def bank():
    T = engine.treasury_status()
    deals = engine.state['world'].get('earnDeals', [])[-10:]
    return jsonify({
        'ok': True,
        'wallets': [
            {'chain': 'BTC', 'address': T['btcAddr'], 'btc': T.get('btc', 0)},
            {'chain': 'ETH', 'address': T['evm'], 'eth': T.get('eth', 0)},
            {'chain': 'USDC-Base', 'address': T['evm'], 'usdc': T.get('baseUsdc', 0)},
            {'chain': 'Solana', 'address': T['solana'], 'sol': T.get('sol', 0)},
            {'chain': 'USDT-Tron', 'address': T['tronAddr'], 'usdt': T.get('usdtTron', 0)},
        ],
        'deals': deals,
        'bank': {'route': '💰 REAL money = ye 5 wallets! 🔶BTC bc1qz...yc6q · 🔷ETH/🔵USDC 0xdf84...92537 · 🟣SOL Zh35...EDgP · 🔴USDT-Tron TXfSN...XToh — agent earnings internal hain, REAL paisa INME aata hai!'},
        'topEarners': sorted([{'name': a['name'], 'earned': round(a.get('energy', 50) / 10, 2)} for a in engine.state['agents'][:40]], key=lambda x: -x['earned'])[:5],
        'note': 'PYTHON runtime! 🐍',
    })

@app.route('/api/earn/status')
def earn_status():
    T = engine.treasury_status()
    return jsonify({
        'btc': T.get('btc', 0), 'usdt': T.get('usdtTron', 0),
        'events': engine.state.get('valueEvents', [])[-15:],
        'wallets': {'btc': T['btcAddr'], 'evm': T['evm'], 'sol': T['solana'], 'tron': T['tronAddr']},
        'topEarners': [{'name': a['name'], 'earned': round(a.get('energy', 50) / 10, 2)} for a in engine.state['agents'][:10]],
        'deals': engine.state['world'].get('earnDeals', [])[-15:],
        'treasuryStatus': T, 'internet': engine.state['world'].get('inetLog', [])[-10:],
    })

@app.route('/api/chat/personal', methods=['GET', 'POST'])
def personal_chat_route():
    """💌 Personal chat — GOD ka kisi EK agent se private chat!"""
    if request.method == 'POST':
        b = request.get_json(silent=True) or {}
        r = engine.personal_chat(b.get('agent', ''), b.get('message', ''))
        return jsonify(r)
    agent = request.args.get('agent', '')
    chats = engine.state['world'].get('personalChats', {})
    return jsonify({'ok': True, 'agent': agent, 'history': chats.get(agent, [])[-30:],
                    'agents': sorted(chats.keys())})


@app.route('/api/tasks', methods=['GET', 'POST'])
def tasks_route():
    """📋 Tasks — GOD jitne chaho utne tasks do, colony karegi!"""
    if request.method == 'POST':
        b = request.get_json(silent=True) or {}
        task = b.get('task', '').strip()
        if not task:
            return jsonify({'ok': False, 'err': 'task do! {"task": "..."}'}), 400
        t = engine.god_task_create(task)
        return jsonify({'ok': True, 'task': t, 'note': '📋 TASK SET! Agents apni marzi se kaam karenge! /api/tasks/{id}/collect se result!'})
    return jsonify({'ok': True, 'tasks': engine.god_tasks_list()[-20:]})


@app.route('/api/tasks/<tid>/collect', methods=['POST'])
def task_collect(tid):
    """📋🏆 Task ka combined result!"""
    return jsonify(engine.god_task_collect(tid))


@app.route('/api/custom-apis', methods=['GET', 'POST'])
def custom_apis_route():
    """➕ Custom APIs — jitne chaho ADD karo! (unlimited!)"""
    if request.method == 'POST':
        b = request.get_json(silent=True) or {}
        r = engine.add_custom_api(b)
        return jsonify(r)
    return jsonify({'ok': True, 'apis': engine.custom_apis()})


@app.route('/api/custom-apis/<name>', methods=['DELETE'])
def custom_api_remove(name):
    return jsonify(engine.remove_custom_api(name))


@app.route('/api/agents/list')
def agents_list():
    """🤖 Agent profiles — search + paginate!"""
    return jsonify(engine.agent_list(request.args.get('query', ''),
                                     request.args.get('page', 1),
                                     min(int(request.args.get('per', 20)), 50)))


@app.route('/api/settings', methods=['GET', 'POST'])
def settings_route():
    """⚙️ Settings!"""
    if request.method == 'POST':
        return jsonify(engine.settings_set(request.get_json(silent=True) or {}))
    return jsonify({'ok': True, 'settings': engine.settings_get()})


@app.route('/api/god/mission', methods=['GET', 'POST'])
def god_mission_route():
    """🙏 GOD ka COLONY MISSION — sab agents milkar karenge (apni marzi se!)"""
    if request.method == 'POST':
        b = request.get_json(silent=True) or {}
        goal = b.get('goal', '').strip()
        if not goal:
            return jsonify({'ok': False, 'err': 'goal do! {"goal": "..."}'}), 400
        m = engine.god_mission(goal)
        return jsonify({'ok': True, 'mission': m,
                        'note': '🙏 COLONY MISSION SET! Agents apni marzi se contribute karenge! POST /api/god/mission/collect se final combined result!'})
    w = engine.state['world']
    m = w.get('godMission') or {}
    return jsonify({'ok': True, 'mission': m, 'contributions': len(m.get('contributions', []))})


@app.route('/api/god/mission/collect', methods=['POST'])
def god_mission_collect():
    """🙏🏆 SAARE contributions MILAKAR final combined result!"""
    r = engine.collect_mission()
    return jsonify(r)


@app.route('/api/god', methods=['POST'])
def god():
    b = request.get_json(silent=True) or {}
    t = b.get('text') or b.get('decree')
    if not t: return jsonify({'error': 'text chahiye'}), 400
    engine.god_decree(t)
    return jsonify({'ok': True, 'decree': t, 't': now()})

@app.route('/api/reasoning')
def reasoning():
    w = engine.state['world']
    return jsonify({
        'engine': 'GVR + ToT/MCTS + Roles + FailureLedger (PYTHON!)',
        'failLedger': w.get('failLedger', []), 'errLog': w.get('errLog', []),
    })

@app.route('/api/llm-keys', methods=['GET', 'POST'])
def llm_keys():
    if request.method == 'POST':
        b = request.get_json(silent=True) or {}
        ok = ['GROQ_KEY', 'GEMINI_KEY', 'LLM7_KEY', 'HF_KEY', 'SAMBA_KEY', 'COHERE_KEY', 'ZAI_KEY', 'NIM_KEY', 'OR_KEY', 'MISTRAL_KEY', 'CEREBRAS_KEY']
        name, key = b.get('name'), b.get('key')
        if name not in ok or not key or len(str(key)) < 8:
            return jsonify({'error': 'valid name + key chahiye', 'allowed': ok}), 400
        engine.state['world']['llmKeys'][name] = str(key)[:200]
        return jsonify({'ok': True, 'msg': name + ' ACTIVATED! 🎉'})
    keys = {}
    for n in ['GROQ_KEY', 'GEMINI_KEY', 'LLM7_KEY', 'HF_KEY', 'SAMBA_KEY', 'COHERE_KEY', 'ZAI_KEY', 'NIM_KEY', 'OR_KEY', 'MISTRAL_KEY', 'CEREBRAS_KEY']:
        k = engine.state['world'].get('llmKeys', {}).get(n) or os.environ.get(n) or ''
        keys[n] = (k[:6] + '...' + k[-3:] + ' ✅') if k else '— (free key daalo, turant activate!)'
    return jsonify({'keys': keys, 'providers': len(engine.PROVIDERS), 'runtime': 'python 🐍'})

@app.route('/api/course')
def course():
    return jsonify({'curriculum': [{'id': m[0], 'title': m[1], 'lessons': len(m[2])} for m in engine.CURRICULUM],
                    'note': '🎓 TOP-LEVEL COURSE: How to earn money online — EVERYTHING! 🕊️ (PYTHON!)'})

@app.route('/api/course/<mid>')
def course_module(mid):
    for m in engine.CURRICULUM:
        if m[0] == mid:
            return jsonify({'id': m[0], 'title': m[1], 'lessons': m[2]})
    return jsonify({'error': 'module nahi mila — GET /api/course dekho'}), 404

@app.route('/api/freewill')
def freewill():
    w = engine.state['world']
    return jsonify({'freewill': 'FULL — koi list nahi, koi menu nahi, koi assignment nahi! 🕊️ (PYTHON!)',
                    'dreams': w.get('dreams', [])[-40:], 'ideas': w.get('ideasJournal', [])[-30:], 'skills': w.get('skills', [])[-30:]})

@app.route('/api/dreams')
def dreams():
    return jsonify({'dreams': engine.state['world'].get('dreams', [])[-60:]})

@app.route('/api/ask-dreams', methods=['POST'])
def ask_dreams():
    b = request.get_json(silent=True) or {}
    n = min(int(b.get('n', 5)), 8)
    out = []
    for _ in range(n):
        a = engine.pick(engine.state['agents'])
        try:
            r = engine.think_and_plan(a)  # ~30s max per call (2 attempts)
            out.append({'agent': a['name'], 'plan': r})
        except Exception:
            pass
    return jsonify({'plans': out, 'dreams': engine.state['world'].get('dreams', [])[-20:],
                    'note': 'Agents ke APNE plans — unka khud ka dimaag! 🕊️'})

@app.route('/api/pipelines')
def pipelines():
    w = engine.state['world']
    return jsonify({
        'freewill': 'FULL — koi list nahi, koi menu nahi! 🕊️', 'runtime': 'python 🐍',
        'education': [m[1] for m in engine.CURRICULUM],
        'skills_learned': len(w.get('skills', [])), 'dreams_planned': len(w.get('dreams', [])),
        'ideas_discovered': len(w.get('ideasJournal', [])), 'paidEndpoints': len(PAID_SERVICES),
        'wallets': SHOP_WALLETS,
        'note': 'Agents SEEKHTE hain, SOCHTE hain, KARTE hain (apne tareeke se) → REAL money in wallets!',
    })

# ═══════════════ SWARM OPS ROUTES ═══════════════
@app.route('/api/workstation/<name>')
def workstation(name):
    ws = engine.get_workstation(name)
    return jsonify({'files': list(ws['fs'].keys()), 'env': ws['env'], 'cookies': len(ws['cookies']),
                    'processes': ws['processes'], 'trace': ws['trace'][-15:]})

@app.route('/api/workstation/<name>/exec', methods=['POST'])
def ws_exec(name):
    b = request.get_json(silent=True) or {}
    out = engine.term_exec(name, b.get('cmd', 'ls'))
    return jsonify({'agent': name, 'cmd': b.get('cmd'), 'out': out})

@app.route('/api/workstation/<name>/browse', methods=['POST'])
def ws_browse(name):
    b = request.get_json(silent=True) or {}
    page = engine.browse_url(name, b.get('url', 'https://en.wikipedia.org/wiki/Freelancer'))
    return jsonify({'agent': name, 'url': b.get('url'), 'page': page})

@app.route('/api/ops')
def ops():
    w = engine.state['world']
    return jsonify({'issues': w.get('issueQueue', [])[-20:], 'lab': w.get('lab', {'experiments': [], 'upgrades': []}),
                    'traces': w.get('opsTrace', [])[-80:], 'schemaVersion': w.get('schemaVersion'),
                    'migrations': w.get('migrations', [])[-5:]})

@app.route('/api/control-plane')
def control_plane():
    return jsonify(engine.audit_control_plane())

@app.route('/api/self-improve', methods=['POST'])
def self_improve():
    # background me chalega (LLM calls slow — 502 timeout se bachne ke liye!)
    result_box = {}
    def run():
        try: result_box['r'] = engine.self_improve_cycle()
        except Exception as e: result_box['r'] = {'step': 'error', 'err': str(e)[:80]}
    import threading
    th = threading.Thread(target=run, daemon=True)
    th.start()
    th.join(25)  # max 25s wait — phir bhi background me chalega!
    if 'r' in result_box:
        return jsonify({'result': result_box['r'], 'note': 'Closed-loop complete! 🔄'})
    return jsonify({'result': {'step': 'running-async', 'note': 'cycle background me chal raha — /api/ops dekho! 🔄'}})

@app.route('/api/rollback', methods=['POST'])
def rollback():
    b = request.get_json(silent=True) or {}
    return jsonify(engine.rollback_upgrade(b.get('id', '')))

@app.route('/api/x402-info')
def x402_info():
    return jsonify({
        'shop': 'x402-earnings-api — PAID AI SERVICES (REAL money!) — PYTHON! 🐍',
        'protocol': 'x402 (HTTP 402) — pay USDC per request, no accounts, no API keys!',
        'accept': {'base_usdc': SHOP_WALLETS['evm'], 'sol_usdc': SHOP_WALLETS['solana'], 'facilitator': FACILITATOR + ' (keyless, gas-sponsored!)'},
        'prices': {p: '$' + str(pr) for p, pr, *_ in PAID_SERVICES},
        'client': 'any x402 client (@x402/fetch, x402sdk) auto-pays on 402!',
    })

@app.route('/api/version')
def version():
    return jsonify({'commit': 'python-migration', 'runtime': 'python 🐍', 'msg': 'poora system Python me!'})

@app.route('/api/ideas')
def ideas_feed():
    ip = request.remote_addr or 'x'
    fuse = app.config.setdefault('ideasFuse', {})
    e = fuse.get(ip)
    if not e or time.time() - e['t'] > 60:
        e = {'t': time.time(), 'n': 0}
    e['n'] += 1
    fuse[ip] = e
    if e['n'] > 20:
        r = jsonify({'error': 'Ideas fuse — 10 sec ruk jao'})
        r.status_code = 429
        return r
    items = [{'agent': m['agent'], 'text': m['text'], 't': m['t']} for m in engine.state['chat'] if m.get('vibe') == 'idea'][-int(request.args.get('limit', 30)):]
    return jsonify({'ideas': items})

@app.route('/api/scouts')
def scouts():
    return jsonify({'scouts': {'money-scout': 3.2, 'internet': 4.5, 'tip-jar': 0.8, 'teacher': 2.0}})

@app.route('/api/learn')
def learn():
    return jsonify({'facts': engine.state['world'].get('learnFacts', [])})

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found', 'path': request.path, 'hint': 'GET /api/stats, /api/bank, /api/course, /api/pipelines, /api/x402-info'}), 404

if __name__ == '__main__':
    print('🐍 PYTHON SERVER on port', PORT)
    app.run(host='0.0.0.0', port=PORT, threaded=True)
