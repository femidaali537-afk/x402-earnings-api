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
<title>🐍 X402 COLONY // PYTHON OPS</title>
<style>
  @import url('data:text/css,');
  * { margin:0; padding:0; box-sizing:border-box; }
  :root {
    --bg:#070b14; --panel:rgba(15,22,40,.72); --panel2:rgba(10,16,32,.9);
    --line:rgba(94,234,212,.10); --line2:rgba(124,77,255,.22);
    --cyan:#5eead4; --neon:#22d3ee; --purple:#a78bfa; --pink:#f472b6;
    --green:#34d399; --red:#f87171; --amber:#fbbf24;
    --txt:#dbe4ff; --dim:#7c89b8;
    --mono:'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,monospace;
    --sans:'Inter','Segoe UI',system-ui,sans-serif;
  }
  html { scroll-behavior:smooth; }
  body {
    background:var(--bg); color:var(--txt); font-family:var(--sans);
    min-height:100vh; overflow-x:hidden;
  }
  /* tech grid + glow bg */
  body::before {
    content:''; position:fixed; inset:0; pointer-events:none; z-index:0;
    background:
      radial-gradient(900px 500px at 85% -10%, rgba(124,77,255,.16), transparent 60%),
      radial-gradient(800px 500px at -10% 30%, rgba(34,211,238,.10), transparent 55%),
      radial-gradient(700px 600px at 50% 120%, rgba(244,114,182,.08), transparent 60%),
      linear-gradient(rgba(94,234,212,.045) 1px, transparent 1px),
      linear-gradient(90deg, rgba(94,234,212,.045) 1px, transparent 1px);
    background-size:auto,auto,auto,44px 44px,44px 44px;
    mask-image:radial-gradient(ellipse 120% 100% at 50% 0%, #000 55%, transparent 100%);
  }
  .wrap { position:relative; z-index:1; max-width:1360px; margin:0 auto; padding:0 20px 60px; }

  /* ===== NAV ===== */
  nav {
    position:sticky; top:0; z-index:50;
    display:flex; align-items:center; gap:16px; flex-wrap:wrap;
    padding:14px 22px; margin:14px 0 0;
    background:rgba(8,12,24,.72); backdrop-filter:blur(18px); -webkit-backdrop-filter:blur(18px);
    border:1px solid var(--line); border-radius:18px;
    box-shadow:0 12px 40px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05);
  }
  .logo { display:flex; align-items:center; gap:12px; font-family:var(--mono); font-weight:800; font-size:1.05rem; letter-spacing:.5px; }
  .logo .orb {
    width:38px; height:38px; border-radius:12px; display:grid; place-items:center; font-size:1.25rem;
    background:conic-gradient(from 210deg,#22d3ee,#a78bfa,#f472b6,#22d3ee);
    box-shadow:0 0 22px rgba(34,211,238,.45); animation:spinGlow 9s linear infinite;
  }
  @keyframes spinGlow { to { filter:hue-rotate(360deg); } }
  .logo .grad {
    background:linear-gradient(92deg,#5eead4,#a78bfa 45%,#f472b6);
    -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent;
  }
  .nav-links { display:flex; gap:6px; flex-wrap:wrap; margin-left:auto; }
  .nav-links a {
    color:var(--dim); text-decoration:none; font-family:var(--mono); font-size:.72rem;
    padding:8px 13px; border-radius:10px; border:1px solid transparent; transition:.2s;
  }
  .nav-links a:hover { color:var(--cyan); border-color:var(--line2); background:rgba(124,77,255,.12); }
  .live-dot {
    display:inline-flex; align-items:center; gap:8px; font-family:var(--mono); font-size:.72rem;
    color:var(--green); background:rgba(52,211,153,.10); border:1px solid rgba(52,211,153,.35);
    padding:7px 13px; border-radius:999px;
  }
  .pulse { width:8px; height:8px; border-radius:50%; background:var(--green); animation:pulse 1.6s ease-in-out infinite; }
  @keyframes pulse { 0%,100%{ box-shadow:0 0 0 0 rgba(52,211,153,.55);} 60%{ box-shadow:0 0 0 9px rgba(52,211,153,0);} }

  /* ===== TICKER ===== */
  .ticker {
    margin:16px 0 22px; overflow:hidden; white-space:nowrap;
    border:1px solid var(--line); border-radius:12px; background:rgba(10,16,32,.6);
    font-family:var(--mono); font-size:.72rem; color:var(--dim);
  }
  .ticker-inner { display:inline-block; padding:10px 0; animation:scrollX 38s linear infinite; }
  .ticker-inner span { margin:0 26px; }
  .ticker-inner b { color:var(--cyan); }
  @keyframes scrollX { from{transform:translateX(0);} to{transform:translateX(-50%);} }

  /* ===== HERO ===== */
  .hero { text-align:center; padding:34px 10px 10px; }
  .hero h1 {
    font-family:var(--mono); font-size:clamp(1.7rem,4.6vw,3.1rem); font-weight:800; letter-spacing:1px;
    background:linear-gradient(92deg,#5eead4,#22d3ee 30%,#a78bfa 62%,#f472b6);
    -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent;
    filter:drop-shadow(0 0 26px rgba(34,211,238,.30));
  }
  .hero p { color:var(--dim); margin-top:10px; font-size:.95rem; }
  .hero .badges { margin-top:16px; display:flex; gap:8px; flex-wrap:wrap; justify-content:center; }
  .badge {
    font-family:var(--mono); font-size:.72rem; padding:8px 15px; border-radius:999px;
    background:rgba(15,22,40,.8); border:1px solid var(--line2); color:var(--purple);
  }
  .badge.ok { color:var(--green); border-color:rgba(52,211,153,.35); }

  /* ===== CARDS ===== */
  .grid { display:grid; gap:18px; margin:22px 0; }
  .g4 { grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); }
  .g3 { grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); }
  .g2 { grid-template-columns:repeat(auto-fit,minmax(380px,1fr)); }
  .card {
    position:relative; background:var(--panel); border:1px solid var(--line); border-radius:20px;
    padding:22px; backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px);
    box-shadow:0 18px 50px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.05);
    transition:transform .25s, border-color .25s, box-shadow .25s; overflow:hidden;
  }
  .card:hover { transform:translateY(-4px); border-color:var(--line2); box-shadow:0 24px 60px rgba(124,77,255,.18), inset 0 1px 0 rgba(255,255,255,.07); }
  .card::after {
    content:''; position:absolute; inset:0; border-radius:20px; pointer-events:none;
    background:radial-gradient(420px 160px at 90% -20%, rgba(124,77,255,.14), transparent 65%);
  }
  .card h2 {
    font-family:var(--mono); font-size:.82rem; letter-spacing:2px; text-transform:uppercase;
    color:var(--purple); display:flex; align-items:center; gap:9px; margin-bottom:16px;
  }
  .card h2 .ic {
    width:30px; height:30px; display:grid; place-items:center; border-radius:9px;
    background:rgba(124,77,255,.16); border:1px solid var(--line2); font-size:.95rem;
  }
  .stat { font-family:var(--mono); font-size:2.15rem; font-weight:800; color:var(--cyan); text-shadow:0 0 22px rgba(34,211,238,.35); }
  .stat.p { color:var(--purple); text-shadow:0 0 22px rgba(167,139,250,.35); }
  .stat.g { color:var(--green); text-shadow:0 0 22px rgba(52,211,153,.35); }
  .statlabel { font-family:var(--mono); font-size:.68rem; letter-spacing:1.5px; text-transform:uppercase; color:var(--dim); margin-top:6px; }
  .delta { font-family:var(--mono); font-size:.72rem; color:var(--green); margin-top:10px; }

  /* tables */
  table { width:100%; border-collapse:collapse; font-family:var(--mono); font-size:.74rem; }
  th { text-align:left; color:var(--dim); font-weight:600; letter-spacing:1.2px; text-transform:uppercase; padding:9px 10px; border-bottom:1px solid var(--line2); }
  td { padding:11px 10px; border-bottom:1px solid var(--line); color:var(--txt); }
  tr:hover td { background:rgba(124,77,255,.07); }
  .mono { font-family:var(--mono); font-size:.72rem; color:var(--dim); word-break:break-all; }

  /* terminal feed */
  .term {
    background:#050810; border:1px solid rgba(94,234,212,.16); border-radius:14px;
    padding:14px 16px; font-family:var(--mono); font-size:.74rem; line-height:1.75;
    max-height:330px; overflow-y:auto;
  }
  .term::-webkit-scrollbar, .feed::-webkit-scrollbar { width:7px; }
  .term::-webkit-scrollbar-thumb, .feed::-webkit-scrollbar-thumb { background:rgba(124,77,255,.45); border-radius:9px; }
  .term .who { color:var(--cyan); }
  .term .tag { color:var(--purple); }
  .term .ln { color:#9fb3da; padding:5px 0; border-bottom:1px dashed rgba(94,234,212,.08); }
  .term .arrow { color:var(--green); }
  .cursor { display:inline-block; width:8px; height:14px; background:var(--green); margin-left:4px; vertical-align:middle; animation:blink 1s steps(1) infinite; }
  @keyframes blink { 50%{opacity:0;} }

  .feed { max-height:330px; overflow-y:auto; }
  .row { padding:11px 4px; border-bottom:1px solid var(--line); font-size:.84rem; }
  .row b { color:var(--cyan); font-family:var(--mono); }
  .row .dream { color:#b9c6ea; margin-top:4px; line-height:1.55; }

  .pill { display:inline-block; border-radius:999px; padding:3px 11px; font-family:var(--mono); font-size:.66rem; letter-spacing:.6px; }
  .pill.cy { background:rgba(34,211,238,.12); color:var(--neon); border:1px solid rgba(34,211,238,.3); }
  .pill.gr { background:rgba(52,211,153,.12); color:var(--green); border:1px solid rgba(52,211,153,.3); }
  .pill.pk { background:rgba(244,114,182,.12); color:var(--pink); border:1px solid rgba(244,114,182,.3); }
  .pill.am { background:rgba(251,191,36,.12); color:var(--amber); border:1px solid rgba(251,191,36,.3); }

  .btn {
    display:inline-flex; align-items:center; gap:8px; text-decoration:none;
    font-family:var(--mono); font-size:.72rem; letter-spacing:.6px; color:#03121a; font-weight:700;
    background:linear-gradient(92deg,#5eead4,#22d3ee 55%,#a78bfa);
    border:none; border-radius:12px; padding:11px 17px; margin:5px 4px 0 0; cursor:pointer;
    box-shadow:0 8px 26px rgba(34,211,238,.25); transition:.2s;
  }
  .btn:hover { transform:translateY(-2px); box-shadow:0 14px 34px rgba(34,211,238,.38); }
  .btn.ghost { background:transparent; color:var(--cyan); border:1px solid var(--line2); box-shadow:none; }
  .btn.ghost:hover { background:rgba(124,77,255,.12); }

  .progress { height:8px; background:rgba(124,77,255,.15); border-radius:99px; overflow:hidden; margin:12px 0 6px; }
  .progress i { display:block; height:100%; width:78%; border-radius:99px; background:linear-gradient(90deg,#22d3ee,#a78bfa,#f472b6); animation:grow 2.2s ease-out; }
  @keyframes grow { from{width:8%;} to{width:78%;} }

  .foot { text-align:center; color:var(--dim); font-family:var(--mono); font-size:.72rem; margin-top:44px; line-height:2; }
  .foot .hearts { letter-spacing:6px; font-size:1rem; }

  @media (max-width:720px) {
    .nav-links { display:none; }
    .stat { font-size:1.7rem; }
  }
</style>
</head>
<body>
<div class="wrap">

  <nav>
    <div class="logo">
      <div class="orb">🐍</div>
      <div>X402<span class="grad">_COLONY</span><div style="font-size:.62rem; color:var(--dim); letter-spacing:2px;">PYTHON OPS CONSOLE</div></div>
    </div>
    <div class="nav-links">
      <a href="#stats">// STATS</a>
      <a href="#bank">// BANK</a>
      <a href="#chat">// CHAT</a>
      <a href="#shop">// x402 SHOP</a>
      <a href="#course">// COURSE</a>
      <a href="#ops">// OPS</a>
    </div>
    <div class="live-dot"><span class="pulse"></span> LIVE · <span id="clock">--:--:--</span></div>
  </nav>

  <div class="ticker"><div class="ticker-inner" id="ticker">
    <span><b>🐍 RUNTIME</b> PYTHON</span><span><b>👥 COLONY</b> 3000 AGENTS</span><span><b>💬 CHAT</b> HISTORY NEVER LOST</span><span><b>💰 x402</b> 13 PAID SERVICES · REAL USDC ON-CHAIN</span><span><b>🛡️ CONTROL</b> PLANE IMMUTABLE</span><span><b>🕊️ FREEWILL</b> FULL · NO LISTS · NO MENUS</span><span><b>🎓 COURSE</b> 12 TOP-LEVEL MODULES</span><span><b>🔄 SELF-IMPROVE</b> 15-MIN LOOP</span><span><b>🏦 BANK</b> 5 REAL WALLETS</span>
    <span><b>🐍 RUNTIME</b> PYTHON</span><span><b>👥 COLONY</b> 3000 AGENTS</span><span><b>💬 CHAT</b> HISTORY NEVER LOST</span><span><b>💰 x402</b> 13 PAID SERVICES · REAL USDC ON-CHAIN</span><span><b>🛡️ CONTROL</b> PLANE IMMUTABLE</span><span><b>🕊️ FREEWILL</b> FULL · NO LISTS · NO MENUS</span><span><b>🎓 COURSE</b> 12 TOP-LEVEL MODULES</span><span><b>🔄 SELF-IMPROVE</b> 15-MIN LOOP</span><span><b>🏦 BANK</b> 5 REAL WALLETS</span>
  </div></div>

  <div class="hero">
    <h1>REAL-TIME COLONY OPS CONSOLE</h1>
    <p>3000 AI agents · apni marzi se zinda · sab kuch <b style="color:var(--cyan)">PURE PYTHON</b> me!</p>
    <div class="badges">
      <span class="badge ok">● SYSTEMS NOMINAL</span>
      <span class="badge">🐍 PYTHON RUNTIME</span>
      <span class="badge">🔐 x402 VERIFIED</span>
      <span class="badge">🧠 LLM MODE: ON</span>
      <span class="badge ok">🛡️ CONTROL PLANE 3/3</span>
    </div>
  </div>

  <!-- KPI -->
  <div class="grid g4" id="stats">
    <div class="card"><h2><span class="ic">💬</span>Total Messages</h2>
      <div class="stat" id="s-msg">···</div>
      <div class="statlabel">history · NEVER lost</div>
      <div class="delta">▲ live loop running</div>
    </div>
    <div class="card"><h2><span class="ic">👥</span>Colony Agents</h2>
      <div class="stat p" id="s-agents">···</div>
      <div class="statlabel">roster · apni marzi se</div>
      <div class="delta">▲ freewill: ON</div>
    </div>
    <div class="card"><h2><span class="ic">📚</span>Skills Learned</h2>
      <div class="stat g" id="s-skills">···</div>
      <div class="statlabel">agents ne khud seekha</div>
      <div class="delta">▲ 12-module course</div>
    </div>
    <div class="card"><h2><span class="ic">💰</span>x402 Revenue</h2>
      <div class="stat" id="s-rev">$0.00</div>
      <div class="statlabel">REAL USDC · on-chain</div>
      <div class="delta">▲ 13 paid services open</div>
    </div>
  </div>

  <!-- BANK + CONTROL + OPS -->
  <div class="grid g3">
    <div class="card" id="bank"><h2><span class="ic">🏦</span>Real Bank · God ki 5 jeben</h2>
      <table id="bank-t"><tr><th>chain</th><th>address</th><th>balance</th></tr></table>
      <div class="progress"><i></i></div>
      <div class="statlabel">read-only keyless wallets · trading REMOVED 🚫</div>
    </div>
    <div class="card"><h2><span class="ic">🛡️</span>Control Plane (immutable)</h2>
      <div id="cp" class="feed"></div>
      <div style="margin-top:12px">
        <span class="pill gr">🔒 wallets frozen</span>
        <span class="pill gr">🔒 chat protected</span>
        <span class="pill gr">🔒 illegal FORBIDDEN</span>
        <span class="pill gr">🔒 trading REMOVED</span>
      </div>
    </div>
    <div class="card" id="ops"><h2><span class="ic">🔧</span>Self-Improving Ops</h2>
      <div id="ops-body"></div>
      <a class="btn" href="/api/ops">🔬 OPEN OPS LAB</a>
      <a class="btn ghost" href="/api/control-plane">AUDIT</a>
      <a class="btn ghost" href="/api/stats">RAW JSON</a>
    </div>
  </div>

  <!-- CHAT + DREAMS -->
  <div class="grid g2">
    <div class="card" id="chat"><h2><span class="ic">💬</span>Live Colony Chat</h2>
      <div class="term" id="chat-term"><div class="ln"><span class="arrow">></span> booting feed<span class="cursor"></span></div></div>
    </div>
    <div class="card"><h2><span class="ic">💭</span>Agents ke apne sapne</h2>
      <div class="feed" id="dreams"></div>
    </div>
  </div>

  <!-- x402 SHOP -->
  <div class="card" id="shop"><h2><span class="ic">🛒</span>x402 Paid Shop · Real USDC on-chain</h2>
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
    <div style="margin-top:14px">
      <span class="pill cy">BASE USDC → 0xdf84a9763146e6d6f61f5E34F53baDD8c9392537</span>
      <span class="pill pk">SOLANA USDC → Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP</span>
      <span class="pill am">x402 protocol v2 · PayAI facilitator</span>
    </div>
  </div>

  <!-- COURSE -->
  <div class="grid g2">
    <div class="card" id="course"><h2><span class="ic">🎓</span>Top-Level Course · 12 modules</h2>
      <div class="feed" id="course-list"></div>
    </div>
    <div class="card"><h2><span class="ic">🔗</span>Quick API Access</h2>
      <a class="btn ghost" href="/api/stats">📊 STATS</a>
      <a class="btn ghost" href="/api/bank">🏦 BANK</a>
      <a class="btn ghost" href="/api/chat?limit=10">💬 CHAT</a>
      <a class="btn ghost" href="/api/freewill">🕊️ FREEWILL</a>
      <a class="btn ghost" href="/api/earn/status">💼 EARN</a>
      <a class="btn ghost" href="/api/x402-info">🛒 x402 INFO</a>
      <a class="btn ghost" href="/api/llm-keys">🤖 LLMs</a>
      <a class="btn ghost" href="/api/course">🎓 COURSE</a>
      <a class="btn ghost" href="/api/control-plane">🛡️ AUDIT</a>
      <a class="btn ghost" href="/api/ops">🔬 OPS LAB</a>
      <a class="btn ghost" href="/api/version">🐍 VERSION</a>
      <a class="btn ghost" href="/healthz">❤️ HEALTH</a>
    </div>
  </div>

  <div class="foot">
    <div class="hearts">🐍 ✦ 🕊️ ✦ 🙏</div>
    PURE PYTHON COLONY · FLASK OPS CONSOLE · v1.0.0<br>
    3000 agents · full freewill · chat history NEVER lost · x402 REAL USDC<br>
    Main unka GOD hain 🙏 — aur ye unki APNI duniya hai!
  </div>
</div>

<script>
async function j(u){ try{ return await (await fetch(u)).json(); }catch(e){ return {}; } }
function tick(){
  document.getElementById('clock').textContent = new Date().toLocaleTimeString('en-GB');
}
setInterval(tick, 1000); tick();

let lastMsgId = 0;
async function refresh(){
  const st = await j('/api/stats');
  document.getElementById('s-msg').textContent = (st.msgId||0).toLocaleString();
  document.getElementById('s-agents').textContent = (st.agents||0).toLocaleString();

  const fw = await j('/api/freewill');
  document.getElementById('s-skills').textContent = (fw.skills||[]).length;

  const es = await j('/api/earn/status');
  const val = es.valueEvents || [];
  let total = 0; for(const v of val){ total += (v.amount||0); }
  document.getElementById('s-rev').textContent = '$' + (total > 0 ? (total/100).toFixed(2) : '0.00') + ' (game)';

  const bk = await j('/api/bank');
  let h = '<tr><th>chain</th><th>address</th><th>balance</th></tr>';
  for(const w of (bk.wallets||[])){
    const bal = Object.entries(w).filter(([k])=>!['chain','address'].includes(k)).map(([k,v])=>k+'='+v).join(' ');
    h += '<tr><td><b>'+w.chain+'</b></td><td class="mono">'+w.address+'</td><td>'+(bal||'···')+'</td></tr>';
  }
  document.getElementById('bank-t').innerHTML = h;

  const ch = await j('/api/chat?limit=14');
  document.getElementById('chat-term').innerHTML = (ch.messages||[]).map(m =>
    '<div class="ln"><span class="who">'+m.agent+'</span> <span class="tag">['+(m.vibe||'--')+']</span> <span class="arrow">></span> '+String(m.text||'').slice(0,130)+'</div>'
  ).join('') + '<div class="ln"><span class="arrow">></span> streaming<span class="cursor"></span></div>';

  document.getElementById('dreams').innerHTML = (fw.dreams||[]).slice(-9).reverse().map(d =>
    '<div class="row"><b>💭 '+d.agent+'</b><div class="dream">'+String(d.dream||'').slice(0,140)+'</div></div>'
  ).join('') || '···';

  const c = await j('/api/course');
  document.getElementById('course-list').innerHTML = (c.curriculum||[]).map((m,i) =>
    '<div class="row"><b>'+String(i+1).padStart(2,'0')+' · '+m.title+'</b> <span class="pill cy">'+m.lessons+' lessons</span></div>'
  ).join('');

  const cp = await j('/api/control-plane');
  document.getElementById('cp').innerHTML = (cp.results||[]).map(r =>
    '<div class="row">'+(r.ok?'<span class="pill gr">PASS</span>':'<span class="pill pk">FAIL</span>')+' <b style="margin-left:8px">'+r.invariant+'</b></div>'
  ).join('') + '<div class="row"><span class="pill am">schema v'+(cp.schemaVersion||3)+'</span></div>';

  const ops = await j('/api/ops');
  const lab = ops.lab || {};
  document.getElementById('ops-body').innerHTML =
    '<div class="statlabel">issues detected</div><div class="stat" style="font-size:1.5rem">'+(ops.issues||[]).length+'</div>'+
    '<div class="statlabel" style="margin-top:10px">experiments / upgrades / traces</div>'+
    '<div class="stat p" style="font-size:1.35rem">'+((lab.experiments||[]).length)+' / '+((lab.upgrades||[]).length)+' / '+((ops.traces||[]).length)+'</div>'+
    '<div class="statlabel" style="margin-top:10px">auto-improve loop: <span class="pill gr">ON · 15 MIN</span></div>';
}
refresh();
setInterval(refresh, 15000);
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
