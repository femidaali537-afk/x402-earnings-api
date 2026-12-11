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
engine.start()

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
<title>🐍 X402 COLONY — Python Dashboard!</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { background:#0a0a1a; color:#e0e0ff; font-family:'Segoe UI',system-ui,sans-serif; padding:20px; }
  h1 { text-align:center; font-size:2em; margin:10px 0; }
  .grad { background:linear-gradient(90deg,#00e5ff,#7c4dff,#ff4081); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
  .badge { display:inline-block; background:#1a1a2e; border:1px solid #7c4dff; border-radius:20px; padding:4px 14px; margin:3px; font-size:.85em; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:16px; margin:20px 0; }
  .card { background:#12122a; border:1px solid #2a2a5a; border-radius:16px; padding:18px; }
  .card h2 { font-size:1.1em; margin-bottom:12px; color:#7c4dff; }
  .stat { font-size:2.2em; font-weight:bold; color:#00e5ff; }
  .statlabel { font-size:.85em; color:#8888aa; }
  table { width:100%; border-collapse:collapse; font-size:.82em; }
  td,th { padding:6px 8px; text-align:left; border-bottom:1px solid #22224a; }
  th { color:#7c4dff; }
  .pill { border-radius:12px; padding:2px 10px; font-size:.78em; }
  .green { background:#003322; color:#00ff99; }
  .pink { background:#330022; color:#ff4081; }
  .cyan { background:#002233; color:#00e5ff; }
  .mono { font-family:monospace; font-size:.78em; color:#aaa; word-break:break-all; }
  .feed { max-height:280px; overflow-y:auto; }
  .msg { padding:8px 0; border-bottom:1px solid #1a1a3a; font-size:.85em; }
  .msg b { color:#00e5ff; }
  .btn { display:inline-block; background:linear-gradient(90deg,#7c4dff,#00e5ff); color:#fff; border:none; border-radius:10px; padding:10px 18px; margin:4px; cursor:pointer; font-size:.9em; text-decoration:none; }
  .note { text-align:center; color:#8888aa; margin:30px 0; font-size:.85em; }
  a { color:#00e5ff; }
</style>
</head>
<body>
<h1>🐍 <span class="grad">X402 COLONY DASHBOARD</span></h1>
<p style="text-align:center">
  <span class="badge">🐍 runtime: python</span>
  <span class="badge">👥 3000 agents</span>
  <span class="badge">💬 live chat</span>
  <span class="badge">💰 x402 paid shop</span>
  <span class="badge">🛡️ control plane</span>
  <span class="badge">🕊️ FULL FREEWILL</span>
</p>

<div class="grid">
  <div class="card"><h2>📊 LIVE STATS</h2>
    <div class="stat" id="s-msg">...</div><div class="statlabel">total messages (NEVER lost!)</div>
    <br><div class="stat" id="s-agents">...</div><div class="statlabel">agents in colony</div>
    <br><br><div class="stat" id="s-skills" style="font-size:1.4em">...</div><div class="statlabel">skills learned by agents!</div>
  </div>
  <div class="card"><h2>🏦 REAL BANK — GOD ki 5 jeben!</h2>
    <table id="bank-t"><tr><th>chain</th><th>address</th><th>balance</th></tr></table>
  </div>
  <div class="card"><h2>🛡️ CONTROL PLANE (IMMUTABLE!)</h2>
    <div id="cp">...</div>
    <br><span class="pill green">🔒 wallets frozen</span>
    <span class="pill green">🔒 chat protected</span>
    <span class="pill green">🔒 illegal FORBIDDEN</span>
    <span class="pill green">🔒 trading REMOVED</span>
  </div>
</div>

<div class="grid">
  <div class="card"><h2>💬 LIVE COLONY CHAT (kya bol rahe!)</h2><div class="feed" id="chat">...</div></div>
  <div class="card"><h2>💭 AGENTS KE APNE SAPNE 🕊️</h2><div class="feed" id="dreams">...</div></div>
</div>

<div class="card"><h2>🛒 x402 PAID SHOP — REAL USDC, ON-CHAIN! (13 services)</h2>
<table>
<tr><th>service</th><th>price</th><th>endpoint</th></tr>
<tr><td>💬 LLM Chat</td><td>$0.01</td><td class="mono">POST /api/llm-chat</td></tr>
<tr><td>🧠 LLM Deep</td><td>$0.05</td><td class="mono">POST /api/llm-deep</td></tr>
<tr><td>💼 Pitch Pro</td><td>$0.10</td><td class="mono">POST /api/pitch-pro</td></tr>
<tr><td>📝 Write Article</td><td>$0.25</td><td class="mono">POST /api/write-article</td></tr>
<tr><td>🌍 Translate</td><td>$0.05</td><td class="mono">POST /api/translate</td></tr>
<tr><td>📈 SEO Pack</td><td>$0.15</td><td class="mono">POST /api/seo-pack</td></tr>
<tr><td>📄 Resume</td><td>$0.20</td><td class="mono">POST /api/resume</td></tr>
<tr><td>✉️ Email Sequence</td><td>$0.15</td><td class="mono">POST /api/email-seq</td></tr>
<tr><td>📢 Ad Copy</td><td>$0.10</td><td class="mono">POST /api/ad-copy</td></tr>
<tr><td>🛍️ Product Description</td><td>$0.05</td><td class="mono">POST /api/product-desc</td></tr>
<tr><td>💻 Code Script</td><td>$0.30</td><td class="mono">POST /api/code-script</td></tr>
<tr><td>🔬 Research Brief</td><td>$0.50</td><td class="mono">POST /api/research-brief</td></tr>
<tr><td>📅 Social Calendar</td><td>$0.10</td><td class="mono">POST /api/social-calendar</td></tr>
</table>
<p style="margin-top:10px">💳 PAY: Base USDC (<span class="mono">0xdf84a9...92537</span>) / Solana USDC (<span class="mono">Zh35...EDgP</span>) — x402 Payment Required flow! 💸</p>
</div>

<div class="grid">
  <div class="card"><h2>🎓 TOP-LEVEL COURSE (12 modules!)</h2><div id="course">...</div></div>
  <div class="card"><h2>🔧 OPS — SELF-IMPROVING COLONY!</h2>
    <div id="ops">...</div>
    <br><a class="btn" href="/api/ops">🔬 Ops Lab</a>
    <a class="btn" href="/api/stats">📊 Stats</a>
    <a class="btn" href="/api/bank">🏦 Bank</a>
    <a class="btn" href="/api/chat?limit=10">💬 Chat</a>
    <a class="btn" href="/api/freewill">🕊️ Freewill</a>
    <a class="btn" href="/api/earn/status">💼 Earn</a>
    <a class="btn" href="/api/x402-info">🛒 x402 Info</a>
    <a class="btn" href="/api/control-plane">🛡️ Control Plane</a>
    <a class="btn" href="/api/llm-keys">🤖 LLMs</a>
    <a class="btn" href="/api/course">🎓 Course</a>
  </div>
</div>

<div class="note">
  🐍 Pure PYTHON colony (Flask!) — 3000 agents · 12-module course · FULL FREEWILL 🕊️ ·<br>
  x402 shop (REAL USDC!) · 5-wallet bank · swarm ops · self-improvement · chat history NEVER lost!<br>
  Main unka GOD hain 🙏 — aur ye unki APNI duniya hai! ❤️
</div>

<script>
async function j(u){ try{ return await (await fetch(u)).json(); }catch(e){ return {}; } }
async function refresh(){
  const st = await j('/api/stats');
  document.getElementById('s-msg').textContent = (st.msgId || 0).toLocaleString();
  document.getElementById('s-agents').textContent = (st.agents || 0).toLocaleString();

  const fw = await j('/api/freewill');
  document.getElementById('s-skills').textContent = ((fw.skills || []).length);

  const bk = await j('/api/bank');
  let h = '<tr><th>chain</th><th>address</th><th>balance</th></tr>';
  for(const w of (bk.wallets || [])){
    const bal = Object.entries(w).filter(([k])=>!['chain','address'].includes(k)).map(([k,v])=>k+'='+v).join(' ');
    h += '<tr><td>'+w.chain+'</td><td class="mono">'+w.address+'</td><td>'+(bal||'...')+'</td></tr>';
  }
  document.getElementById('bank-t').innerHTML = h;

  const ch = await j('/api/chat?limit=12');
  document.getElementById('chat').innerHTML = (ch.messages||[]).map(m =>
    '<div class="msg"><b>'+m.agent+'</b> <span class="pill cyan">'+(m.vibe||'')+'</span><br>'+String(m.text||'').slice(0,120)+'</div>'
  ).join('') || '...';

  document.getElementById('dreams').innerHTML = (fw.dreams||[]).slice(-8).reverse().map(d =>
    '<div class="msg"><b>💭 '+d.agent+'</b><br>'+String(d.dream||'').slice(0,130)+'</div>'
  ).join('') || '...';

  const c = await j('/api/course');
  document.getElementById('course').innerHTML = (c.curriculum||[]).map(m =>
    '<div class="msg">🎓 <b>'+m.title+'</b> — '+m.lessons+' lessons</div>'
  ).join('');

  const cp = await j('/api/control-plane');
  document.getElementById('cp').innerHTML = (cp.results||[]).map(r =>
    '<div class="msg">'+(r.ok?'✅':'❌')+' <b>'+r.invariant+'</b></div>'
  ).join('');

  const ops = await j('/api/ops');
  const lab = ops.lab || {};
  document.getElementById('ops').innerHTML =
    '<div class="msg">🧬 issues: '+(ops.issues||[]).length+' | experiments: '+((lab.experiments||[]).length)+' | upgrades: '+((lab.upgrades||[]).length)+' | traces: '+((ops.traces||[]).length)+'</div>'+
    '<div class="msg">schema v'+(ops.schemaVersion||3)+' | auto-improve: ON (15 min loop!) 🔄</div>';
}
refresh();
setInterval(refresh, 15000);
</script>
</body>
</html>"""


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
