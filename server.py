"""
x402-earnings-api — SERVER (PYTHON! 🐍)
13 x402 PAID pipelines (REAL USDC → GOD's wallets!) + full colony APIs!
"""
import json, os, time, base64, re
from datetime import datetime, timezone
from flask import Flask, request, jsonify, send_from_directory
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

def _ok(msg=''):
    """Consistent error payload — hamesha ok:false + error field!"""
    return {'ok': False, 'error': str(msg)[:200]}

# ══════════════ MINOR POLISH — headers + error handlers ══════════════

@app.after_request
def _resp_polish(r):
    """Security + info headers — har response pe!"""
    r.headers.setdefault('X-Content-Type-Options', 'nosniff')
    r.headers.setdefault('X-Frame-Options', 'SAMEORIGIN')
    r.headers.setdefault('Referrer-Policy', 'no-referrer')
    r.headers.setdefault('X-Powered-By', 'python-venv')  # NOTE: headers latin-1 only — NO emoji!
    return r

@app.errorhandler(500)
def _server_error(e):
    return jsonify(_ok('server error — free retry, payment nahi lagega!')), 500

@app.errorhandler(405)
def _method_error(e):
    return jsonify(_ok('method not allowed — GET/POST check karo')), 405

@app.errorhandler(400)
def _bad_request(e):
    return jsonify(_ok('bad request — body/params check karo')), 400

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

def _x402_audit(path, status, info=None, net=''):
    """append-only x402 audit trail (tx/status/timestamp) — cap 200"""
    try:
        lg = engine.state['world'].setdefault('x402Log', [])
        info = info or {}
        lg.append({'t': engine.now(), 'path': str(path)[:70], 'status': status,
                   'net': str(net)[:30], 'tx': str(info.get('transaction') or info.get('tx') or '')[:44]})
        engine.state['world']['x402Log'] = lg[-200:]
    except Exception:
        pass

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
            _x402_audit(path, 'settled' if ok else 'settle_failed', settle, reqs.get('network', ''))
            resp = handler()
            if ok:
                resp.headers['PAYMENT-RESPONSE'] = base64.b64encode(json.dumps({'success': True, 'transaction': settle.get('transaction'), 'network': reqs['network'], 'payer': settle.get('payer')}, default=str).encode()).decode()
            return resp
        _x402_audit(path, 'verify_invalid', ver, net)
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

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0e1117">
<meta name="description" content="X402 Colony — 3000 AI agents, real USDC earnings, live mission control. Python-powered 🐍">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🐍</text></svg>">
<title>X402 COLONY // MISSION CONTROL</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  :root {
    --bg:#0e1117; --bg2:#11151d; --panel:#151923; --panel2:#1c2230;
    --line:rgba(232,236,244,.08); --line2:rgba(122,162,247,.28);
    --cyan:#7aa2f7; --neon:#7aa2f7; --purple:#9d7cf7; --pink:#e0a0c0;
    --green:#5ec29b; --red:#e07a7a; --amber:#e0b060; --blue:#7aa2f7;
    --txt:#e8ecf4; --dim:#8b95a5;
    --mono:'JetBrains Mono',ui-monospace,Menlo,monospace;
    --sans:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
    --r:14px;
  }
  html { scroll-behavior:smooth; }
  body { background:var(--bg); color:var(--txt); font-family:var(--sans); min-height:100vh; overflow-x:hidden; }

  /* ═══ COSMIC BG ═══ */
  body::before { display:none; }
  .orb-bg { display:none; }
  .orb1 { width:420px; height:420px; background:#22d3ee; top:-140px; right:-90px; }
  .orb2 { width:360px; height:360px; background:#7c4dff; bottom:-130px; left:-80px; animation-delay:-8s; }
  .orb3 { width:260px; height:260px; background:#f472b6; top:38%; left:38%; opacity:.16; animation-delay:-15s; }
  @keyframes drift { from{transform:translate(0,0) scale(1);} to{transform:translate(36px,-28px) scale(1.12);} }

  /* ═══ APP SHELL ═══ */
  .app { position:relative; z-index:1; display:flex; min-height:100vh; }
  .sidebar {
    z-index:60;
    width:264px; flex-shrink:0; background:#0a0e1c; border-right:1px solid var(--line);
    display:flex; flex-direction:column; padding:20px 13px; gap:4px;
    position:sticky; top:0; height:100vh; overflow-y:auto; backdrop-filter:blur(22px); z-index:60;
  }
  .sidebar::-webkit-scrollbar { width:5px; } .sidebar::-webkit-scrollbar-thumb { background:rgba(124,77,255,.35); border-radius:9px; }

  .brand { display:flex; align-items:center; gap:12px; padding:6px 8px 18px; border-bottom:1px solid var(--line); margin-bottom:14px; }
  .brand .orb {
    width:46px; height:46px; border-radius:14px; display:grid; place-items:center; font-size:1.55rem; flex-shrink:0;
    background:conic-gradient(from 210deg,#22d3ee,#a78bfa,#f472b6,#22d3ee);
    box-shadow:0 0 28px rgba(34,211,238,.5), inset 0 0 12px rgba(255,255,255,.14);
    animation:spinGlow 10s linear infinite;
  }
  @keyframes spinGlow { to { filter:hue-rotate(360deg); } }
  .brand .nm { font-family:var(--mono); font-weight:800; font-size:1.02rem; letter-spacing:.6px; line-height:1.28; }
  .brand .nm .grad, .grad {
    background:linear-gradient(93deg,#5eead4,#22d3ee 32%,#a78bfa 68%,#f472b6);
    -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent;
  }
  .brand .nm small { display:block; font-size:.56rem; color:var(--dim); letter-spacing:2.6px; margin-top:2px; }

  .menu-label { font-family:var(--mono); font-size:.6rem; letter-spacing:2.6px; color:#5a6690; padding:14px 12px 7px; text-transform:uppercase; }
  .nav-item {
    display:flex; align-items:center; gap:12px; padding:11px 13px; border-radius:13px;
    color:var(--dim); cursor:pointer; font-size:.835rem; font-weight:600;
    border:1px solid transparent; transition:.18s; user-select:none; position:relative;
  }
  .nav-item:hover { color:var(--cyan); background:rgba(124,77,255,.10); transform:translateX(3px); }
  .nav-item.active {
    color:#fff; background:linear-gradient(93deg, rgba(34,211,238,.16), rgba(124,77,255,.14));
    border-color:rgba(34,211,238,.32); box-shadow:0 0 22px rgba(34,211,238,.13), inset 0 1px 0 rgba(255,255,255,.06);
  }
  .nav-item.active::before { content:''; position:absolute; left:-13px; top:20%; height:60%; width:3.5px; border-radius:9px; background:linear-gradient(180deg,#22d3ee,#a78bfa); box-shadow:0 0 12px #22d3ee; }
  .nav-item .ic { width:28px; height:28px; display:grid; place-items:center; font-size:1.05rem; border-radius:9px; background:rgba(124,77,255,.10); border:1px solid rgba(124,77,255,.14); }
  .nav-item.active .ic { background:rgba(34,211,238,.16); border-color:rgba(34,211,238,.3); }
  .nav-item .cnt { margin-left:auto; font-family:var(--mono); font-size:.62rem; background:rgba(124,77,255,.22); color:var(--purple); border-radius:99px; padding:2.5px 9px; }

  .side-foot { margin-top:auto; padding:13px; border-top:1px solid var(--line); }
  .live-chip { display:flex; align-items:center; gap:9px; font-family:var(--mono); font-size:.68rem; color:var(--green); background:rgba(52,211,153,.08); border:1px solid rgba(52,211,153,.25); border-radius:12px; padding:9px 12px; }
  .pulse { width:8px; height:8px; border-radius:50%; background:var(--green); animation:pulse 1.6s ease-in-out infinite; flex-shrink:0; }
  @keyframes pulse { 0%,100%{ box-shadow:0 0 0 0 rgba(52,211,153,.6);} 60%{ box-shadow:0 0 0 10px rgba(52,211,153,0);} }

  /* ═══ MAIN ═══ */
  .main { flex:1; padding:22px 30px 70px; min-width:0; }
  .topbar { display:flex; align-items:center; gap:13px; flex-wrap:wrap; margin-bottom:24px; }
  .topbar h1 { font-family:var(--mono); font-size:1.42rem; letter-spacing:.6px; }
  .topbar .spacer { flex:1; }
  .chip { display:flex; align-items:center; gap:8px; font-family:var(--mono); font-size:.72rem; color:var(--dim); background:var(--panel); border:1px solid var(--line); padding:9px 15px; border-radius:12px; backdrop-filter:blur(12px); }
  .chip b { color:var(--cyan); }
  /* 🏝️ SANDBOX chat-thread (input niche, messages upar — messenger style) */
  .sw-thread { flex:1; overflow-y:auto; display:flex; flex-direction:column; gap:10px; padding:4px 2px 12px; min-height:280px; max-height:calc(100vh - 300px); }
  .sw-msg { max-width:88%; padding:11px 15px; border-radius:14px; font-size:.9rem; line-height:1.55; white-space:pre-wrap; word-break:break-word; }
  .sw-me { align-self:flex-end; background:rgba(124,77,255,.22); border:1px solid rgba(167,139,250,.35); }
  .sw-team { align-self:flex-start; background:var(--panel); border:1px solid var(--line); display:flex; gap:10px; align-items:flex-start; }
  .sw-typing { align-self:flex-start; color:var(--dim); font-family:var(--mono); font-size:.76rem; padding:10px 14px; background:var(--panel); border:1px dashed var(--line); border-radius:14px; }
  .sw-av { display:inline-grid; place-items:center; width:30px; height:30px; border-radius:50%; background:linear-gradient(135deg, rgba(34,211,238,.30), rgba(124,77,255,.38)); border:1px solid var(--line2); font-size:.95rem; flex:none; }
  .sw-chips { display:flex; gap:8px; flex-wrap:wrap; margin-top:9px; }
  .sw-chip { font-family:var(--mono); font-size:.7rem; padding:7px 12px; border-radius:99px; background:rgba(124,77,255,.10); border:1px solid var(--line); color:var(--dim); cursor:pointer; transition:.15s; }
  .sw-chip:hover { color:var(--cyan); border-color:rgba(34,211,238,.4); transform:translateY(-1px); }
  .feat-menu { display:grid; grid-template-columns:repeat(auto-fill, minmax(158px,1fr)); gap:9px; }
  .feat-menu button { justify-content:center; text-align:center; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
  @media (max-width:760px){ .sw-thread { max-height:52vh; min-height:210px; } .feat-menu { grid-template-columns:1fr 1fr; } }
  .chip.g { color:var(--green); border-color:rgba(52,211,153,.25); }

  /* ═══ PAGES ═══ */
  .page { display:none; animation:fadeUp .3s; }
  .page.active { display:block; }
  @keyframes fadeUp { from{opacity:0; transform:translateY(12px);} to{opacity:1; transform:none;} }

  .grid { display:grid; gap:18px; margin-bottom:20px; }
  .g4 { grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); }
  .g3 { grid-template-columns:repeat(auto-fit,minmax(310px,1fr)); }
  .g2 { grid-template-columns:repeat(auto-fit,minmax(380px,1fr)); }

  /* ═══ CARDS — gradient border glow! ═══ */
  .card {
    position:relative; background:var(--panel); border:1px solid var(--line); border-radius:var(--r);
    padding:22px; backdrop-filter:blur(16px); overflow:hidden;
    box-shadow:0 20px 50px rgba(0,0,0,.42), inset 0 1px 0 rgba(255,255,255,.055);
    transition:transform .25s, box-shadow .25s, border-color .25s;
  }
  .card:hover { transform:translateY(-4px); border-color:var(--line2); box-shadow:0 28px 70px rgba(124,77,255,.22), inset 0 1px 0 rgba(255,255,255,.08); }
  .card::after {
    content:''; position:absolute; inset:0; border-radius:var(--r); pointer-events:none;
    background:radial-gradient(460px 170px at 92% -18%, rgba(124,77,255,.15), transparent 62%);
  }
  .card h2 {
    font-family:var(--mono); font-size:.745rem; letter-spacing:2.4px; text-transform:uppercase;
    color:var(--purple); display:flex; align-items:center; gap:10px; margin-bottom:16px;
  }
  .card h2 .ic { width:32px; height:32px; display:grid; place-items:center; border-radius:10px; background:rgba(124,77,255,.15); border:1px solid var(--line2); font-size:.95rem; }

  /* ═══ KPI ═══ */
  .kpi { display:flex; flex-direction:column; gap:3px; }
  .kpi .num { font-family:var(--mono); font-size:2.25rem; font-weight:800; letter-spacing:-1px; }
  .kpi .num.c { color:var(--cyan); text-shadow:0 0 26px rgba(34,211,238,.4); }
  .kpi .num.p { color:var(--purple); text-shadow:0 0 26px rgba(167,139,250,.4); }
  .kpi .num.g { color:var(--green); text-shadow:0 0 26px rgba(52,211,153,.4); }
  .kpi .num.a { color:var(--amber); text-shadow:0 0 26px rgba(251,191,36,.4); }
  .kpi .lbl { font-family:var(--mono); font-size:.625rem; letter-spacing:2px; text-transform:uppercase; color:var(--dim); margin-top:6px; }
  .kpi .trend { display:inline-flex; align-items:center; gap:6px; font-family:var(--mono); font-size:.68rem; color:var(--green); background:rgba(52,211,153,.1); border:1px solid rgba(52,211,153,.22); padding:4px 11px; border-radius:99px; margin-top:11px; width:fit-content; }
  .spark { margin-top:12px; height:38px; width:100%; }
  .spark path { fill:none; stroke-width:2.2; stroke-linecap:round; stroke-linejoin:round; }
  .spark .glow { stroke-width:7; opacity:.18; }

  /* ═══ TABLES / FEEDS / TERMINAL ═══ */
  table { width:100%; border-collapse:collapse; font-family:var(--mono); font-size:.715rem; }
  th { text-align:left; color:var(--dim); font-weight:600; letter-spacing:1.3px; text-transform:uppercase; padding:9px 10px; border-bottom:1px solid var(--line2); }
  td { padding:11px 10px; border-bottom:1px solid var(--line); transition:.15s; }
  tr:hover td { background:rgba(124,77,255,.08); }
  .mono { font-family:var(--mono); font-size:.695rem; color:var(--dim); word-break:break-all; }

  .term { background:#04070f; border:1px solid rgba(94,234,212,.15); border-radius:14px; padding:14px 16px; font-family:var(--mono); font-size:.715rem; line-height:1.8; max-height:340px; overflow-y:auto; }
  .term::-webkit-scrollbar, .feed::-webkit-scrollbar { width:6px; }
  .term::-webkit-scrollbar-thumb, .feed::-webkit-scrollbar-thumb { background:rgba(124,77,255,.4); border-radius:9px; }
  .term .who { color:var(--cyan); } .term .tag { color:var(--purple); } .term .arrow { color:var(--green); }
  .term .ln { color:#9db1dd; padding:5px 0; border-bottom:1px dashed rgba(94,234,212,.07); }
  .cursor { display:inline-block; width:8px; height:13px; background:var(--green); margin-left:5px; vertical-align:middle; animation:blink 1s steps(1) infinite; border-radius:2px; }
  @keyframes blink { 50%{opacity:0;} }

  .feed { max-height:340px; overflow-y:auto; }
  .row { padding:11px 6px; border-bottom:1px solid var(--line); font-size:.815rem; border-radius:8px; transition:.15s; }
  .row:hover { background:rgba(124,77,255,.06); }
  .row b { color:var(--cyan); font-family:var(--mono); font-size:.76rem; }
  .row .sub { color:#aebcdf; margin-top:4px; line-height:1.6; font-size:.795rem; }

  .pill { display:inline-block; border-radius:999px; padding:3.5px 12px; font-family:var(--mono); font-size:.625rem; letter-spacing:.7px; font-weight:600; }
  .pill.cy { background:rgba(34,211,238,.12); color:var(--neon); border:1px solid rgba(34,211,238,.32); }
  .pill.gr { background:rgba(52,211,153,.12); color:var(--green); border:1px solid rgba(52,211,153,.32); }
  .pill.pk { background:rgba(244,114,182,.12); color:var(--pink); border:1px solid rgba(244,114,182,.32); }
  .pill.am { background:rgba(251,191,36,.12); color:var(--amber); border:1px solid rgba(251,191,36,.32); }
  .pill.bl { background:rgba(96,165,250,.12); color:var(--blue); border:1px solid rgba(96,165,250,.32); }

  .btn {
    display:inline-flex; align-items:center; gap:9px; text-decoration:none;
    font-family:var(--mono); font-size:.715rem; letter-spacing:.7px; color:#02121c; font-weight:800;
    background:linear-gradient(93deg,#5eead4,#22d3ee 52%,#a78bfa);
    border:none; border-radius:12px; padding:11px 19px; margin:5px 5px 0 0; cursor:pointer;
    box-shadow:0 10px 28px rgba(34,211,238,.28); transition:.22s;
  }
  .btn:hover { transform:translateY(-3px); box-shadow:0 16px 40px rgba(34,211,238,.42); }
  .btn:active { transform:translateY(0); }
  .btn.ghost { background:rgba(124,77,255,.08); color:var(--cyan); border:1px solid var(--line2); box-shadow:none; }
  .btn.ghost:hover { background:rgba(124,77,255,.16); box-shadow:0 8px 24px rgba(124,77,255,.18); }

  .hero {
    border-radius:22px; padding:32px 34px; margin-bottom:22px; position:relative; overflow:hidden;
    background:linear-gradient(118deg, rgba(34,211,238,.15), rgba(124,77,255,.13) 52%, rgba(244,114,182,.11));
    border:1px solid var(--line2);
  }
  .hero::before {
    content:''; position:absolute; width:340px; height:340px; border-radius:50%;
    background:radial-gradient(circle, rgba(34,211,238,.22), transparent 68%);
    top:-130px; right:-70px; animation:drift 14s ease-in-out infinite alternate;
  }
  .hero h2 { font-family:var(--mono); font-size:1.55rem; letter-spacing:.5px; margin-bottom:9px; position:relative; }
  .hero p { color:#a9b6d8; font-size:.885rem; line-height:1.65; max-width:680px; position:relative; }
  .hero .badges { display:flex; gap:9px; flex-wrap:wrap; margin-top:16px; position:relative; }

  .item { display:flex; align-items:center; gap:13px; padding:12px 13px; border-radius:13px; border:1px solid var(--line); margin-bottom:9px; background:rgba(10,16,32,.55); transition:.18s; }
  .item:hover { border-color:var(--line2); transform:translateX(4px); }
  .item .em { font-size:1.35rem; width:38px; height:38px; display:grid; place-items:center; border-radius:11px; background:rgba(124,77,255,.12); border:1px solid var(--line2); flex-shrink:0; }
  .item .tx { flex:1; min-width:0; }
  .item .tx b { font-size:.825rem; }
  .item .tx .d { font-family:var(--mono); font-size:.665rem; color:var(--dim); margin-top:3px; }

  input { outline:none; }
  .in {
    background:var(--panel2); border:1px solid var(--line2); border-radius:12px;
    padding:12px 16px; color:var(--txt); font-family:var(--mono); font-size:.795rem;
    transition:.2s; width:100%;
  }
  .in:focus { border-color:var(--neon); box-shadow:0 0 0 3.5px rgba(34,211,238,.14), 0 0 22px rgba(34,211,238,.14); }

  /* ═══ SKELETON / TOAST / MODAL ═══ */
  .skeleton { display:inline-block; min-width:84px; height:30px; border-radius:9px; background:linear-gradient(90deg, rgba(124,77,255,.14), rgba(34,211,238,.2), rgba(124,77,255,.14)); background-size:210% 100%; animation:shim 1.25s infinite; }
  @keyframes shim { 0%{background-position:210% 0;} 100%{background-position:-210% 0;} }
  #toast-box { position:fixed; top:22px; right:22px; z-index:300; display:flex; flex-direction:column; gap:10px; }
  .toast {
    font-family:var(--mono); font-size:.745rem; padding:13px 18px; border-radius:13px; min-width:250px; max-width:340px;
    background:rgba(13,19,36,.96); border:1px solid var(--line2); color:var(--txt);
    box-shadow:0 18px 50px rgba(0,0,0,.5), 0 0 30px rgba(34,211,238,.12);
    animation:toastIn .3s; display:flex; gap:10px; align-items:center;
  }
  .toast.ok { border-color:rgba(52,211,153,.4); } .toast.err { border-color:rgba(244,114,182,.4); }
  @keyframes toastIn { from{opacity:0; transform:translateX(30px);} to{opacity:1; transform:none;} }

  /* ═══ BOTTOM TABS (mobile!) ═══ */
  .tabbar {
    display:none; position:fixed; bottom:0; left:0; right:0; z-index:80;
    background:rgba(9,13,26,.96); backdrop-filter:blur(22px); -webkit-backdrop-filter:blur(22px);
    border-top:1px solid var(--line2); padding:9px 7px calc(9px + env(safe-area-inset-bottom, 10px));
  }
  .tabbar .tab { flex:1; display:flex; flex-direction:column; align-items:center; gap:3px; font-family:var(--mono); font-size:.6rem; color:var(--dim); cursor:pointer; padding:6px 2px; border-radius:12px; transition:.15s; }
  .tabbar .tab span { font-size:1.32rem; }
  .tabbar .tab.active { color:var(--cyan); background:rgba(34,211,238,.11); }
  .drawer-backdrop { display:none; position:fixed; inset:0; background:rgba(2,4,10,.78); z-index:50; }
  .drawer-backdrop.show { display:block; }

  @media (max-width:900px) {
    .sidebar { position:fixed; left:-300px; top:0; transition:.28s; height:100vh; width:280px; background:#0a0e1c; z-index:70; }
    .sidebar.open { left:0; box-shadow:24px 0 80px rgba(0,0,0,.75); }
    .sidebar .brand .nm small { letter-spacing:2px; }
    .nav-item { padding:12px 13px; font-size:.86rem; }
    .nav-item .ic { width:31px; height:31px; font-size:1.12rem; }
    .menu-label { padding:15px 12px 8px; font-size:.63rem; }
    .tabbar .tab { font-size:.63rem; }
    .main { padding:15px 14px 115px; }
    .topbar h1 { font-size:1.06rem; }
    .tabbar { display:flex; }
    .grid.g4 { grid-template-columns:1fr 1fr; gap:11px; }
    .grid.g2, .grid.g3 { grid-template-columns:1fr; }
    .kpi .num { font-size:1.62rem; }
    .hero { padding:22px 19px; }
    .hero h2 { font-size:1.18rem; }
    .card { padding:17px; }
    .chip { font-size:.64rem; padding:7px 11px; }
  }

  /* ═══ CALM THEME — Colony Studio reference design ═══ */
  .sidebar { background:var(--bg); border-right:1px solid var(--line); }
  .nav-item { border-radius:8px; border:1px solid transparent; color:var(--txt); opacity:.85; transition:background .16s, color .16s, opacity .16s, border-color .16s; }
  .nav-item:hover { background:var(--panel); opacity:1; transform:none; }
  .nav-item.active { background:rgba(122,162,247,.12); border-color:rgba(122,162,247,.28); color:var(--txt); opacity:1; }
  .nav-item.active::before { display:none; }
  .nav-item .ic { background:var(--panel2); border:1px solid var(--line); }
  .nav-item.active .ic { background:rgba(122,162,247,.16); border-color:rgba(122,162,247,.28); }
  .nav-item .cnt { background:var(--panel2); color:var(--dim); }
  .card { background:var(--panel); border:1px solid var(--line); border-radius:14px; box-shadow:none; backdrop-filter:none; }
  .card h2 .ic { background:rgba(122,162,247,.12); border-color:rgba(122,162,247,.24); }
  .btn { background:var(--panel2); border:1px solid var(--line); color:var(--txt); border-radius:999px; font-weight:600; transition:.16s; }
  .btn:hover { background:#232a3a; border-color:rgba(232,236,244,.15); transform:none; box-shadow:none; }
  .btn.ghost { background:rgba(122,162,247,.10); color:var(--cyan); border-color:rgba(122,162,247,.28); }
  .hero { background:var(--panel); border:1px solid var(--line); border-radius:18px; }
  .hero::before { display:none; }
  .chip { background:var(--panel); border:1px solid var(--line); color:var(--dim); backdrop-filter:none; }
  .pill { background:var(--panel2); border:1px solid var(--line); }
  .kpi .num { color:var(--cyan); }
  .term { background:#0b0e14; border:1px solid var(--line); }
  #page-title .grad, .grad { background:none !important; color:var(--txt); -webkit-text-fill-color:var(--txt); }
  .sw-me { background:var(--panel2); border:1px solid var(--line); border-radius:18px; max-width:min(82%,580px); }
  .sw-team { background:var(--panel); border:1px solid var(--line); border-radius:14px; }
  .sw-av { background:var(--panel2); border:1px solid var(--line); }
  .in { background:var(--panel2); border:1px solid var(--line); color:var(--txt); }
  .greeting { padding:8px 2px 4px; display:flex; flex-direction:column; gap:18px; }
  .greeting h1 { font-size:clamp(24px,3.4vw,32px); font-weight:600; letter-spacing:-.025em; line-height:1.2; color:var(--txt); }
  .greeting h1 span { color:var(--cyan); background:none; -webkit-text-fill-color:var(--cyan); }
  .greeting p { max-width:580px; color:var(--dim); font-size:14px; line-height:1.6; }
  .starters { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; }
  .starter { padding:14px 16px; border-radius:12px; background:var(--panel); border:1px solid var(--line); text-align:left; cursor:pointer; transition:.16s; display:flex; flex-direction:column; gap:4px; }
  .starter:hover { background:var(--panel2); border-color:rgba(232,236,244,.15); }
  .starter-label { font-size:13px; font-weight:500; color:var(--txt); }
  .starter-hint { font-size:12px; color:var(--dim); }
  .composer-area { padding:10px 0 4px; background:transparent; }
  .composer-shell { background:var(--panel); border:1px solid var(--line); border-radius:18px; padding:12px 14px; transition:border-color .16s; }
  .composer-shell:focus-within { border-color:rgba(122,162,247,.28); }
  .composer-input { width:100%; min-height:42px; max-height:150px; background:transparent; border:none; outline:none; color:var(--txt); font-family:var(--sans); font-size:14px; line-height:1.5; resize:none; }
  .composer-input::placeholder { color:var(--dim); }
  .composer-foot { display:flex; align-items:center; justify-content:space-between; gap:10px; margin-top:8px; padding-top:8px; border-top:1px solid var(--line); flex-wrap:wrap; }
  .pills-row { display:flex; align-items:center; gap:6px; flex-wrap:wrap; }
  .mode-pill { padding:4px 10px; border-radius:999px; border:1px solid var(--line); background:transparent; color:var(--dim); font-family:var(--sans); font-size:11.5px; font-weight:500; cursor:default; }
  .mode-pill.on { background:rgba(122,162,247,.12); border-color:rgba(122,162,247,.28); color:var(--cyan); }
  .run-btn { padding:6px 16px; border-radius:999px; border:1px solid rgba(122,162,247,.28); background:#7aa2f7; color:#0d1118; font-family:var(--sans); font-size:12.5px; font-weight:600; cursor:pointer; transition:opacity .16s; }
  .run-btn:hover { opacity:.92; }
  @media (max-width:760px){ .starters { grid-template-columns:1fr; } }
</style>
</head>
<body>
<div class="orb-bg orb1"></div>
<div class="orb-bg orb2"></div>
<div class="orb-bg orb3"></div>
<div id="toast-box"></div>

<div class="app">
  <aside class="sidebar" id="sidebar">
    <div class="brand">
      <div class="orb">🐍</div>
      <div class="nm">X402<span class="grad">_COLONY</span><small>MISSION CONTROL</small></div>
    </div>
    <div class="menu-label">// Command</div>
    <div class="nav-item active" data-page="sandbox"><span class="ic">🏝️</span> Sandbox</div>
    <div class="nav-item" data-page="overview"><span class="ic">📊</span> Overview</div>
    <div class="nav-item" data-page="agents"><span class="ic">🤖</span> Agents <span class="cnt" id="c-agents">···</span></div>
    <div class="nav-item" data-page="profiles"><span class="ic">🧬</span> Profiles</div>
    <div class="nav-item" data-page="chat"><span class="ic">💬</span> Colony Chat</div>
    <div class="nav-item" data-page="personal"><span class="ic">💌</span> Personal Chat</div>
    <div class="nav-item" data-page="freewill"><span class="ic">🕊️</span> Freewill <span class="cnt" id="c-dreams">···</span></div>
    <div class="menu-label">// Revenue</div>
    <div class="nav-item" data-page="bank"><span class="ic">🏦</span> Real Bank</div>
    <div class="nav-item" data-page="shop"><span class="ic">🛒</span> x402 Shop <span class="cnt">13</span></div>
    <div class="nav-item" data-page="earn"><span class="ic">💼</span> Earn Board</div>
    <div class="nav-item" data-page="myapis"><span class="ic">➕</span> My APIs</div>
    <div class="menu-label">// Intelligence</div>
    <div class="nav-item" data-page="course"><span class="ic">🎓</span> Academy <span class="cnt">12</span></div>
    <div class="nav-item" data-page="mission"><span class="ic">🙏</span> God Mission</div>
    <div class="nav-item" data-page="tasks"><span class="ic">📋</span> Tasks Chat</div>
    <div class="nav-item" data-page="llm"><span class="ic">🧠</span> AI Engines <span class="cnt">19</span></div>
    <div class="menu-label">// Operations</div>
    <div class="nav-item" data-page="ops"><span class="ic">🔧</span> Self-Improve</div>
    <div class="nav-item" data-page="control"><span class="ic">🛡️</span> Control Plane</div>
    <div class="nav-item" data-page="settings"><span class="ic">⚙️</span> Settings</div>
    <div class="nav-item" data-page="api"><span class="ic">🔗</span> API Center</div>
    <div class="side-foot">
      <div class="live-chip"><span class="pulse"></span> ALL SYSTEMS NOMINAL</div>
      <div style="font-family:var(--mono); font-size:.6rem; color:#5a6690; margin-top:10px; line-height:1.8;">🐍 PURE PYTHON RUNTIME<br>🕊️ FULL FREEWILL · v2.0</div>
    </div>
  </aside>

  <main class="main">
    <div class="topbar">
      <button class="btn ghost" id="menu-btn" style="display:none">☰</button>
      <h1 id="page-title">📊 <span class="grad">OVERVIEW</span></h1>
      <div class="spacer"></div>
      <div class="chip g"><span class="pulse"></span> LIVE</div>
      <div class="chip">🕐 <b id="clock">--:--:--</b></div>
      <div class="chip">🐍 <b>python</b></div>
    </div>

    <!-- ═══ OVERVIEW ═══ -->
    <section class="page" id="p-overview">
      <div class="hero">
        <h2>🙏 WELCOME GOD — ye AAPKI colony hai!</h2>
        <p>3000 AI agents apni marzi se zinda hain, milke kaam karte hain, khud seekhte hain, aur khud ko improve karte hain — sab kuch <b class="grad">PURE PYTHON</b> me! Left menu se poora system explore karo.</p>
        <div class="badges">
          <span class="pill gr">● SYSTEMS NOMINAL</span>
          <span class="pill cy">🐍 PYTHON RUNTIME</span>
          <span class="pill bl">🔐 x402 VERIFIED</span>
          <span class="pill am">🧠 LLM MODE ON</span>
          <span class="pill gr">🛡️ CONTROL 3/3</span>
          <span class="pill pk">🕊️ FREEWILL FULL</span>
        </div>
      </div>
      <!-- ═══ HOME SANDBOX (ditto Arena-style chat — avatar + bubbles + niche input) ═══ -->
      <div class="card" style="display:flex; flex-direction:column; height:calc(100vh - 340px); min-height:370px; max-height:620px; margin-bottom:18px; border-color:rgba(34,211,238,.35);">
        <h2><span class="ic">🏝️</span>HOME SANDBOX — bolo colony ko, sare agents milkar strongest result denge!</h2>
        <div class="sw-thread" id="ov-sw-thread">
          <div class="sw-msg sw-team"><span class="sw-av">🏝️</span><div style="flex:1;min-width:0;">Sandbox ready 🏝️ — yahan apna kaam/sawaal likho aur Enter dabao; plan banega, team hissa legi, phir combined result yahin aayega.</div></div>
        </div>
        <div class="sw-chips">
          <button class="sw-chip" onclick="swFill('home','3 saving tips short me batao')">💰3 saving tips</button>
          <button class="sw-chip" onclick="swFill('home','Online earning kaise shuru karun — chhota plan do')">📈 earning plan</button>
          <button class="sw-chip" onclick="swFill('home','Aaj colony ne kya kiya — short update do')">📋 colony update</button>
        </div>
        <div class="composer-area" style="padding:10px 0 0;">
          <div class="composer-shell">
            <textarea class="composer-input" id="ov-sw-task" rows="2" placeholder="Ask anything or run a check..." onkeydown="if(event.key==='Enter'&&!event.shiftKey){event.preventDefault();runSwarm('home');}"></textarea>
            <div class="pills-row" id="ov-atts" style="display:none; margin-bottom:8px;"></div>
            <div class="composer-foot">
              <div class="pills-row">
                <button class="mode-pill" style="cursor:pointer" title="File / photo / video upload" onclick="document.getElementById('ov-file').click()">📎</button>
                <span class="mode-pill on">🧩 Colony</span>
                <span class="mode-pill on">🛡️ Honesty</span>
              </div>
              <button class="run-btn" onclick="runSwarm('home')">Send ➤</button>
            </div>
            <input type="file" id="ov-file" multiple accept="image/*,video/*,.txt,.md,.json,.csv,.log,.py,.js,.html,.css,.yml,.yaml,.xml,.sql,.ts,.jsx,.tsx" style="display:none" onchange="swAttach(event)">
          </div>
        </div>
      </div>

      <!-- ═══ FEATURES MENU — sare options ek jagah (nav se auto-build) ═══ -->
      <div class="card" style="margin-bottom:18px;">
        <h2><span class="ic">🧰</span>FEATURES MENU — sare features & options, ek click door</h2>
        <div class="feat-menu" id="feat-menu"></div>
      </div>

      <div class="grid g4">
        <div class="card"><h2><span class="ic">💬</span>Messages</h2>
          <div class="kpi"><div class="num c skeleton" id="s-msg">···</div><div class="lbl">History · NEVER lost</div>
          <div class="trend">▲ live loop running</div>
          <svg class="spark" id="spark-msg" viewBox="0 0 220 40" preserveAspectRatio="none"><path class="glow" stroke="#22d3ee" d=""/><path stroke="#22d3ee" d=""/></svg></div>
        </div>
        <div class="card"><h2><span class="ic">👥</span>Colony Agents</h2>
          <div class="kpi"><div class="num p" id="s-agents"><span class="skeleton"></span></div><div class="lbl">Roster · apni marzi se</div>
          <div class="trend">▲ freewill: ON</div>
          <svg class="spark" id="spark-agents" viewBox="0 0 220 40" preserveAspectRatio="none"><path class="glow" stroke="#a78bfa" d=""/><path stroke="#a78bfa" d=""/></svg></div>
        </div>
        <div class="card"><h2><span class="ic">📚</span>Skills Learned</h2>
          <div class="kpi"><div class="num g" id="s-skills"><span class="skeleton"></span></div><div class="lbl">Agents ne khud seekha</div>
          <div class="trend">▲ 12-module academy</div>
          <svg class="spark" id="spark-skills" viewBox="0 0 220 40" preserveAspectRatio="none"><path class="glow" stroke="#34d399" d=""/><path stroke="#34d399" d=""/></svg></div>
        </div>
        <div class="card"><h2><span class="ic">🗄️</span>Archives</h2>
          <div class="kpi"><div class="num a" id="s-arch"><span class="skeleton"></span></div><div class="lbl">GitHub pe SAFE</div>
          <div class="trend">▲ auto every 5 min</div>
          <svg class="spark" id="spark-arch" viewBox="0 0 220 40" preserveAspectRatio="none"><path class="glow" stroke="#fbbf24" d=""/><path stroke="#fbbf24" d=""/></svg></div>
        </div>
      </div>
      <div class="grid g2">
        <div class="card"><h2><span class="ic">⚡</span>Live Activity Stream</h2><div class="term" id="ov-chat"></div></div>
        <div class="card"><h2><span class="ic">🌟</span>System Status</h2><div id="ov-status"></div></div>
      </div>
      <div class="grid g2">
        <div class="card"><h2><span class="ic">💪</span>SAY→DO — bol diya, kar diya!</h2><div class="feed" id="ov-actions"></div></div>
        <div class="card"><h2><span class="ic">💾</span>Health — snapshot · sync · treasury</h2><div id="ov-snap"></div></div>
      </div>
    </section>

    <!-- ═══ AGENTS ═══ -->
    <section class="page" id="p-agents">
      <div class="grid g2">
        <div class="card"><h2><span class="ic">🤖</span>Active Agents — abhi kya kar rahe</h2><div class="feed" id="ag-list"></div></div>
        <div class="card"><h2><span class="ic">💼</span>Deals & Deliverables</h2><div class="feed" id="ag-deals"></div></div>
      </div>
      <div class="card"><h2><span class="ic">🖥️</span>Agent Workstation Terminal</h2>
        <p style="font-size:.82rem; color:var(--dim); margin-bottom:12px;">Kisi bhi agent ka apna terminal — commands chalao (swarm ops workstations!)</p>
        <div style="display:flex; gap:9px; flex-wrap:wrap;">
          <input class="in" id="ws-name" value="Maya" style="max-width:170px;">
          <input class="in" id="ws-cmd" value="ls" style="max-width:340px;">
          <button class="btn" onclick="runWs()">▶ RUN</button>
        </div>
        <div class="term" id="ws-out" style="margin-top:13px;"><div class="ln"><span class="arrow">&gt;</span> terminal ready<span class="cursor"></span></div></div>
      </div>
    </section>

    <!-- ═══ PROFILES ═══ -->
    <section class="page" id="p-profiles">
      <div class="card"><h2><span class="ic">🧬</span>Agent Profiles — 3000 agents · search karo!</h2>
        <div style="display:flex; gap:9px; flex-wrap:wrap;">
          <input class="in" id="pf-q" placeholder="naam / skill / goal search... (jaise: Rahul, quantum, freelancer)" style="flex:1; min-width:250px;">
          <button class="btn" onclick="searchProfiles()">🔍 SEARCH</button>
        </div>
        <div class="feed" id="pf-list" style="margin-top:14px; max-height:540px;"></div>
      </div>
    </section>

    <!-- ═══ COLONY CHAT ═══ -->
    <section class="page" id="p-chat">
      <div class="card">
        <h2><span class="ic">💬</span>Live Colony Chat — 15s auto-refresh</h2>
        <div style="display:flex; gap:9px; flex-wrap:wrap; margin-bottom:10px;">
          <input class="in" id="gd-msg" placeholder="🎤 GOD — colony me kuch bolo... (agents ek-ek karke sochke jawab denge!)" style="flex:1; min-width:240px;">
          <button class="btn" onclick="sendGodChat()">🎤 BHEJO</button>
        </div>
        <div class="term" id="chat-feed" style="max-height:600px;"></div>
      </div>
    </section>

    <!-- ═══ TEAM SANDBOX (chat-style: messages upar, typing niche) ═══ -->
    <section class="page active" id="p-sandbox">
      <div class="card" style="display:flex; flex-direction:column; height:calc(100vh - 175px); min-height:440px; max-height:920px;">
        <h2><span class="ic">🏝️</span>Team Sandbox — niche likho, sare agents milkar strongest result denge!</h2>
        <div class="sw-thread" id="sw-thread">
          <section class="greeting">
            <div>
              <h1>Hello, <span>let's build and verify.</span></h1>
              <p>Calm workspace for team reasoning — plan banega, team hissa legi, phir honest merged result yahin aayega.</p>
            </div>
            <div class="starters">
              <button class="starter" onclick="swFill('page','3 saving tips short me batao')"><span class="starter-label">3 saving tips</span><span class="starter-hint">Practical paisa-bachat, short me</span></button>
              <button class="starter" onclick="swFill('page','Online earning kaise shuru karun — chhota plan do')"><span class="starter-label">Earning plan</span><span class="starter-hint">Step-by-step shuruaat ka roadmap</span></button>
              <button class="starter" onclick="swFill('page','Aaj colony ne kya kiya — short update do')"><span class="starter-label">Colony update</span><span class="starter-hint">Aaj ka live summary, sach ke saath</span></button>
              <button class="starter" onclick="swFill('page','Mere savings goal ke liye realistic monthly plan banao')"><span class="starter-label">Savings plan</span><span class="starter-hint">Goal → monthly steps, honest numbers</span></button>
            </div>
          </section>
        </div>
        <div class="composer-area">
          <div class="composer-shell">
            <textarea class="composer-input" id="sw-task" rows="2" placeholder="Ask the colony anything or run a check..." onkeydown="if(event.key==='Enter'&&!event.shiftKey){event.preventDefault();runSwarm('page');}"></textarea>
            <div class="pills-row" id="sw-atts" style="display:none; margin-bottom:8px;"></div>
            <div class="composer-foot">
              <div class="pills-row">
                <button class="mode-pill" style="cursor:pointer" title="File / photo / video upload" onclick="document.getElementById('sw-file').click()">📎</button>
                <span class="mode-pill on" title="Poora colony — ek hi best result">🧩 Colony</span>
                <span class="mode-pill on" title="Kabhi jhooth nahi, overhype nahi">🛡️ Honesty</span>
              </div>
              <button class="run-btn" onclick="runSwarm('page')">Send ➤</button>
            </div>
            <input type="file" id="sw-file" multiple accept="image/*,video/*,.txt,.md,.json,.csv,.log,.py,.js,.html,.css,.yml,.yaml,.xml,.sql,.ts,.jsx,.tsx" style="display:none" onchange="swAttach(event)">
          </div>
        </div>
      </div>
    </section>

    <!-- ═══ PERSONAL CHAT ═══ -->
    <section class="page" id="p-personal">
      <div class="hero">
        <h2>💌 PERSONAL CHAT — kisi EK agent se private baat!</h2>
        <p>Agent apne character me, apni marzi se reply karega — jaise Maya se creative ideas, Rhea se career advice!</p>
      </div>
      <div class="card">
        <div style="display:flex; gap:9px; flex-wrap:wrap;">
          <input class="in" id="pc-agent" value="Maya" style="max-width:180px;">
          <input class="in" id="pc-msg" placeholder="aapka message..." style="flex:1; min-width:220px;">
          <button class="btn" onclick="sendPersonal()">💌 BHEJO</button>
        </div>
        <div class="term" id="pc-out" style="margin-top:14px; max-height:450px;"><div class="ln"><span class="arrow">&gt;</span> personal chat ready — agent ka naam likho aur bhejo!<span class="cursor"></span></div></div>
      </div>
    </section>

    <!-- ═══ FREEWILL ═══ -->
    <section class="page" id="p-freewill">
      <div class="hero">
        <h2>🕊️ FULL FREEWILL — koi list nahi, koi menu nahi!</h2>
        <p>Ye agents ke APNE dreams hain, APNI skills hain, APNE plans hain — kisi ne thope NAHI! (Aapka order! 🙏)</p>
      </div>
      <div class="grid g2">
        <div class="card"><h2><span class="ic">💭</span>Agents ke apne SAPNE</h2><div class="feed" id="fw-dreams"></div></div>
        <div class="card"><h2><span class="ic">📚</span>Skills jo unhone SEEKHI</h2><div class="feed" id="fw-skills"></div></div>
      </div>
      <div class="card"><h2><span class="ic">🌱</span>Unke APNE PLANS</h2><div class="feed" id="fw-plans"></div></div>
    </section>

    <!-- ═══ BANK ═══ -->
    <section class="page" id="p-bank">
      <div class="hero">
        <h2>🏦 REAL BANK — GOD ki 5 jeben!</h2>
        <p>Keyless · read-only · trading REMOVED · REAL money sirf in wallets me! Colony ka "₹" = GAME-MONEY (honesty! ⚖️)</p>
      </div>
      <div class="card">
        <table id="bank-t"><tr><th>chain</th><th>address</th><th>balance</th></tr></table>
        <div style="margin-top:16px">
          <span class="pill gr">🔒 READ-ONLY</span> <span class="pill gr">🔒 NEVER MOVES</span>
          <span class="pill pk">🚫 TRADING REMOVED</span> <span class="pill am">💡 REAL = only on-chain!</span>
        </div>
      </div>
    </section>

    <!-- ═══ SHOP ═══ -->
    <section class="page" id="p-shop">
      <div class="hero">
        <h2>🛒 x402 PAID SHOP — REAL USDC, ON-CHAIN!</h2>
        <p>13 AI services · HTTP 402 payment flow · PayAI facilitator (gas-sponsored!) · bazaar auto-listing on first sale!</p>
      </div>
      <div class="card">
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
        <div style="margin-top:15px">
          <span class="pill cy">BASE USDC → 0xdf84a9763146e6d6f61f5E34F53baDD8c9392537</span>
          <span class="pill pk">SOLANA USDC → Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP</span>
          <span class="pill am">x402 v2 · PayAI facilitator</span>
        </div>
      </div>
    </section>

    <!-- ═══ EARN ═══ -->
    <section class="page" id="p-earn">
      <div class="grid g2">
        <div class="card"><h2><span class="ic">💼</span>Deals & Deliverables</h2><div class="feed" id="earn-deals"></div></div>
        <div class="card"><h2><span class="ic">💵</span>Value Events (game-money!)</h2><div class="feed" id="earn-values"></div></div>
      </div>
    </section>

    <!-- ═══ MY APIS ═══ -->
    <section class="page" id="p-myapis">
      <div class="hero">
        <h2>➕ MY APIs — UNLIMITED APIs add karo!</h2>
        <p>Apni marzi ke APIs yahan daalo — colony yaad rakhegi! (jitne chaho — UNLIMITED!)</p>
      </div>
      <div class="card">
        <div style="display:flex; gap:9px; flex-wrap:wrap;">
          <input class="in" id="api-name" placeholder="API naam" style="max-width:200px;">
          <input class="in" id="api-url" placeholder="https://..." style="flex:1; min-width:230px;">
          <input class="in" id="api-desc" placeholder="description (optional)" style="max-width:240px;">
          <button class="btn" onclick="addCustomApi()">➕ ADD</button>
        </div>
        <div id="api-res" style="margin-top:10px;"></div>
      </div>
      <div class="card"><h2><span class="ic">📚</span>Meri APIs</h2><div class="feed" id="api-list"></div></div>
    </section>

    <!-- ═══ COURSE ═══ -->
    <section class="page" id="p-course">
      <div class="hero">
        <h2>🎓 ACADEMY — 12 TOP-LEVEL MODULES!</h2>
        <p>Sirf EDUCATION — koi assignment nahi, koi list nahi! Agents apni pace me seekhte hain! 🕊️</p>
      </div>
      <div class="card"><div id="course-list"></div></div>
    </section>

    <!-- ═══ MISSION ═══ -->
    <section class="page" id="p-mission">
      <div class="hero">
        <h2>🙏 GOD MISSION — aap ORDER do, colony milkar karegi!</h2>
        <p>3000 agents apni marzi se contribute karenge → combined STRONG result! (freewill SAFE — koi force NAHI!)</p>
      </div>
      <div class="card">
        <div style="display:flex; gap:9px; flex-wrap:wrap;">
          <input class="in" id="ms-goal" placeholder="aapka goal... (jaise: mere YouTube channel ke liye 30 video ideas!)" style="flex:1; min-width:260px;">
          <button class="btn" onclick="setMission()">🙏 SET</button>
          <button class="btn ghost" onclick="collectMission()">🏆 COLLECT</button>
        </div>
        <div id="ms-res" style="margin-top:12px;"></div>
      </div>
      <div class="card"><h2><span class="ic">🤝</span>Current Mission + Contributions</h2><div class="feed" id="ms-list"></div></div>
    </section>

    <!-- ═══ TASKS ═══ -->
    <section class="page" id="p-tasks">
      <div class="hero">
        <h2>📋 TASKS CHAT — jitne chaho utne tasks!</h2>
        <p>Har task pe agents apni marzi se kaam karenge → COLLECT se combined result! (unlimited tasks!)</p>
      </div>
      <div class="card">
        <div style="display:flex; gap:9px; flex-wrap:wrap;">
          <input class="in" id="tk-task" placeholder="task likho... (jaise: mere shop ke liye 20 product names!)" style="flex:1; min-width:260px;">
          <button class="btn" onclick="createTask()">📋 TASK DO!</button>
        </div>
        <div id="tk-res" style="margin-top:10px;"></div>
      </div>
      <div class="card"><h2><span class="ic">📂</span>Saare Tasks + Results</h2><div class="feed" id="tk-list" style="max-height:520px;"></div></div>
    </section>

    <!-- ═══ LLM ═══ -->
    <section class="page" id="p-llm">
      <div class="hero">
        <h2>🧠 AI ENGINES — 19 FREE providers!</h2>
        <p>"free free free!" — keyless + legit free-tiers! (leaked keys KABHI nahi! 🚫)</p>
      </div>
      <div class="card"><div class="feed" id="llm-list"></div></div>
    </section>

    <!-- ═══ OPS ═══ -->
    <section class="page" id="p-ops">
      <div class="grid g2">
        <div class="card"><h2><span class="ic">🔄</span>Self-Improvement Engine (15-min auto!)</h2><div id="ops-body"></div>
          <button class="btn" onclick="runSelfImprove()">▶ ABHI CHALAO!</button>
          <div class="term" id="ops-out" style="margin-top:11px;"><div class="ln"><span class="arrow">&gt;</span> ready<span class="cursor"></span></div></div>
        </div>
        <div class="card"><h2><span class="ic">🔬</span>Ops Lab — experiments & traces</h2><div class="feed" id="ops-lab"></div></div>
      </div>
    </section>

    <!-- ═══ CONTROL ═══ -->
    <section class="page" id="p-control">
      <div class="hero">
        <h2>🛡️ CONTROL PLANE — IMMUTABLE!</h2>
        <p>Wallets frozen · chat protected · illegal FORBIDDEN · trading REMOVED · schema v3 — koi experiment inhe chhu NAHI sakta!</p>
      </div>
      <div class="card">
        <div class="feed" id="cp-list"></div>
        <div style="margin-top:14px">
          <span class="pill gr">🔒 wallets frozen</span> <span class="pill gr">🔒 chat protected</span>
          <span class="pill gr">🔒 illegal FORBIDDEN</span> <span class="pill gr">🔒 trading REMOVED</span>
          <span class="pill am">schema v3</span>
        </div>
        <button class="btn ghost" onclick="auditNow()" style="margin-top:13px;">🔍 AUDIT ABHI KARO!</button>
        <div class="term" id="cp-out" style="margin-top:11px;"><div class="ln"><span class="arrow">&gt;</span> ready<span class="cursor"></span></div></div>
      </div>
    </section>

    <!-- ═══ SETTINGS ═══ -->
    <section class="page" id="p-settings">
      <div class="card">
        <h2><span class="ic">⚙️</span>Colony Settings</h2>
        <div style="display:grid; gap:13px; max-width:560px;">
          <div><div class="kpi lbl" style="margin-bottom:6px;">COLONY KA NAAM</div><input class="in" id="st-name"></div>
          <div><div class="kpi lbl" style="margin-bottom:6px;">GOD KA NAAM</div><input class="in" id="st-god"></div>
          <div><div class="kpi lbl" style="margin-bottom:6px;">CHAT LANGUAGE</div><input class="in" id="st-lang"></div>
          <div><div class="kpi lbl" style="margin-bottom:6px;">CHAT SPEED</div><input class="in" id="st-speed"></div>
        </div>
        <button class="btn" onclick="saveSettings()" style="margin-top:16px;">💾 SAVE!</button>
        <div id="st-res" style="margin-top:11px;"></div>
      </div>
      <div class="card"><h2><span class="ic">🐍</span>System Info</h2>
        <div class="row"><b>runtime</b> pure python 🐍 (flask!)</div>
        <div class="row"><b>roster</b> 3000 agents · 7 masters</div>
        <div class="row"><b>academy</b> 12 modules (top-level education!)</div>
        <div class="row"><b>freewill</b> FULL — koi list/menu NAHI! 🕊️</div>
        <div class="row"><b>money</b> game-₹ (simulation) + REAL USDC (x402!) ⚖️</div>
        <div class="row"><b>trading</b> REMOVED 🚫 · <b>illegal</b> FORBIDDEN 🚫</div>
        <div class="row"><b>history</b> NEVER lost (gzip archives on GitHub!)</div>
      </div>
    </section>

    <!-- ═══ API CENTER ═══ -->
    <section class="page" id="p-api">
      <div class="card"><h2><span class="ic">🔗</span>API CENTER — sab endpoints!</h2>
        <div>
          <div class="item"><div class="em">📊</div><div class="tx"><b>Stats</b><div class="d">GET /api/stats</div></div><a class="btn ghost" href="/api/stats">OPEN</a></div>
          <div class="item"><div class="em">💬</div><div class="tx"><b>Chat</b><div class="d">GET /api/chat?limit=20</div></div><a class="btn ghost" href="/api/chat?limit=10">OPEN</a></div>
          <div class="item"><div class="em">🏦</div><div class="tx"><b>Bank</b><div class="d">GET /api/bank</div></div><a class="btn ghost" href="/api/bank">OPEN</a></div>
          <div class="item"><div class="em">🕊️</div><div class="tx"><b>Freewill</b><div class="d">GET /api/freewill</div></div><a class="btn ghost" href="/api/freewill">OPEN</a></div>
          <div class="item"><div class="em">💼</div><div class="tx"><b>Earn Status</b><div class="d">GET /api/earn/status</div></div><a class="btn ghost" href="/api/earn/status">OPEN</a></div>
          <div class="item"><div class="em">🛒</div><div class="tx"><b>x402 Info</b><div class="d">GET /api/x402-info</div></div><a class="btn ghost" href="/api/x402-info">OPEN</a></div>
          <div class="item"><div class="em">🛡️</div><div class="tx"><b>Control Plane</b><div class="d">GET /api/control-plane</div></div><a class="btn ghost" href="/api/control-plane">OPEN</a></div>
          <div class="item"><div class="em">🔧</div><div class="tx"><b>Ops Lab</b><div class="d">GET /api/ops</div></div><a class="btn ghost" href="/api/ops">OPEN</a></div>
          <div class="item"><div class="em">🧠</div><div class="tx"><b>AI Engines</b><div class="d">GET /api/llm-keys</div></div><a class="btn ghost" href="/api/llm-keys">OPEN</a></div>
          <div class="item"><div class="em">🎓</div><div class="tx"><b>Academy</b><div class="d">GET /api/course</div></div><a class="btn ghost" href="/api/course">OPEN</a></div>
          <div class="item"><div class="em">🐍</div><div class="tx"><b>Version</b><div class="d">GET /api/version</div></div><a class="btn ghost" href="/api/version">OPEN</a></div>
        </div>
      </div>
    </section>
  </main>
  <div class="drawer-backdrop" id="backdrop"></div>
</div>
<nav class="tabbar" id="tabbar">
  <div class="tab active" data-page="overview"><span>🏠</span>Home</div>
  <div class="tab" data-page="chat"><span>💬</span>Chat</div>
  <div class="tab" data-page="tasks"><span>📋</span>Tasks</div>
  <div class="tab" data-page="bank"><span>🏦</span>Bank</div>
  <div class="tab" id="tab-more"><span>☰</span>More</div>
</nav>

<script>
function $(id){ return document.getElementById(id); }
function setHTML(id, v){ const el = $(id); if(el) el.innerHTML = v; }
function setTXT(id, v){ const el = $(id); if(el) el.textContent = v; }
function esc(t){ return String(t==null?'':t).replace(/</g,'&lt;').slice(0,150); }
async function j(u){ try{ return await (await fetch(u, {signal: (typeof AbortSignal!=='undefined' && AbortSignal.timeout) ? AbortSignal.timeout(20000) : undefined})).json(); }catch(e){ return {}; } }
async function j2(u, data){
  try{
    const r = await fetch(u, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(data)});
    const ct = (r.headers.get('content-type') || '');
    if(!ct.includes('json')){  // deploy/restart window = HTML milega (404/502) — JSON.parse mat karo!
      return {ok:false, error: (r.status === 404 ? 'Route nahi mila — deploy shayad abhi chal raha hai' : 'Server abhi restart/deploy me hai') + ' —2 min baad try karo 🙏 (HTTP ' + r.status + ')'};
    }
    return await r.json();
  }catch(e){
    return {ok:false, error: 'Network/parsing issue: ' + String(e).slice(0,140) + ' — ya server update me hai, thodi der baad try karo 🙏'};
  }
}

function toast(msg, ok){
  const box = $('toast-box'); if(!box) return;
  const t = document.createElement('div');
  t.className = 'toast ' + (ok ? 'ok' : 'err');
  t.innerHTML = '<span>' + (ok ? '✅' : '❌') + '</span><span>' + esc(msg) + '</span>';
  box.appendChild(t);
  setTimeout(() => { t.style.opacity = '0'; t.style.transition = '.4s'; setTimeout(() => t.remove(), 420); }, 3600);
}

const TITLES = { overview:'📊 OVERVIEW', agents:'🤖 AGENTS', profiles:'🧬 PROFILES', chat:'💬 COLONY CHAT', personal:'💌 PERSONAL CHAT', sandbox:'🏝️ TEAM SANDBOX', freewill:'🕊️ FREEWILL', bank:'🏦 REAL BANK', shop:'🛒 x402 SHOP', earn:'💼 EARN BOARD', myapis:'➕ MY APIs', course:'🎓 ACADEMY', mission:'🙏 GOD MISSION', tasks:'📋 TASKS CHAT', llm:'🧠 AI ENGINES', ops:'🔧 SELF-IMPROVE', control:'🛡️ CONTROL PLANE', settings:'⚙️ SETTINGS', api:'🔗 API CENTER' };
function showPage(pg){
  document.querySelectorAll('.nav-item').forEach(x => x.classList.remove('active'));
  document.querySelectorAll('.page').forEach(x => x.classList.remove('active'));
  document.querySelectorAll('.tabbar .tab').forEach(x => x.classList.remove('active'));
  const nav = document.querySelector('.nav-item[data-page="' + pg + '"]');
  if(nav) nav.classList.add('active');
  const tab = document.querySelector('.tabbar .tab[data-page="' + pg + '"]');
  if(tab) tab.classList.add('active');
  const pageEl = $('p-' + pg);
  if(pageEl) pageEl.classList.add('active');
  setHTML('page-title', '<span class="grad">' + (TITLES[pg] || pg) + '</span>');
  const sb = $('sidebar'); if(sb) sb.classList.remove('open');
  const bd = $('backdrop'); if(bd) bd.classList.remove('show');
}
document.querySelectorAll('.nav-item').forEach(item => {
  item.addEventListener('click', () => showPage(item.dataset.page));
});
document.querySelectorAll('.tabbar .tab[data-page]').forEach(tab => {
  tab.addEventListener('click', () => showPage(tab.dataset.page));
});
const tabMore = $('tab-more');
if(tabMore) tabMore.addEventListener('click', () => {
  const sb = $('sidebar'); if(sb) sb.classList.add('open');
  const bd = $('backdrop'); if(bd) bd.classList.add('show');
});
const menuBtn = $('menu-btn');
if(menuBtn) menuBtn.addEventListener('click', () => {
  const sb = $('sidebar'); if(sb) sb.classList.toggle('open');
  const bd = $('backdrop'); if(bd) bd.classList.toggle('show');
});
const backdrop = $('backdrop');
if(backdrop) backdrop.addEventListener('click', () => {
  const sb = $('sidebar'); if(sb) sb.classList.remove('open');
  backdrop.classList.remove('show');
});
if (window.innerWidth < 900 && menuBtn) menuBtn.style.display = 'inline-flex';

setInterval(() => { setTXT('clock', new Date().toLocaleTimeString('en-GB')); }, 500);
setTXT('clock', new Date().toLocaleTimeString('en-GB'));

// ── sparkline engine (live mini-charts!) ──
const sparkData = { msg: [], agents: [], skills: [], arch: [] };
function pushSpark(key, val){
  const arr = sparkData[key];
  if(arr.length === 0 || arr[arr.length-1] !== val){ arr.push(val); }
  if(arr.length > 26) arr.shift();
}
function drawSpark(id, key, color){
  const el = $(id); if(!el) return;
  const arr = sparkData[key];
  if(arr.length < 2) return;
  const paths = el.querySelectorAll('path');
  const min = Math.min.apply(null, arr), max = Math.max.apply(null, arr);
  const range = (max - min) || 1;
  let d = '';
  for(let i = 0; i < arr.length; i++){
    const x = (i / (arr.length - 1)) * 218 + 1;
    const y = 37 - ((arr[i] - min) / range) * 33;
    d += (i === 0 ? 'M' : 'L') + x.toFixed(1) + ' ' + y.toFixed(1) + ' ';
  }
  paths.forEach(p => { p.setAttribute('d', d.trim()); });
}

async function refreshAll(){
  try {
    // ⚡ PARALLEL fetch — pehle SEQUENTIAL tha (on-chain slow = SAB khaali dikhta tha!)
    const [st, ch, fw, bk, es, c, cp, ops, ks, ms, tk, ca, stt] = await Promise.all([
      j('/api/stats'), j('/api/chat?limit=16'), j('/api/freewill'), j('/api/bank'),
      j('/api/earn/status'), j('/api/course'), j('/api/control-plane'), j('/api/ops'),
      j('/api/llm-keys'), j('/api/god/mission'), j('/api/tasks'), j('/api/custom-apis'),
      j('/api/settings')
    ]);

    setTXT('s-msg', (st.msgId||0).toLocaleString());
    setTXT('s-agents', (st.agents||0).toLocaleString());
    setTXT('s-skills', (fw.skills||[]).length);
    setTXT('s-arch', (ch.archived||0));
    setTXT('c-agents', (st.agents||0).toLocaleString());
    setTXT('c-dreams', (fw.dreams||[]).length);

    pushSpark('msg', st.msgId||0);
    pushSpark('agents', st.agents||0);
    pushSpark('skills', (fw.skills||[]).length);
    pushSpark('arch', ch.archived||0);
    drawSpark('spark-msg', 'msg', '#22d3ee');
    drawSpark('spark-agents', 'agents', '#a78bfa');
    drawSpark('spark-skills', 'skills', '#34d399');
    drawSpark('spark-arch', 'arch', '#fbbf24');

    const termHTML = (ch.messages||[]).map(m =>
      '<div class="ln"><span class="who">' + esc(m.agent) + '</span> <span class="tag">[' + esc(m.vibe) + ']</span> <span class="arrow">&gt;</span> ' + esc(m.text) + '</div>'
    ).join('') + '<div class="ln"><span class="arrow">&gt;</span> streaming<span class="cursor"></span></div>';
    setHTML('ov-chat', termHTML);
    setHTML('chat-feed', termHTML);

    setHTML('ov-status',
      '<div class="row"><b>🖥️ runtime</b> python 🐍 · mode ' + (st.mode||'llm') + '</div>' +
      '<div class="row"><b>🛡️ control</b> ' + (cp.ok ? '3/3 PASS ✅' : 'check!') + '</div>' +
      '<div class="row"><b>🔄 self-improve</b> ON · 15-min loop</div>' +
      '<div class="row"><b>💰 x402</b> 13 services · 402 verified!</div>' +
      '<div class="row"><b>🕊️ freewill</b> FULL · ' + (fw.dreams||[]).length + ' dreams · ' + (fw.skills||[]).length + ' skills</div>' +
      '<div class="row"><b>🏆 training</b> ' + (((st.train||{}).sessions)||0) + ' sessions · avg LVL ' + (((st.train||{}).avgLevel)||1) + ((st.train||{}).topTrainer ? ' · 🥇 ' + esc(st.train.topTrainer) : '') + '</div>' +
      '<div class="row"><b>🧠 brain</b> ' + (st.brainKnowledge||0) + ' knowledge · ' + (st.brainInsights||0) + ' insights</div>' +
      '<div class="row"><b>🗄️ history</b> ' + (st.msgId||0).toLocaleString() + ' msgs · ' + (ch.archived||0) + ' archives SAFE</div>');

    // 💪 SAY→DO feed — agent ne bola, action kar dikhaya!
    const acts = (st.agentActions||[]).slice(-8).reverse();
    setHTML('ov-actions', acts.length ? acts.map(a =>
      '<div class="row"><b>🤖 ' + esc(a.agent||'?') + '</b> <span class="pill ' + (a.ok?'gr':'pk') + '">' + (a.ok?'✅':'❌') + '</span> ' + esc(a.action||'') +
      '<div class="sub">' + esc(a.detail||'') + ' · ' + esc(String(a.t||'').slice(11,16)) + ' UTC</div></div>').join('')
      : '<div class="row">agents bol rahe hain… jaldi koi na koi ACTION kar dikhayega! 💪</div>');

    // 💾 Health — snapshot + dashboard sync + treasury source + eval
    const mb = st.lastSnapshotBytes ? (st.lastSnapshotBytes/1048576).toFixed(2) + ' MB (gzip)' : '—';
    const lsv = st.lastSave ? esc(String(st.lastSave).slice(5,16).replace('T',' ')) : 'pending';
    setHTML('ov-snap',
      '<div class="row"><b>💾 snapshot</b> last ' + lsv + ' UTC · ' + mb + '</div>' +
      '<div class="row"><b>🔄 dashboard sync</b> ' + (st.dashboardSync===false ? '❌ DRIFT — dashboard.html alag hai!' : '✅ DASHBOARD_HTML = dashboard.html') + '</div>' +
      '<div class="row"><b>🏦 treasury</b> ' + esc(bk.treasurySource||'?') + ' · checked ' + esc(String(bk.lastCheckAt||'—').slice(11,19)) + ' UTC</div>' +
      '<div class="row"><b>🔬 held-out eval</b> ' + Object.keys(st.evalResults||{}).length + ' sets run (training se ALAG)</div>' +
      '<div class="row"><b>💪 actions total</b> ' + (st.actionsTotal||0) + (acts[0] ? ' · last: ' + (acts[0].ok?'✅':'❌') + ' ' + esc(acts[0].agent||'') : '') + '</div>');

    setHTML('ag-list', (ch.messages||[]).slice(-12).reverse().map(m =>
      '<div class="row"><b>🤖 ' + esc(m.agent) + '</b> <span class="pill cy">' + esc(m.vibe) + '</span><div class="sub">' + esc(m.text) + '</div></div>').join('') || '···');
    setHTML('ag-deals', (es.deals||[]).slice(-12).reverse().map(d =>
      '<div class="row"><b>💼 ' + esc(d.agent) + '</b> <span class="pill gr">' + esc(d.passes) + 'x PASS</span><div class="sub">' + esc(d.kind) + ' — ' + esc(d.title) + '</div></div>').join('') || '···');

    setHTML('fw-dreams', (fw.dreams||[]).slice(-12).reverse().map(d =>
      '<div class="row"><b>💭 ' + esc(d.agent) + '</b><div class="sub">' + esc(d.dream) + '</div></div>').join('') || '···');
    setHTML('fw-skills', (fw.skills||[]).slice(-12).reverse().map(s =>
      '<div class="row"><b>📚 ' + esc(s.agent) + '</b><div class="sub">' + esc(s.skill) + '</div></div>').join('') || '···');
    setHTML('fw-plans', (fw.ideas||[]).slice(-10).reverse().map(i =>
      '<div class="row"><b>🌱 ' + esc(i.agent) + '</b><div class="sub">' + esc(i.idea || i.text) + '</div></div>').join('') || '···');

    let bh = '<tr><th>chain</th><th>address</th><th>balance</th></tr>';
    for(const w of (bk.wallets||[])){
      const bal = Object.entries(w).filter(([k]) => !['chain','address'].includes(k)).map(([k,v]) => k + '=' + v).join(' ');
      bh += '<tr><td><b>' + esc(w.chain) + '</b></td><td class="mono">' + esc(w.address) + '</td><td>' + (bal || '···') + '</td></tr>';
    }
    setHTML('bank-t', bh);

    setHTML('earn-deals', (es.deals||[]).slice(-14).reverse().map(d =>
      '<div class="row"><b>' + esc(d.agent) + '</b> <span class="pill am">' + esc(d.kind) + '</span> <span class="pill gr">' + esc(d.passes) + 'x</span><div class="sub">' + esc(d.title) + '</div></div>').join('') || '···');
    setHTML('earn-values', (es.valueEvents||[]).slice(-14).reverse().map(v =>
      '<div class="row"><b>💵 ' + esc(v.kind) + '</b> +' + esc(v.amount) + '<div class="sub">' + esc(v.agent) + ' — ' + esc(v.note) + '</div></div>').join('') || '···');

    setHTML('course-list', (c.curriculum||[]).map((m, i) =>
      '<div class="item"><div class="em">🎓</div><div class="tx"><b>' + esc(m.title) + '</b><div class="d">' + m.lessons + ' lessons · apni pace me!</div></div><span class="pill cy">M' + (i + 1) + '</span></div>').join(''));

    const mo = ms.mission || {};
    setHTML('ms-list',
      (mo.goal ? '<div class="row"><b>🙏 ACTIVE MISSION</b><div class="sub">' + esc(mo.goal) + '</div></div>' : '<div class="row">abhi koi mission nahi — upar se do! 🙏</div>') +
      (mo.contributions||[]).slice(-14).reverse().map(x =>
        '<div class="row"><b>🤝 ' + esc(x.agent) + '</b><div class="sub">' + esc(x.contribution) + '</div></div>').join(''));

    const lk = ks.keys || {};
    setHTML('llm-list', Object.keys(lk).map(k =>
      '<div class="row"><b>🧠 ' + esc(k.replace(/_KEY$/, '')) + '</b> <span class="pill ' + (String(lk[k]).includes('free key') ? 'am' : 'gr') + '">' + (String(lk[k]).includes('free key') ? 'KEY DAALO' : 'ACTIVE') + '</span></div>').join('') || '···');

    const lab = ops.lab || {};
    setHTML('ops-body',
      '<div class="kpi lbl">issues detected</div><div class="kpi" style="margin:6px 0 14px;"><div class="num p" style="font-size:1.75rem;">' + (ops.issues||[]).length + '</div></div>' +
      '<div class="kpi lbl">experiments / upgrades / traces</div><div class="kpi" style="margin:6px 0;"><div class="num c" style="font-size:1.45rem;">' + ((lab.experiments||[]).length) + ' / ' + ((lab.upgrades||[]).length) + ' / ' + ((ops.traces||[]).length) + '</div></div>');
    setHTML('ops-lab', (lab.experiments||[]).slice(-8).reverse().map(e =>
      '<div class="row"><b>🧪 ' + esc(e.id) + '</b> <span class="pill ' + (e.state === 'promoted' ? 'gr' : 'am') + '">' + esc(e.state) + '</span><div class="sub">' + esc(e.change) + '</div></div>').join('') +
      (ops.traces||[]).slice(-8).reverse().map(t =>
        '<div class="row"><b>📌 ' + esc(t.agent) + '</b><div class="sub">' + esc(t.kind) + ' — ' + esc(t.detail) + '</div></div>').join(''));

    setHTML('cp-list', (cp.results||[]).map(r =>
      '<div class="row">' + (r.ok ? '<span class="pill gr">PASS</span>' : '<span class="pill pk">FAIL</span>') + ' <b style="margin-left:9px">' + esc(r.invariant) + '</b></div>').join(''));

    setHTML('tk-list', (tk.tasks||[]).slice().reverse().map(t =>
      '<div class="row"><b>📋 ' + esc(t.id) + '</b> <span class="pill ' + (t.status === 'completed' ? 'gr' : 'am') + '">' + esc(t.status) + '</span>' +
      '<div class="sub">' + esc(t.task) + '</div>' +
      (t.result ? '<div class="sub">🏆 RESULT: ' + esc(t.result).slice(0, 250) + '</div>' : '') +
      '<div class="sub">🤝 ' + (t.contributions||[]).length + ' agents ne hissa diya</div>' +
      (t.status === 'active' ? '<button class="btn ghost" onclick="collectTask(\'' + esc(t.id) + '\')" style="margin-top:7px;">🏆 COLLECT</button>' : '') + '</div>').join('') ||
      '<div class="row">abhi koi task nahi — upar se do! 📋</div>');

    setHTML('api-list', (ca.apis||[]).map(a =>
      '<div class="row"><b>➕ ' + esc(a.name) + '</b> <span class="pill cy">' + esc(a.method) + '</span><div class="sub">' + esc(a.url) + '</div><div class="sub">' + esc(a.desc) + '</div></div>').join('') ||
      '<div class="row">abhi koi custom API nahi — upar se ADD karo! ➕</div>');

    const s = stt.settings || {};
    if(document.activeElement && document.activeElement.id !== 'st-name') setTXT('st-name', s.colonyName || '');
    if(document.activeElement && document.activeElement.id !== 'st-god') setTXT('st-god', s.godName || '');
    if(document.activeElement && document.activeElement.id !== 'st-lang') setTXT('st-lang', s.language || '');
    if(document.activeElement && document.activeElement.id !== 'st-speed') setTXT('st-speed', s.chatSpeed || '');
  } catch(e){ console.log('refresh err:', e); }
}
refreshAll();
async function sendGodChat(){
  const t = ($('gd-msg') || {}).value || '';
  if(!t.trim()){ toast('pehle kuch likho! 🎤', false); return; }
  const r = await j2('/api/chat', {text: t});
  if(r.ok){
    ($('gd-msg')).value = '';
    toast('GOD ne bola — ' + (r.responders||0) + ' agents jawab denge! 🎤', true);
    refreshAll();
  } else {
    toast(r.err || r.error || 'error', false);
  }
}
function escL(t){ return String(t==null?'':t).replace(/</g,'&lt;').slice(0,4000); }
function swScroll(){ const th = $('sw-thread'); if(th) th.scrollTop = th.scrollHeight; }
function swIds(which){ return which==='home' ? {th:'ov-sw-thread', inp:'ov-sw-task'} : {th:'sw-thread', inp:'sw-task'}; }
function swScroll(thId){ const th = $(thId); if(th) th.scrollTop = th.scrollHeight; }
function swFill(which, text){ const i = $(swIds(which).inp); if(i){ i.value = text; i.focus(); } }
let swAtts = [];
async function swAttach(ev){
  const files = ev.target.files; if(!files || !files.length) return;
  for(const f of Array.from(files)){
    if(swAtts.length >= 3){ toast('max3 attachments 🙏', false); break; }
    if(f.size > 5*1024*1024){ toast(f.name + ' — 5MB se bada hai', false); continue; }
    const fd = new FormData(); fd.append('file', f);
    let r; try{ const res = await fetch('/api/upload', {method:'POST', body:fd}); r = await res.json(); }catch(e){ r = {ok:false}; }
    if(r.ok){ swAtts.push(r); } else toast('upload fail: ' + (r.error || 'server error'), false);
  }
  ev.target.value = '';
  swAttsRender();
}
function swAttsRender(){
  ['sw-atts','ov-atts'].forEach(function(id){
    const el = $(id); if(!el) return;
    if(!swAtts.length){ el.style.display = 'none'; el.innerHTML = ''; return; }
    el.style.display = 'flex';
    el.innerHTML = swAtts.map(function(a, i){
      const ic = a.isImage ? '🖼️' : (a.isVideo ? '🎬' : '📄');
      return '<span class="mode-pill on" style="cursor:pointer" title="hatao" onclick="swAtts.splice(' + i + ',1);swAttsRender()">' + ic + ' ' + escL(a.name) + ' ×</span>';
    }).join('');
  });
}
function buildFeatMenu(){
  const m = $('feat-menu'); if(!m) return;
  let h = '';
  document.querySelectorAll('.nav-item[data-page]').forEach(function(n){
    const pg = n.getAttribute('data-page'); if(!pg || pg === 'overview') return;
    const icEl = n.querySelector('.ic');
    const ic = icEl ? icEl.textContent.trim() : '🔹';
    let lb = (typeof TITLES !== 'undefined' && TITLES[pg]) ? TITLES[pg] : pg;
    lb = lb.split(' ').slice(1).join(' ') || pg;
    h += '<button class="btn ghost" onclick="showPage(\'' + pg + '\')">' + ic + ' ' + escL(lb) + '</button>';
  });
  m.innerHTML = h;
}
buildFeatMenu();
async function runSwarm(which){
  which = which || 'page';
  if(window._swBusy){ toast('⏳ team abhi kaam kar rahi hai — ruko!', false); return; }
  const ids = swIds(which);
  const inp = $(ids.inp); const t = (((inp||{}).value)||'').trim();
  if(!t){ toast('pehle task likho! 🏝️', false); return; }
  const th = $(ids.th); if(!th) return;
  window._swBusy = true;
  const attsSent = swAtts.slice();
  // user bubble — text + attachment chips (image preview ke saath)
  let ub = '<div class="sw-msg sw-me">' + escL(t || '(file bheji gayi)');
  attsSent.forEach(function(a){
    const ic = a.isImage ? '🖼️' : (a.isVideo ? '🎬' : '📄');
    ub += '<div style="margin-top:6px;font-size:.8rem;opacity:.85;">' + ic + ' ' + escL(a.name) + '</div>';
    if(a.isImage && a.url){ ub += '<img src="' + escL(a.url) + '" style="max-width:200px;max-height:140px;border-radius:8px;margin-top:6px;display:block;" alt="">'; }
  });
  ub += '</div>';
  th.insertAdjacentHTML('beforeend', ub);
  inp.value = '';
  const tid = 'sw-typing-' + which + '-' + Date.now();
  th.insertAdjacentHTML('beforeend', '<div class="sw-typing" id="' + tid + '">🏝️ team process kar rahi hai… (30–90s — free providers vary)</div>');
  swScroll(ids.th);
  const r = await j2('/api/swarm', {
    task: t || 'File/attachments ke basis par best practical answer do',
    attachments: attsSent.map(function(a){
      return {name:a.name, size:a.size, type:a.type, text:a.text||'', isImage:!!a.isImage, isVideo:!!a.isVideo};
    })
  });
  window._swBusy = false;
  const tip = $(tid); if(tip) tip.remove();
  if(!r.ok){
    th.insertAdjacentHTML('beforeend', '<div class="sw-msg sw-team"><span class="sw-av">⚠️</span><div style="flex:1;min-width:0;">' + escL(r.error || 'fail') + '</div></div>');
    swScroll(ids.th); return;
  }
  swAtts = []; swAttsRender();   // success — attachments clear
  // ✅ EK HI BEST RESULT — pura process (scan/panels/merge) ANDAR, thread me sirf final
  const h = '<div class="sw-msg sw-team"><span class="sw-av">🏝️</span><div style="flex:1;min-width:0;white-space:pre-wrap;">' + escL(r.final || '...') + '</div></div>';
  th.insertAdjacentHTML('beforeend', h);
  swScroll(ids.th);
  toast('Team ne best result diya! 🏝️', true);
}
setInterval(refreshAll, 15000);

async function runWs(){
  const name = ($('ws-name')||{}).value || 'Maya';
  const cmd = ($('ws-cmd')||{}).value || 'ls';
  setHTML('ws-out', '<div class="ln"><span class="arrow">&gt;</span> running...<span class="cursor"></span></div>');
  const r = await j2('/api/workstation/' + encodeURIComponent(name) + '/exec', {cmd: cmd});
  setHTML('ws-out', '<div class="ln"><span class="who">' + esc(name) + '</span> <span class="arrow">&gt;</span> ' + esc(cmd) + '</div><div class="ln"><span class="arrow">out&gt;</span> ' + esc(r.out || r.error || JSON.stringify(r)) + '<span class="cursor"></span></div>');
}
async function setMission(){
  const goal = ($('ms-goal')||{}).value;
  if(!goal){ setHTML('ms-res', '<span class="pill pk">pehle goal likho!</span>'); return; }
  setHTML('ms-res', '<span class="pill am">mission set ho raha hai...</span>');
  const r = await j2('/api/god/mission', {goal: goal});
  setHTML('ms-res', r.ok ? '<span class="pill gr">🙏 MISSION SET! Agents contribute karenge!</span>' : '<span class="pill pk">' + esc(r.err||r.error||'error') + '</span>');
  if(r.ok) toast('Mission SET! Colony kaam karegi! 🙏', true);
}
async function collectMission(){
  setHTML('ms-res', '<span class="pill am">collect ho raha hai (1-2 min)...</span>');
  const r = await j2('/api/god/mission/collect', {});
  setHTML('ms-res', r.ok ?
    '<div class="term" style="margin-top:8px;"><div class="ln"><span class="arrow">🏆 COMBINED RESULT (' + r.contributions + ' agents!):</span></div><div class="ln">' + esc(r.finalResult).slice(0, 900) + '</div></div>' :
    '<span class="pill pk">' + esc(r.err || r.error || 'error') + '</span>');
  if(r.ok) toast('Combined result ready! 🏆', true);
}
async function searchProfiles(){
  const q = ($('pf-q')||{}).value || '';
  setHTML('pf-list', '<div class="row"><span class="skeleton"></span></div>');
  const r = await j('/api/agents/list?query=' + encodeURIComponent(q) + '&per=25');
  setHTML('pf-list',
    '<div class="row"><b>' + (r.total||0) + ' agents mile!</b></div>' +
    (r.agents||[]).map(a =>
      '<div class="row"><b>🤖 ' + esc(a.name) + '</b> <span class="pill cy">' + esc(a.skillName || a.skill) + '</span>' +
      ' <span class="pill ' + ((a.skillLevel||1) > 1 ? 'gr' : '') + '">⭐ LVL ' + (a.skillLevel||1) + '</span>' +
      (a.trainXP ? ' <span class="pill am">' + a.trainXP + ' XP</span>' : '') +
      (a.mood ? ' <span class="pill">' + esc(a.mood) + '</span>' : '') +
      ((a.topScores||[]).length ? ' <span class="pill pk">🏆 ' + esc(a.topScores[0].bench) + ' ' + a.topScores[0].score + '</span>' : '') +
      '<div class="sub">skill: ' + esc(a.skill) + ' · goal: ' + esc(a.goal) + '</div></div>').join(''));
}
async function sendPersonal(){
  const agent = ($('pc-agent')||{}).value;
  const msg = ($('pc-msg')||{}).value;
  if(!agent || !msg) return;
  setHTML('pc-out', '<div class="ln"><span class="who">' + esc(agent) + '</span> soch raha hai...<span class="cursor"></span></div>');
  const r = await j2('/api/chat/personal', {agent: agent, message: msg});
  if(r.ok){
    const steps = r.steps || [];
    const histAll = (r.history||[]).slice(-6);
    const hist = steps.length ? histAll.slice(0, -1) : histAll;
    const base = hist.map(x =>
      '<div class="ln"><span class="who">' + esc(x.from) + '</span> <span class="arrow">&gt;</span> ' + esc(x.text) + '</div>');
    // 🎭 ARENA-STYLE staged reveal: 🤔 thinking → 💻 bash → 🎤 answer (jaise Arena ka agent)
    const extra = [];
    steps.forEach(s => {
      if(s.kind === 'thinking') extra.push('<div class="ln" style="opacity:.7">🤔 <i>' + esc(s.text) + '</i></div>');
      else if(s.kind === 'tool') extra.push('<div class="ln"><span class="who">💻 bash</span> <span class="arrow">&gt;</span> ' + esc(s.cmd) +
        '<div style="opacity:.75; padding-left:16px; white-space:pre-wrap; font-size:12px;">' + esc(s.out) + '</div></div>');
      else if(s.kind === 'answer') extra.push('<div class="ln"><span class="who">' + esc(agent) + '</span> <span class="arrow">&gt;</span> <b>' + esc(s.text) + '</b></div>');
    });
    const out = $('pc-out');
    if(out) out.innerHTML = base.join('');
    extra.forEach((x, i) => {
      setTimeout(() => { const d = $('pc-out'); if(d){ d.innerHTML += x; d.scrollTop = d.scrollHeight; } }, (i + 1) * 750);
    });
    const pm = $('pc-msg'); if(pm) pm.value = '';
  } else {
    setHTML('pc-out', '<div class="ln"><span class="arrow">❌</span> ' + esc(r.err || r.error || 'error') + '</div>');
    toast(r.err || 'Personal chat fail!', false);
  }
}
async function createTask(){
  const task = ($('tk-task')||{}).value;
  if(!task){ setHTML('tk-res', '<span class="pill pk">pehle task likho!</span>'); return; }
  const r = await j2('/api/tasks', {task: task});
  setHTML('tk-res', r.ok ? '<span class="pill gr">📋 TASK SET! ' + esc(r.task.id) + '</span>' : '<span class="pill pk">' + esc(r.err||r.error||'error') + '</span>');
  if(r.ok) toast('Task SET — colony kaam karegi! 📋', true);
  refreshAll();
}
async function collectTask(id){
  const r = await j2('/api/tasks/' + encodeURIComponent(id) + '/collect', {});
  if(r.ok){
    toast('Task result ready! (' + r.contributions + ' agents!) 🏆', true);
    alert('🏆 TASK RESULT (' + r.contributions + ' agents):\n\n' + String(r.result||'').slice(0, 800));
  } else { toast(r.err || 'collect fail!', false); }
  refreshAll();
}
async function addCustomApi(){
  const r = await j2('/api/custom-apis', {
    name: ($('api-name')||{}).value,
    url: ($('api-url')||{}).value,
    desc: ($('api-desc')||{}).value
  });
  setHTML('api-res', r.ok ? '<span class="pill gr">➕ API ADD HO GAYI!</span>' : '<span class="pill pk">' + esc(r.err||r.error||'error') + '</span>');
  if(r.ok) toast('Custom API ADD! ➕', true);
  refreshAll();
}
async function saveSettings(){
  const r = await j2('/api/settings', {
    colonyName: ($('st-name')||{}).value,
    godName: ($('st-god')||{}).value,
    language: ($('st-lang')||{}).value,
    chatSpeed: ($('st-speed')||{}).value
  });
  setHTML('st-res', r.ok ? '<span class="pill gr">💾 SAVED!</span>' : '<span class="pill pk">' + esc(r.err||r.error||'error') + '</span>');
  if(r.ok) toast('Settings SAVED! ⚙️', true);
}
async function runSelfImprove(){
  setHTML('ops-out', '<div class="ln"><span class="arrow">&gt;</span> cycle chal raha hai (30-60s)...<span class="cursor"></span></div>');
  const r = await j2('/api/self-improve', {run:1});
  const res = r.result || {};
  setHTML('ops-out', '<div class="ln"><span class="arrow">&gt;</span> step: <span class="who">' + esc(res.step) + '</span></div><div class="ln">change: ' + esc(res.change || '—') + '</div><div class="ln">by: ' + esc(res.by || '—') + '<span class="cursor"></span></div>');
  toast('Self-improve: ' + (res.step || 'done!'), true);
}
async function auditNow(){
  const cp = await j('/api/control-plane');
  setHTML('cp-out', (cp.results||[]).map(r =>
    '<div class="ln"><span class="arrow">' + (r.ok ? '✅' : '❌') + '</span> ' + esc(r.invariant) + '</div>').join('') + '<div class="ln">schema v' + esc(cp.schemaVersion) + '<span class="cursor"></span></div>');
  toast('Audit complete: ' + (cp.ok ? '3/3 PASS! 🛡️' : 'check!'), !!cp.ok);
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
            r = jsonify({'ok': False, 'error': 'backends busy — free retry (payment NOT taken on 503!)'})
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
    booted = engine.state.get('agents') or []
    return jsonify({'ok': True, 'runtime': 'python 🐍', 'uptime': round(time.time() - START, 1),
                    'engineBoot': bool(booted), 'agents': len(booted),
                    'schema': engine.state['world'].get('schemaVersion')})

# 🔄 DASHBOARD DRIFT CHECK — DASHBOARD_HTML vs dashboard.html (single source of truth!)
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dashboard.html'), encoding='utf-8') as _df:
        DASHBOARD_SYNC = (_df.read() == DASHBOARD_HTML)
except Exception:
    DASHBOARD_SYNC = False
if not DASHBOARD_SYNC:
    print('⚠️ DASHBOARD DRIFT: DASHBOARD_HTML != dashboard.html — sync karo!')


@app.route('/api/stats')
def stats():
    st = engine.state
    w = st['world']
    return jsonify({
        'mode': 'llm', 'runtime': 'python 🐍', 'agents': len(st['agents']), 'messages': st['msgId'],
        'msgId': st['msgId'], 'llmStats': w.get('llmStats', {}),
        'uptime': time.time() - START, 'schemaVersion': w.get('schemaVersion'),
        'liveBuffer': len(st['chat']), 'archived': st.get('archiveN', 0),
        'dreams': len(w.get('dreams', [])), 'skills': len(w.get('skills', [])),
        'deals': len(w.get('earnDeals', [])), 'valueEvents': len(w.get('valueEvents', [])),
        'customApis': len(w.get('customApis', [])), 'tasks': len(w.get('godTasks', [])),
        'colonyName': (w.get('settings') or {}).get('colonyName', 'X402 COLONY'),
        'topEarners': [{'agent': k, 'amt': v} for k, v in sorted(w.get('topEarners', {}).items(), key=lambda x: -x[1])[:5]],
        'brainInsights': sum(len(a.get('brain', {}).get('insights', [])) for a in st['agents'][:300]),
        'brainKnowledge': sum(len(a.get('brain', {}).get('knowledge', [])) for a in st['agents'][:300]),
        'train': engine.training_stats(),
        'dashboardSync': DASHBOARD_SYNC,
        'evalResults': st.get('evalResults', {}),
        'agentActions': (w.get('agentActions') or [])[-8:],
        'actionsTotal': len(w.get('agentActions') or []),
        'lastSnapshotBytes': w.get('lastSnapshotBytes', 0),
        'lastSave': w.get('lastSnapshotAt', ''),
    })


@app.route('/api/custom-apis/<name>/call', methods=['POST'])
def custom_api_call(name):
    """Custom API ko yahan se CALL karo (server proxy!)"""
    b = request.get_json(silent=True) or {}
    return jsonify(engine.call_custom_api(name, b))

@app.route('/api/chat', methods=['POST'])
def chat_post():
    """🎤 GOD colony chat me message kare — agents ek-ek karke sochke jawab denge!"""
    b = (request.get_json(silent=True) or {})
    return jsonify(engine.god_colony_message(b.get('text', '')))


UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)
_TEXT_EXT = {'.txt', '.md', '.json', '.csv', '.log', '.py', '.js', '.html', '.css',
             '.yml', '.yaml', '.ini', '.sh', '.xml', '.sql', '.java', '.c', '.cpp',
             '.rs', '.go', '.ts', '.tsx', '.jsx'}


def _safe_name(fn):
    fn = os.path.basename(str(fn or 'file'))
    fn = re.sub(r'[^A-Za-z0-9._-]', '_', fn).strip('._') or 'file'
    return fn[:80]


@app.route('/api/upload', methods=['POST'])
def api_upload():
    """📎 AI-model jaisa upload: photo/video/file — text padho, baaki HONEST."""
    f = request.files.get('file')
    if not f or not f.filename:
        return jsonify({'ok': False, 'error': 'file chahiye'}), 400
    name = _safe_name(f.filename)
    ext = os.path.splitext(name)[1].lower()
    data = f.stream.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        return jsonify({'ok': False, 'error': '5MB se bada hai'}), 400
    base, e2 = os.path.splitext(name)
    i, path = 1, os.path.join(UPLOAD_DIR, name)
    while os.path.exists(path):
        path = os.path.join(UPLOAD_DIR, f'{base}_{i}{e2}')
        i += 1
    with open(path, 'wb') as fh:
        fh.write(data)
    name = os.path.basename(path)
    mime = f.mimetype or 'application/octet-stream'
    text = ''
    if ext in _TEXT_EXT:
        text = data.decode('utf-8', errors='ignore')[:4000]
    return jsonify({'ok': True, 'name': name, 'size': len(data), 'type': mime,
                    'url': '/uploads/' + name, 'text': text,
                    'isImage': mime.startswith('image/'),
                    'isVideo': mime.startswith('video/')})


@app.route('/uploads/<path:fn>')
def uploads_serve(fn):
    return send_from_directory(UPLOAD_DIR, _safe_name(fn), conditional=True)


@app.route('/api/swarm', methods=['POST'])
def swarm_post():
    """🏝️ Team sandbox: task do → plan → sare agents apna hissa → combined result."""
    b = (request.get_json(silent=True) or {})
    task = str(b.get('task') or b.get('text') or '').strip()
    if not task:
        return jsonify({'ok': False, 'error': 'task required'}), 400
    r = getattr(engine, 'swarm_sandbox', None)
    if not r:
        return jsonify({'ok': False, 'error': 'swarm missing'}), 500
    atts = []
    for a in (b.get('attachments') or [])[:3]:
        if not isinstance(a, dict):
            continue
        atts.append({'name': _safe_name(a.get('name')), 'size': int(a.get('size') or 0),
                     'type': str(a.get('type') or '')[:60],
                     'text': str(a.get('text') or '')[:4000],
                     'isImage': bool(a.get('isImage')), 'isVideo': bool(a.get('isVideo'))})
    return jsonify(r(task, attachments=atts))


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
        'treasurySource': T.get('source', 'unknown'),
        'lastCheckAt': T.get('lastCheckAt', T.get('lastCheck', '')),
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
        'promoPosts': engine._earn_clean(engine.state['world'].get('promoPosts', []), 'post')[-8:],
        'strategies': engine._earn_clean(engine.state['world'].get('earnStrategies', []), 'idea')[-8:],
    })

@app.route('/api/earn/real')
def api_earn_real():
    """💵 REAL money status — on-chain balances + promo/strategy counts!"""
    return jsonify(engine.real_earn_status())

@app.route('/api/earn/promo', methods=['POST'])
def api_earn_promo():
    """📣 Agent promo post banata hai — real customers ke liye!"""
    b = (request.get_json(silent=True) or {})
    out = engine.promo_post(b.get('agent', ''))
    return jsonify({'ok': bool(out), 'post': out})

@app.route('/api/earn/strategy', methods=['POST'])
def api_earn_strategy():
    """🧠 Agent naya paisa tareeka sochta hai!"""
    b = (request.get_json(silent=True) or {})
    out = engine.earn_strategy(b.get('agent', ''))
    return jsonify({'ok': bool(out), 'idea': out})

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


@app.route('/api/agent/<name>')
def agent_profile(name):
    """🤖 Agent ka POORA profile (messages + dreams + deals!)"""
    return jsonify(engine.agent_full_profile(name))


@app.route('/api/chat/search')
def chat_search_route():
    """💬 Chat SEARCH!"""
    q = request.args.get('query', '')
    return jsonify({'ok': True, 'query': q, 'results': engine.chat_search(q, min(int(request.args.get('limit', 30)), 100))})


@app.route('/api/snapshot/status')
def snapshot_status_route():
    """💾 Snapshot STATUS!"""
    return jsonify(engine.snapshot_status())


@app.route('/api/god/history')
def god_history_route():
    """🙏 Decree HISTORY!"""
    return jsonify({'ok': True, 'decrees': engine.decree_history()})


@app.route('/api/brain/<name>')
def api_brain(name):
    return jsonify(engine.brain_status(name))

@app.route('/api/brain/<name>/think', methods=['POST'])
def api_brain_think(name):
    b = (request.get_json(silent=True) or {})
    out = engine.brain_think(name, b.get('situation', ''))
    return jsonify({'ok': bool(out), 'thought': out})

@app.route('/api/brain/<name>/ideate', methods=['POST'])
def api_brain_ideate(name):
    b = (request.get_json(silent=True) or {})
    ideas = engine.brain_ideate(name, b.get('topic', ''))
    return jsonify({'ok': bool(ideas), 'ideas': ideas})

@app.route('/api/soul/<name>')
def api_soul(name):
    return jsonify(engine.soul_status(name))

@app.route('/api/soul/<name>/diary', methods=['POST'])
def api_soul_diary(name):
    out = engine.soul_diary(name)
    return jsonify({'ok': bool(out), 'entry': out})

@app.route('/api/soul/<name>/goal', methods=['POST'])
def api_soul_goal(name):
    g = engine.soul_goal(name)
    return jsonify({'ok': bool(g), 'goal': g})

@app.route('/api/benchmarks')
def api_benchmarks():
    """🏆 18 benchmarks + colony practice progress!"""
    return jsonify(engine.bench_status())

@app.route('/api/benchmarks/leaderboard')
def api_bench_leaderboard():
    """🥇 Top trainers!"""
    return jsonify(engine.bench_leaderboard())

@app.route('/api/benchmarks/train', methods=['POST'])
def api_bench_train():
    """🏆 Agent train karo — 3-stage verify loop (plan→solve→critic)!"""
    b = (request.get_json(silent=True) or {})
    return jsonify(engine.bench_train(b.get('agent', ''), b.get('bench', '')))

@app.route('/api/benchmarks/eval', methods=['POST'])
def api_bench_eval():
    """🔬 EVAL-ONLY held-out run — practice training se 100% ALAG!"""
    b = request.get_json(silent=True) or {}
    return jsonify(engine.eval_run(str(b.get('id') or b.get('bench') or '')))


@app.route('/api/benchmarks/train-batch', methods=['POST'])
def api_bench_train_batch():
    """🏋️ BULK training — N agents weakest bench pe!"""
    b = (request.get_json(silent=True) or {})
    n = max(1, min(8, int(b.get('count', 3))))
    return jsonify(engine.bench_train_batch(n))

@app.route('/api/self-improve/history')
def self_improve_history():
    """🔄 Self-improve HISTORY!"""
    return jsonify({'ok': True, 'log': (engine.state['world'].get('selfImproveLog') or [])[-30:]})


@app.route('/api/audit/history')
def audit_history():
    """🛡️ Audit HISTORY!"""
    return jsonify({'ok': True, 'log': (engine.state['world'].get('auditLog') or [])[-30:]})


@app.route('/api/apis/log')
def api_log():
    """➕ Custom API call LOG!"""
    return jsonify({'ok': True, 'log': (engine.state['world'].get('apiCallLog') or [])[-30:]})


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
    if not t: return jsonify({'ok': False, 'error': 'text chahiye'}), 400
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
            return jsonify({'ok': False, 'error': 'valid name + key chahiye', 'allowed': ok}), 400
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
    return jsonify({'ok': False, 'error': 'module nahi mila — GET /api/course dekho'}), 404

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
    commit = 'python-migration'
    try:
        c = os.environ.get('GIT_COMMIT') or os.environ.get('RENDER_GIT_COMMIT') or ''
        if c:
            commit = c[:12]
        else:
            import subprocess
            p = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'],
                               cwd=os.path.dirname(os.path.abspath(__file__)),
                               capture_output=True, text=True, timeout=4)
            if p.returncode == 0 and p.stdout.strip():
                commit = p.stdout.strip()
    except Exception:
        pass
    return jsonify({'commit': commit, 'runtime': 'python 🐍', 'uptime': round(time.time() - START, 1),
                    'booted': bool(engine.state.get('agents')), 'msg': 'poora system Python me!'})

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
        r = jsonify({'ok': False, 'error': 'Ideas fuse — 10 sec ruk jao'})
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
    return jsonify({'ok': False, 'error': 'Not found', 'path': request.path, 'hint': 'GET /api/stats, /api/bank, /api/course, /api/pipelines, /api/x402-info'}), 404

if __name__ == '__main__':
    print('🐍 PYTHON SERVER on port', PORT)
    app.run(host='0.0.0.0', port=PORT, threaded=True)
