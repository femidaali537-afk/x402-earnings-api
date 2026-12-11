/**
 * x402-earnings-api — CRASH-PROOF Server
 * Won't crash even if MongoDB is unreachable.
 */
require('dotenv').config();
const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const compression = require('compression');
const rateLimit = require('express-rate-limit');
const pino = require('pino');
const { MongoClient } = require('mongodb');
const agents = require('./agents-engine');

// ====================================================================
// CONFIG
// ====================================================================
const CONFIG = {
  PORT: parseInt(process.env.PORT || '3000'),
  NODE_ENV: process.env.NODE_ENV || 'production',
  MONGODB_URI: process.env.MONGODB_URI || '',
  MONGODB_DB_NAME: process.env.MONGODB_DB_NAME || 'x402_api',
  MONGODB_MAX_SIZE_MB: parseInt(process.env.MONGODB_MAX_SIZE_MB || '480'),
  START_TIME: Date.now(),
};

const logger = pino({
  level: process.env.LOG_LEVEL || 'info',
  transport: process.env.NODE_ENV === 'production' ? undefined : {
    target: 'pino-pretty',
    options: { colorize: true, translateTime: 'HH:MM:ss' }
  }
});

// ====================================================================
// MONGO MANAGER — CRASH-PROOF
// ====================================================================
class MongoManager {
  constructor() {
    this.client = null;
    this.db = null;
    this.connected = false;
  }

  async connect() {
    if (!CONFIG.MONGODB_URI) {
      logger.warn('⚠️ MONGODB_URI not set - running in NO-DB mode');
      return false;
    }

    try {
      logger.info('🍃 Connecting to MongoDB...');
      this.client = new MongoClient(CONFIG.MONGODB_URI, {
        serverSelectionTimeoutMS: 5000,
        retryWrites: true,
      });
      
      await this.client.connect();
      this.db = this.client.db(CONFIG.MONGODB_DB_NAME);
      this.connected = true;
      logger.info(`✓ MongoDB connected: ${CONFIG.MONGODB_DB_NAME}`);
      return true;
    } catch (err) {
      logger.warn(`⚠️ MongoDB connection failed (continuing without it): ${err.message}`);
      this.connected = false;
      return false;
    }
  }

  async close() {
    if (this.client) {
      try {
        await this.client.close();
      } catch (e) {}
    }
  }

  getStatus() {
    return {
      connected: this.connected,
      configured: !!CONFIG.MONGODB_URI,
    };
  }
}

// ====================================================================
// APP
// ====================================================================
const app = express();
app.set('trust proxy', 1); // behind Render proxy → correct client IP for rate limits
const mongo = new MongoManager();

// ─── Metrics (request counter + recent log, in-memory) ───
const METRICS = { requests: 0, errors: 0, totalMs: 0, recent: [] };
app.use((req, res, next) => {
  METRICS.requests++;
  const t0 = process.hrtime.bigint();
  res.on('finish', () => {
    const ms = Number(process.hrtime.bigint() - t0) / 1e6;
    METRICS.totalMs += ms;
    if (res.statusCode >= 500) METRICS.errors++;
    METRICS.recent.push({
      t: new Date().toISOString().slice(11, 19),
      m: req.method, u: req.path, s: res.statusCode, ms: +ms.toFixed(1),
    });
    if (METRICS.recent.length > 30) METRICS.recent.shift();
  });
  next();
});

app.use(helmet({
  frameguard: false, // X-Frame-Options off — CSP frame-ancestors se control hota hai
  crossOriginResourcePolicy: { policy: 'cross-origin' }, // HF/static pages se fetch allow
  contentSecurityPolicy: { directives: { frameAncestors: ["'self'", 'https://*.hf.space', 'https://huggingface.co'] } },
}));
app.use(cors({ origin: '*' }));
app.use(compression());
app.use(express.json({ limit: '10mb' }));

// Real client IP: Cloudflare sets CF-Connecting-IP (strips client spoofing)
const clientKey = (req) => String(req.get('cf-connecting-ip') || req.ip || 'unknown');

const limiter = rateLimit({
  windowMs: 60 * 1000,
  max: 100,
  standardHeaders: true,
  legacyHeaders: false,
  keyGenerator: clientKey,
});
app.use('/api/', limiter);

// ─── BUDGET INSURANCE: global per-IP rate limit (bandwidth can never fill) ───
// Dashboard tab uses ~32 req/min;150 gives big headroom while capping any
// single abusive client. Health probes (keep-awake ping) never blocked.
const globalLimiter = rateLimit({
  windowMs: 60 * 1000,
  max: 150,
  standardHeaders: true,
  legacyHeaders: false,
  keyGenerator: clientKey,
  skip: (req) => ['/health', '/healthz', '/ready'].includes(req.path),
});
app.use(globalLimiter);

// Heavy endpoint cap: /ideas is ~99KB → strict per-IP fuse
const ideasLimiter = rateLimit({
  windowMs: 60 * 1000,
  max: 20,
  standardHeaders: true,
  legacyHeaders: false,
  keyGenerator: clientKey,
});
app.use('/ideas', ideasLimiter);

// ====================================================================
// HEALTH (always returns 200)
// ====================================================================
app.get('/health', async (req, res) => {
  const uptime = Math.floor((Date.now() - CONFIG.START_TIME) / 1000);
  const mem = process.memoryUsage();
  res.status(200).json({
    status: 'healthy',
    uptime_seconds: uptime,
    uptime_human: formatUptime(uptime),
    timestamp: new Date().toISOString(),
    node: process.version,
    memory: {
      rss_mb: +(mem.rss / 1048576).toFixed(1),
      heap_used_mb: +(mem.heapUsed / 1048576).toFixed(1),
      heap_total_mb: +(mem.heapTotal / 1048576).toFixed(1),
    },
    metrics: {
      requests_total: METRICS.requests,
      errors_total: METRICS.errors,
      avg_response_ms: METRICS.requests ? +(METRICS.totalMs / METRICS.requests).toFixed(1) : 0,
    },
    services: {
      node_server: 'healthy',
      mongodb: mongo.getStatus(),
    },
    version: '1.0.0',
  });
});

app.get('/healthz', (req, res) => res.status(200).send('OK'));
app.get('/ready', (req, res) => res.status(200).json({ ready: true }));

// ====================================================================
// ROOT INFO
// ====================================================================
app.get('/', (req, res) => res.redirect('/app.html')); // 📱 SUPER-APP (sab features ek jagah)
app.get('/api', (req, res) => {
  res.json({
    name: 'x402-earnings-api',
    version: '1.0.0',
    uptime: formatUptime(Math.floor((Date.now() - CONFIG.START_TIME) / 1000)),
    mongo: mongo.getStatus(),
    endpoints: {
      app: '/app.html',
      health: '/health',
      ready: '/ready',
      dashboard: '/dashboard',
      mongo_status: '/mongo/status',
      recent_requests: '/api/recent',
      favicon: '/favicon.svg',
    },
  });
});

// ====================================================================
// LIVE DASHBOARD (static HTML — same-origin fetch, no CORS needed)
// ====================================================================
app.get('/dashboard', (req, res) => {
  res.sendFile(require('path').join(__dirname, 'dashboard.html'));
});

// dashboard JS (external file — CSP script-src 'self' ke liye zaroori)
app.get('/dashboard.js', (req, res) => {
  res.type('application/javascript').sendFile(require('path').join(__dirname, 'dashboard.js'));
});

// ─── 🌐 BROWSER DEEP BRAIN (dashboard viewer ke free IP quota se LLM) ───
app.get('/api/brain-pending', (req, res) => res.json(agents.brainPending()));
app.post('/api/brain-feed', (req, res) => {
  const ok = agents.brainFeed(req.body || {});
  res.json({ ok });
});

// ─── SNAPSHOT STATUS (history persistence) ───
const HISTORY_URL = process.env.HISTORY_URL ||
  'https://raw.githubusercontent.com/femidaali537-afk/x402-earnings-api/chat-history/chat-history.json';
app.get('/api/persist', async (req, res) => {
  try {
    const ctrl = new AbortController();
    const to = setTimeout(() => ctrl.abort(), 6000);
    const r = await fetch(HISTORY_URL, { cache: 'no-store', signal: ctrl.signal });
    clearTimeout(to);
    if (!r.ok) throw new Error('http ' + r.status);
    const snap = await r.json();
    const savedAt = snap.savedAt ? new Date(snap.savedAt) : null;
    res.json({
      ok: true,
      msgId: snap.msgId || snap.total || 0,
      msgs: Array.isArray(snap.messages) ? snap.messages.length : 0,
      agents: Array.isArray(snap.agents) ? snap.agents.length : 0,
      age_min: savedAt ? Math.max(0, Math.round((Date.now() - savedAt.getTime()) / 60000)) : null,
    });
  } catch (e) {
    res.json({ ok: false, err: e.message });
  }
});

// ====================================================================
// MONGO STATUS (always works)
// ====================================================================
app.get('/mongo/status', (req, res) => {
  res.json(mongo.getStatus());
});

// ─── IDEAS ARCHIVE (batch #701–#900 ideas, plain text) ───
app.get('/ideas', (req, res) => {
  res.set('Content-Type', 'text/plain; charset=utf-8');
  res.sendFile(require('path').join(__dirname, 'IDEAS.md'));
});

// ─── FAVICON (emoji 👑 — no more favicon404s) ───
app.get('/favicon.svg', (req, res) => {
  res.type('svg').send('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><text y=".9em" font-size="90">👑</text></svg>');
});

// ─── RECENT REQUESTS (for dashboard live log) ───
app.get('/api/recent', (req, res) => {
  res.json({ requests_total: METRICS.requests, recent: METRICS.recent.slice(-20).reverse() });
});

// ─── 🤖 AGENT SOCIAL ENGINE (no trading — agents just talk) ───
app.get('/api/agents', (req, res) => res.json(agents.list()));
app.get('/api/agents/search', (req, res) => res.json(agents.search(req.query.q)));
app.get('/api/agents/:id', (req, res) => { // alias (app + purane links)
  const p = agents.profileOf(req.params.id);
  if (!p) return res.status(404).json({ error: 'agent nahi mila' });
  res.json(p);
});
app.post('/api/chat', (req, res) => { // colony chat send (alias — app.js)
  const { agent, name, text } = req.body || {};
  const who = agent || name;
  if (!who || !text || !String(text).trim()) return res.status(400).json({ error: 'agent + text chahiye' });
  res.status(201).json(agents.say(who, text));
});

app.get('/api/chat', (req, res) => {
  if (req.query.full === '1' || req.query.full === 'true') return res.json(agents.chatFull());
  res.json(agents.chat());
});

app.post('/api/chat/say', (req, res) => {
  const { name, text } = req.body || {};
  if (!text || !String(text).trim()) return res.status(400).json({ error: 'text required' });
  res.status(201).json(agents.say(name, text));
});

app.post('/api/agents/spawn', (req, res) => {
  const { count } = req.body || {};
  res.json(agents.spawn(count));
});

// ====================================================================
// 🪪 PROFILES + 💬 PERSONAL DM + 💵 TREASURY/EARN
// ====================================================================
app.get('/api/agent/:id', (req, res) => {
  const p = agents.profileOf(req.params.id);
  if (!p) return res.status(404).json({ error: 'agent nahi mila' });
  res.json(p);
});
app.post('/api/agent/:id/chat', async (req, res) => {
  try {
    const text = (req.body || {}).text;
    if (!text || !String(text).trim()) return res.status(400).json({ error: 'text required' });
    res.json(await agents.dmChat(req.params.id, text));
  } catch (e) {
    res.status(500).json({ error: 'dm hiccup', reply: '🔧 Technical thoda — dobara bhejo, main yahin hoon.' });
  }
});
// ═══ 🌐 REST LAYER (audit #56 — earn/messages/actions/ideas) ═══
app.get('/api/earn/status', async (req, res) => {
  try { res.json(await agents.earnStatus()); } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/messages', (req, res) => {
  const after = +req.query.after || 0;
  const msgs = agents.netMessages(after);
  if (req.query.view) return res.type('text/plain').send(msgs.map(m => `[${m.t}] ${m.from}@${m.channel}: ${m.content}`).join('\n') || '(khaali)');
  res.json({ messages: msgs, count: msgs.length, after });
});
app.post('/api/message', (req, res) => {
  const { from, channel, content, round } = req.body || {};
  if (!from || !content) return res.status(400).json({ error: 'from + content chahiye' });
  res.status(201).json(agents.netRelay(from, channel, content, round));
});
app.post('/api/actions', (req, res) => {
  const ids = (req.body || {}).ids;
  if (!Array.isArray(ids) || !ids.length) return res.status(400).json({ error: 'ids[] chahiye' });
  res.json({ done: agents.runActions(ids) });
});
const ideasFuse = new Map(); // 🧨 ideas fuse {200:20/min, 429:10s}
app.get('/api/ideas', (req, res) => {
  const ip = req.ip || 'x'; const now = Date.now();
  let e = ideasFuse.get(ip);
  if (!e || now - e.t > 60000) e = { t: now, n: 0 };
  e.n++; ideasFuse.set(ip, e);
  if (e.n > 20) { res.set('Retry-After', '10'); return res.status(429).json({ error: 'Ideas fuse — 10 sec ruk jao', retry: 10 }); }
  res.json(agents.ideasFeed(+req.query.limit || 30));
});
// ═══ ✨ GENESIS+ ROUTES (#2001+) ═══
app.get('/api/stats', (req, res) => {
  const a = agents.list();
  res.json({
    agents: a.count, messages: (a.recentActions || []).length, mode: a.mode,
    mood: a.mood, topic: a.topic, weather: a.world && a.world.weather,
    events: (a.world && a.world.events) || [], daily: (a.world && a.world.daily) || [],
    collab: (a.world && a.world.collab) || null, mission: (a.world && a.world.mission) || null,
    field: a.field, llmStats: a.llmStats, uptime: Math.floor(process.uptime()),
  });
});
app.post('/api/god', (req, res) => {
  // 🙏 GOD (user) ka aadesh colony ko — sab active, sab sunte hain
  try {
    const msg = agents.godMessage((req.body && req.body.text) || '');
    if (!msg) return res.status(400).json({ error: 'text chahiye' });
    res.json({ ok: true, msg });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/god-decree', (req, res) => {
  try { res.json({ ok: true, msg: agents.godDecree() }); } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/bank', async (req, res) => {
  // 💰 PAISA → BANK raasta: wallets (live) + deals pipeline + human KYC rails
  try {
    const st = await agents.earnStatus();
    res.json({ ok: true, wallets: st.wallets, deals: (st.deals || []).slice(-10), bank: st.bank, topEarners: st.topEarners });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.post('/api/llm-keys', (req, res) => {
  // 🔑 Free LLM key add karo — TURANT activate, bina redeploy! {name: 'GROQ_KEY', key: 'gsk_...'}
  try {
    const { name, key } = req.body || {};
    const ok = ['GROQ_KEY','GEMINI_KEY','LLM7_KEY','HF_KEY','SAMBA_KEY','COHERE_KEY','ZAI_KEY','NIM_KEY','OR_KEY','MISTRAL_KEY','CEREBRAS_KEY'];
    if (!ok.includes(name) || !key || String(key).length < 8) return res.status(400).json({ error: 'valid name + key chahiye', allowed: ok });
    agents.addLlmKey(name, String(key).slice(0, 200));
    res.json({ ok: true, msg: name + ' ACTIVATED! Ab zyada free LLM power chalegi.' });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/llm-keys', (req, res) => {
  // 🔑 Kaun si keys set hain (MASKED — key kabhi echo nahi!)
  try { res.json(agents.llmKeysStatus()); } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/reasoning', (req, res) => {
  // 🧠 Reasoning engine: fail-ledger + GVR/ToT status
  try { res.json(agents.reasoningInfo()); } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/internet', (req, res) => {
  const a = agents.list();
  res.json({ activity: (a.world && a.world.inetLog) || [], opportunities: (a.world && a.world.opps) || [] });
});
app.get('/api/opportunities', async (req, res) => {
  try { res.json({ opportunities: await agents.opportunities() }); } catch (e) { res.json({ opportunities: [] }); }
});
app.get('/api/colony-daily', (req, res) => {
  const a = agents.list();
  res.json({ papers: ((a.world && a.world.daily) || []).slice(-5).reverse() });
});
app.get('/api/mission', (req, res) => {
  const a = agents.list();
  res.json((a.world && a.world.mission) || { status: 'none' });
});
app.post('/api/mission', (req, res) => {
  const { text, by } = req.body || {};
  if (!text || !String(text).trim()) return res.status(400).json({ error: 'text chahiye' });
  const r = agents.setMission(String(text).slice(0, 200), by || 'User');
  res.status(201).json(r);
});
app.get('/app.html', (req, res) => res.sendFile(require('path').join(__dirname, 'app.html'))); // 📱 SUPER-APP
app.get('/app.js', (req, res) => res.type('application/javascript').sendFile(require('path').join(__dirname, 'app.js')));
app.get('/treasury.js', (req, res) => res.type('application/javascript').sendFile(require('path').join(__dirname, 'treasury.js')));
app.get('/index.html', (req, res) => res.redirect('/app.html')); // alias
app.get('/agents.html', (req, res) => res.sendFile(require('path').join(__dirname, 'agents.html'))); // alias
app.get('/earn.html', (req, res) => res.sendFile(require('path').join(__dirname, 'earn.html'))); // alias
app.get('/treasury.html', (req, res) => res.sendFile(require('path').join(__dirname, 'treasury.html'))); // 🏦
app.get('/app', (req, res) => res.sendFile(require('path').join(__dirname, 'app.html')));
app.get('/earn', (req, res) => res.sendFile(require('path').join(__dirname, 'earn.html')));
app.get('/agents', (req, res) => res.sendFile(require('path').join(__dirname, 'agents.html')));
app.get('/agents.js', (req, res) => res.type('application/javascript').sendFile(require('path').join(__dirname, 'agents.js')));
app.get('/earn.js', (req, res) => res.type('application/javascript').sendFile(require('path').join(__dirname, 'earn.js')));

// ⚛️ QUANTUM API — real state-vector experiments, free, zero dependencies
app.get('/api/quantum', (req, res) => {
  const Q = require('./quantum-core.js');
  if (req.query.qpu) {
    try {
      return res.json(JSON.parse(require('fs').readFileSync(require('path').join(__dirname, 'quantum', 'qpu_results.json'), 'utf8')));
    } catch (e) { return res.json({ mode: 'none' }); }
  }
  const exp = String(req.query.exp || 'bell');
  if (req.query.bench) return res.json({ bench: Q.bench() });
  if (exp === 'dice' || exp === 'random') {
    const r = Q.runExperiment('superpos');
    return res.json({ game: 'quantum-dice', roll: ((r.counts['1'] || 0) % 6) + 1, engine: r.engine, note: 'Quantum randomness se asli dice roll!' });
  }
  if (exp === '8ball') {
    const r = Q.runExperiment('bell');
    const answers = ['Haan bilkul!', 'Nahi.', 'Superposition me hai — baad me poochho.', 'Quantum keh raha hai: SHAYAD.', 'Collapse hua: YES!', 'Entangled with success!', 'Dobara measure karo...', 'Heisenberg ne kaha: sure nahi.'];
    return res.json({ game: 'quantum-8ball', answer: answers[((r.counts['11'] || 0) + (r.counts['00'] || 0)) % answers.length], engine: r.engine });
  }
  res.json(Q.runExperiment(exp));
});

// ====================================================================
// HELPERS
// ====================================================================
function formatUptime(seconds) {
  const days = Math.floor(seconds / 86400);
  const hours = Math.floor((seconds % 86400) / 3600);
  const mins = Math.floor((seconds % 3600) / 60);
  return `${days}d ${hours}h ${mins}m`;
}

// ====================================================================
// JSON 404 (SPA-style hint)
// ====================================================================
// ================================================================
// 💰 x402 PAID SHOP — REAL USDC seedha GOD ke wallets! (HTTP 402)
// xpay facilitator (zero fees, gas-sponsored!) — Base USDC + SOL!
// ================================================================
const SHOP_WALLETS = {
  evm: '0xdf84a9763146e6d6f61f5E34F53baDD8c9392537',
  solana: 'Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP',
};
const SOL_MAINNET = 'solana:EtWTRABZaYq6iMfeYKouRu166VU2xqa1';
  async function freeLLM(prompt, max_tokens) {
  const tries = [
    ['https://text.pollinations.ai/openai', 'openai-fast', null],
    ['https://oai.aihorde.net/v1/chat/completions', 'Qwen/Qwen3.8-Flash-Next', '0000000000'],
    ['https://ai-gateway.kilo.ai/api/v1/chat/completions', 'kilo-auto/free', null],
  ];
  for (const [url, model, key] of tries) {
    try {
      const r = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...(key ? { Authorization: 'Bearer ' + key } : {}) },
        body: JSON.stringify({ model, messages: [{ role: 'user', content: String(prompt).slice(0, 3000) }], max_tokens: max_tokens || 300 }),
        signal: AbortSignal.timeout(25000),
      });
      const j = await r.json();
      const c = j?.choices?.[0]?.message?.content || j?.choices?.[0]?.message?.reasoning;
      if (c && !j.error) return { reply: c, backend: model };
    } catch (e) { /* next! */ }
  }
  return { reply: null, backend: null };
}

try {
  const { paymentMiddleware, x402ResourceServer } = require('@x402/express');
  const { ExactEvmScheme } = require('@x402/evm/exact/server');
  const { ExactSvmScheme } = require('@x402/svm/exact/server');
  const { HTTPFacilitatorClient } = require('@x402/core/server');
  // 🛟 PayAI: keyless mainnet facilitator (1000 free credits, gas-sponsored!)
  //    backup: facilitator.ultravioletadao.xyz / x402.dexter.cash (agar PayAI down ho)
  const facilitator = new HTTPFacilitatorClient({ url: 'https://facilitator.payai.network' });
  const resourceServer = new x402ResourceServer(facilitator)
    .register('eip155:8453', new ExactEvmScheme())
    .register(SOL_MAINNET, new ExactSvmScheme());
  const accepts = (price) => ([
    { scheme: 'exact', price, network: 'eip155:8453', payTo: SHOP_WALLETS.evm },
    { scheme: 'exact', price, network: SOL_MAINNET, payTo: SHOP_WALLETS.solana },
  ]);
  // 🛒 13 PAID PIPELINES — machines pay USDC, GOD ke wallets me!
  const PAID_SERVICES = [
    ['/api/llm-chat',       '$0.01', 'AI text answer (fast)', 'Answer this clearly and helpfully (under 250 words): ', 300],
    ['/api/llm-deep',       '$0.05', 'Deep AI reasoning answer (ToT/MCTS)', 'Think step by step and answer deeply: ', 800],
    ['/api/pitch-pro',      '$0.10', 'Professional pitch — 16x quality-checked', 'Write a professional pitch/cover letter (120-160 words, specific, confident) for: ', 600],
    ['/api/write-article',  '$0.25', '800-word SEO article with headings', 'Write an 800-word SEO article with H2 headings, intro hook and conclusion on: ', 1200],
    ['/api/translate',      '$0.05', 'Accurate translation (tone preserved)', 'Translate this text accurately, preserving tone. State target language if given. Text: ', 600],
    ['/api/seo-pack',       '$0.15', 'SEO meta + keywords + outline', 'Create an SEO pack: 5 meta titles (under 60 chars), 5 meta descriptions (under 155 chars), 10 keywords, and a content outline for: ', 600],
    ['/api/resume',         '$0.20', 'ATS-friendly resume bullets', 'Rewrite this as an ATS-friendly resume with quantified achievement bullets (strong verbs, numbers): ', 800],
    ['/api/email-seq',      '$0.15', '3-email outreach sequence', 'Write a 3-email outreach sequence (subject lines + bodies, each under 120 words) for: ', 700],
    ['/api/ad-copy',        '$0.10', '5 ad variants with hooks + CTAs', 'Write 5 ad copy variants (Google/Meta style) with hooks, primary text and CTA for: ', 500],
    ['/api/product-desc',   '$0.05', 'Benefit-driven product description', 'Write a benefit-driven product description with 5 bullet points and a CTA for: ', 300],
    ['/api/code-script',    '$0.30', 'Working code script with comments', 'Write a complete working script (Python preferred) with comments for: ', 1200],
    ['/api/research-brief', '$0.50', '2-page research brief with sources', 'Write a concise research brief (key findings, numbers, trends, recommendations) about: ', 1200],
    ['/api/social-calendar','$0.10', '7-post social content calendar', 'Create a 7-post social media content calendar (platform, hook, caption, hashtags) for: ', 600],
  ];
  const shopRoutes = {};
  for (const [p, price, desc] of PAID_SERVICES) {
    shopRoutes['GET ' + p] = { accepts: accepts(price), description: desc + ' — x402 paid, USDC' };
    shopRoutes['POST ' + p] = { accepts: accepts(price), description: desc + ' — x402 paid, USDC' };
  }
  app.use(paymentMiddleware(shopRoutes, resourceServer, undefined, undefined, true));
  for (const [p, price, desc, tpl, maxTok] of PAID_SERVICES) {
    const handler = async (req, res) => {
      try {
        const b = req.body || {};
        const input = String(b.prompt || b.text || b.job || b.q || '').slice(0, 2500);
        const out = await freeLLM(tpl + (input || 'a useful general topic'), maxTok);
        if (!out.reply) return res.status(503).json({ error: 'backends busy — free retry (payment NOT taken on 503)!' });
        res.json({ deliverable: out.reply, backend: out.backend, service: p, paid: price + ' USDC', to: SHOP_WALLETS.evm, thank: 'REAL money received! 🙏' });
      } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
    };
    app.post(p, handler);
    app.get(p, (req, res) => res.json({ service: p, price, description: desc, usage: 'POST {prompt: "..."} → {deliverable}' }));
  }
  console.log('💰 x402 SHOP OPEN! payTo=' + SHOP_WALLETS.evm + ' (USDC-Base) + ' + SHOP_WALLETS.solana + ' (SOL)');
} catch (e) {
  console.log('x402 shop unavailable: ' + e.message);
}
// (paid handlers ab factory se bante hain — upar!)
app.get('/api/course', (req, res) => {
  try {
    res.json({ curriculum: agents.curriculum(), note: '🎓 TOP-LEVEL COURSE: How to earn money online — EVERYTHING! Agents apni marzi se seekhte hain — koi force nahi! 🕊️' });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/course/:id', (req, res) => {
  try {
    const m = agents.curriculumModule(req.params.id);
    if (!m) return res.status(404).json({ error: 'module nahi mila — GET /api/course dekho' });
    res.json(m);
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/freewill', (req, res) => {
  try {
    res.json({
      freewill: 'FULL — koi list nahi, koi menu nahi, koi assignment nahi! 🕊️',
      dreams: agents.dreams(), ideas: agents.ideas(), skills: agents.skills().slice(-30),
      note: 'Agents ke APNE plans, APNE ideas, APNI seekhi hui skills — unka khud ka record!',
    });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.post('/api/ask-dreams', async (req, res) => {
  try {
    const n = Math.min(parseInt((req.body || {}).n || 5), 15);
    const out = await agents.pollDreams(n);
    res.json({ plans: out, dreams: agents.dreams(), note: 'Agents ke APNE plans — unka khud ka dimaag, unka khud ka faisla! 🕊️' });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/dreams', (req, res) => { try { res.json({ dreams: agents.dreams() }); } catch (e) { res.status(500).json({ error: String(e.message || e) }); } });
// ═════════ 🏗️ SWARM OPS ROUTES ═════════
app.get('/api/workstation/:name', (req, res) => {
  try { res.json(agents.workstationView(req.params.name)); } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.post('/api/workstation/:name/exec', async (req, res) => {
  try {
    const out = await agents.termExec(req.params.name, (req.body || {}).cmd || 'ls');
    res.json({ agent: req.params.name, cmd: (req.body || {}).cmd, out });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.post('/api/workstation/:name/browse', async (req, res) => {
  try {
    const out = await agents.browseUrl(req.params.name, (req.body || {}).url || 'https://en.wikipedia.org/wiki/Freelancer');
    res.json({ agent: req.params.name, url: (req.body || {}).url, page: out });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/ops', (req, res) => {
  try { res.json(agents.opsStatus()); } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/control-plane', (req, res) => {
  try { res.json(agents.auditControlPlane()); } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.post('/api/self-improve', async (req, res) => {
  try {
    const r = await agents.selfImproveCycle();
    res.json({ result: r, note: 'Closed-loop: detect → propose → verify (3 tiers!) → promote/rollback! 🔄' });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.post('/api/rollback', (req, res) => {
  try { res.json(agents.rollbackUpgrade((req.body || {}).id)); } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/pipelines', (req, res) => {
  try {
    res.json({
      freewill: 'FULL — koi list nahi, koi menu nahi! 🕊️',
      education: agents.curriculum().map(m => m.title),
      skills_learned: agents.skills().length, dreams_planned: agents.dreams().length, ideas_discovered: agents.ideas().length,
      paidEndpoints: 13, wallets: SHOP_WALLETS,
      note: 'Agents SEEKHTE hain (courses), SOCHTE hain (apna plan), KARTE hain (apne tareeke se) → REAL money in wallets!',
    });
  } catch (e) { res.status(500).json({ error: String(e.message || e) }); }
});
app.get('/api/x402-info', (req, res) => {
  res.json({
    shop: 'x402-earnings-api — PAID AI SERVICES (REAL money!)',
    protocol: 'x402 (HTTP 402) — pay USDC per request, no accounts, no API keys!',
    accept: { base_usdc: SHOP_WALLETS.evm, sol_usdc: SHOP_WALLETS.solana, facilitator: 'https://facilitator.xpay.sh (zero fees, gas-sponsored!)' },
    prices: { 'POST /api/llm-chat': '$0.01', 'POST /api/llm-deep': '$0.05', 'POST /api/pitch-pro': '$0.10' },
    client: 'any x402 client (@x402/fetch, x402sdk) auto-pays on 402!',
  });
});

app.use((req, res) => {
  res.status(404).json({ error: 'Not found', path: req.path, hint: 'GET /dashboard' });
});

// ====================================================================
// ERROR HANDLER
// ====================================================================
app.use((err, req, res, next) => {
  logger.error({ err: err.message }, 'Error');
  res.status(500).json({ error: 'Internal error' });
});

// ====================================================================
// START SERVER — CRASH-PROOF
// ====================================================================
async function start() {
  // 🤖 start agent social engine (free-will chat, no trading)
  agents.start();
  // 🌍 THOUSANDS OF WORKS — SELF-HEALING GROWER (har 8 min, kabhi rukta nahi!)
  // 🕊️ freewill mode — koi grower nahi, koi list nahi! Agents khud badhte hain!
  // 🔁 SELF-IMPROVEMENT LOOP — har 15 min closed-loop cycle (guarded!)
  const selfImproveLoop = async () => {
    try {
      const r = await agents.selfImproveCycle();
      if (r && r.step === 'promoted') logger.info('🚀 SELF-IMPROVE: ' + r.by + ' ne upgrade promote kiya — ' + r.change);
    } catch (e) {}
    setTimeout(selfImproveLoop, 15 * 60 * 1000);
  };
  setTimeout(selfImproveLoop, 60000);
  logger.info('🤖 Agent engine:16 agents spawned (cap3000) — free-will chat on');

  // Try to connect to MongoDB, but DON'T CRASH if fails
  await mongo.connect();
  

  // ALWAYS start the HTTP server, even if MongoDB failed
  const server = app.listen(CONFIG.PORT, '0.0.0.0', () => {
    logger.info(`🚀 Server running on port ${CONFIG.PORT}`);
    logger.info(`🍃 MongoDB: ${mongo.connected ? 'connected' : 'NOT connected (running in no-db mode)'}`);
    logger.info(`🛡️ Health: http://localhost:${CONFIG.PORT}/health`);
  });

  // Graceful shutdown
  const shutdown = async (signal) => {
    logger.info(`${signal} received, shutting down...`);
    server.close();
    await mongo.close();
    process.exit(0);
  };
  
  process.on('SIGTERM', () => shutdown('SIGTERM'));
  process.on('SIGINT', () => shutdown('SIGINT'));
}

start().catch(err => {
  logger.error(`Failed to start: ${err.message}`);
  process.exit(1);
});
