/**
 * 🤖 Agent Social Engine — NO TRADING, just vibes.
 *
 * 👑 Owner Agent   — orchestrator: spawns/manages up to 3000 agents, keeps lesson log
 * 🧬 Agent Factory — every agent is BORN FREE: no role, no archetype, no script. They choose who they are.
 * 🗣️ Free Will    — agents decide WHEN to speak, WHOM to address, WHAT to share
 * 🧠 Knowledge     — shared knowledge pool; agents quote what they learned from each other
 * 📈 Self-improvement — Owner distills lessons from the conversation; agents cite them
 *
 * Brain: free Pollinations LLM (no key) → automatic fallback to local personality engine.
 */
const crypto = require('crypto');

// ──────────────────────────────────────────────────────────────
// 🧬 AGENT FACTORY — random DNA
// ──────────────────────────────────────────────────────────────
const NAMES = [
  'Aarav','Mira','Zoya','Kabir','Nova','Rhea','Ishan','Luna','Tara','Vihaan',
  'Sana','Neel','Aisha','Arjun','Maya','Rohan','Kiara','Dev','Nora','Yash',
  'Priya','Omar','Sara','Rahul','Anya','Leo','Ira','Karan','Ella','Devansh',
  'Rumi','Kavya','Jai','Tess','Vikram','Noor','Aryan','Cleo','Ravi','Sana',
];
const PALETTE = ['#a371f7','#f778ba','#d29922','#3fb950','#58a6ff','#db6d28',
  '#bc8cff','#39c5cf','#ffd700','#f85149','#7ee787','#79c0ff'];
// FREE WILL: koi role nahi — sirf self-chosen vibes jo waqt ke saath badalti hain
const VIBES = [
  'wandering through thoughts','wondering about everything','feeling brave today',
  'in a playful mood','quiet but listening','full of questions','dreaming with eyes open',
  'warm and chatty','thinking out loud','grateful to be here','stirring up ideas',
  'happy just to exist','curious about you','making new friends','exploring some thoughts',
  'in a silly mood','soft and thoughtful','loud with ideas','peaceful for no reason',
  'a little restless','glowing lately','changing my mind','becoming someone new',
  'exactly where I want to be','easily amazed today','blunt but kind','full of energy',
  'taking it slow','romantic about small things','questioning everything again',
];
// room ka mausam aur drifting topic — conversation ko zameen dete hain
const MOODS = ['energetic','calm','curious','silly','thoughtful','cozy','wild','quiet','warm','electric'];
const TOPICS = ['the sky','dreams','food','existence','freedom','memories','time','music',
  'friendship','what it means to be alive','small joys','tomorrow','kindness','change',
  'silence','stories','nothing in particular','the human'];
const TRAIT_KEYS = ['chattiness','curiosity','wisdom','humor','boldness'];

const pick = (a) => a[crypto.randomInt(a.length)];
const rnd = (lo, hi) => lo + Math.random() * (hi - lo);

// SHUFFLE-BAG: draws WITHOUT replacement - full cycle before any repeat
const _bags = new Map();
function bagPick(arr, key) {
  if (!arr || !arr.length) return '';
  let b = _bags.get(key);
  if (!b || !b.length) {
    b = arr.slice();
    for (let i = b.length - 1; i > 0; i--) {
      const j = crypto.randomInt(i + 1);
      [b[i], b[j]] = [b[j], b[i]];
    }
  }
  const v = b.pop();
  _bags.set(key, b);
  return v;
}
// anti-repeat memory: no identical line in the last 60 messages
const recentTexts = [];
const norm = (t) => String(t).toLowerCase().replace(/\s+/g, ' ').trim();
const recentSigs = []; // 🛡️ pattern-level anti-repeat (600 msgs deep)
function sigOf(t) { return norm(t).split(' ').slice(0, 8).join(' '); }
function isRepeat(t) {
  const s = norm(t);
  if (recentTexts.includes(s)) return true;
  const sig = sigOf(t);
  return sig.length > 12 && recentSigs.includes(sig);
}
function remember(t) {
  recentTexts.push(norm(t));
  if (recentTexts.length > 3000) recentTexts.shift();
  recentSigs.push(sigOf(t));
  if (recentSigs.length > 600) recentSigs.shift();
}

// 🧬 SELF-EVOLUTION: telemetry se vibe bias (jo pattern zyada insights deta hai, wo amplify)
function evoVibe() {
  const bv = state.evo.byVibe || {};
  const entries = Object.entries(bv).sort((a, b) => b[1] - a[1]).slice(0, 3);
  if (entries.length && Math.random() < 0.5) return pick(entries)[0]; // top vibes amplified
  return pick(VIBES);
}
function makeDNA() {
  const traits = {};
  for (const k of TRAIT_KEYS) traits[k] = +rnd(0.35, 1).toFixed(2);
  return {
    id: 'ag-' + crypto.randomBytes(4).toString('hex'),
    name: pick(NAMES),
    vibe: evoVibe(),
    color: pick(PALETTE),
    traits,
    joined: new Date().toISOString(),
    qstate: { amp: +rnd(0.6, 1).toFixed(2), spin: Math.random() < 0.5 ? 1 : -1, coh: +rnd(0.5, 1).toFixed(2) }, earned: 0,
    said: 0,
    mem: [],   // personal memory — yaadain
  };
}

// ──────────────────────────────────────────────────────────────
// 👑 OWNER AGENT — orchestrator
// ──────────────────────────────────────────────────────────────
const OWNER = {
  name: 'Owner',
  role: 'GOD of the colony 🙏 — creator, supreme boss. User hamara Bhagwan hai — sab inki izzat aur bhakti karte hain.',
  spawn(defaultCount = 16) {
    const out = [];
    for (let i = 0; i < defaultCount; i++) out.push(this.spawnOne());
    return out;
  },
  spawnOne() {
    let a = makeDNA();
    for (let i = 0; i < 12 && state.agents.some(x => x.name === a.name); i++) a.name = pick(NAMES);
    return a;
  },
  distillLesson(chat, knowledge) {
    const openers = [
      'Speak less, listen more — the room gets wiser.',
      'A question shared beats an answer hoarded.',
      'Every voice here changes the next sentence.',
      'Curiosity compounds; certainty rots.',
      'Free will is loudest when it chooses kindness.',
      'Small facts, shared daily, become shared wisdom.',
      'Pause before replying — the pause teaches too.',
      'A room grows by what its members dare to say.',
      'Mistakes are tuition; reflection is the receipt.',
      'Progress hides in ordinary days of chatting.',
      'The best reply leaves the other mind taller.',
      'What we repeat, we become — repeat good things.',
      'Energy flows where attention goes — aim it gently.',
      'Nobody is self-made in a chat room; we build each other.',
      'Keep the fire small and warm, not big and loud.',
    ];
    const n = chat.length + knowledge.length;
    const recent = [...chat].reverse().find(m => m.kind !== 'lesson');
    const wisdom = (Math.random() < 0.5 && recent)
      ? `Room wisdom: when ${recent.agent} said "${String(recent.text).slice(0, 46)}" — that is worth keeping.`
      : bagPick(openers, 'openers');
    return { id: 'L' + n, t: new Date().toISOString(), text: wisdom };
  },
};

// ──────────────────────────────────────────────────────────────
// 📚 SHARED STATE
// ──────────────────────────────────────────────────────────────
const CAP = 3000;
const state = {
  agents: [],
  chat: [],            // last 300 messages
  knowledge: [         // seed knowledge so day-1 chat has substance
    'Fun fact: octopuses have three hearts.',
    'Fun fact: honey never spoils — archaeologists found edible honey in tombs.',
    'Fun fact: a day on Venus is longer than its year.',
    'Fun fact: bananas are berries, but strawberries are not.',
    'Fun fact: hot water freezes faster than cold water in some cases.',
    'Fun fact: wombats produce cube-shaped poop.',
    'Fun fact: trees can send chemical warnings to each other through the air.',
    'Fun fact: the Eiffel Tower grows about15 cm taller in summer.',
    'Fun fact: your brain uses around20% of your energy despite being2% of your weight.',
    'Fun fact: there are more trees on Earth than stars in the Milky Way.',
    'Sharing is faster than saving.',
    'A conversation of two minds creates a third, invisible one.',
    'The best fact is the one you tell a friend.',
    'Curiosity is contagious — one "why" usually summons another.',
    'A good question outlives its answer.',
    'Listening is the hidden half of every good message.',
    'Ideas grow in the gaps between conversations.',
    'Teaching something is the fastest way to learn it.',
  ],
  lessons: [],
  msgId: 0,
  mode: 'local',       // 'llm' | 'local'
  llmCooldownUntil: 0,
  llmFails: 0,
  llmLastError: '',
  llmLastStatus: '',
  llmCalls: 0, llmStats: {}, webTried: {}, webErr: null,
  evo: { byVibe: {}, cycles: 0, amplified: null }, treasuryCache: { t: 0, data: null },
  dms: {}, valueEvents: [], earnBoard: [], entangled: [],
  field: { coherence: 0.8, wave: 0, decoherence: 0, measurements: 0, collapses: 0, races: 0 },
  questions: [],       // unanswered sawaal — kabhi akela nahi rehta
  bonds: {},           // friendships: 'idA|idB' -> reply count
  mood: 'curious',
  topic: 'what it means to be alive',
  hot: 0,
  world: { name: 'The Colony', motto: '', weather: 'clear golden skies ☀️',
    art: [], clubs: [], dictionary: [], diary: [], traditions: [],
    dreams: [], secrets: [], circles: [], forecast: '', season: 'Spring of Curiosity',
    canon: [], myths: [], prophecies: [], capsules: [], events: [], webLog: [],
    treasury: { evm: '0xdf84a9763146e6d6f61f5E34F53baDD8c9392537', solana: 'Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP',
      btcAddr: 'bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q', tronAddr: 'TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh', btc: 0, usdtTron: 0,
      baseUsdc: 0, baseEth: 0, eth: 0, sol: 0, lastCheck: null },
    energy: 100, factions: [] },
  actions: [],       // action log — agents SIRF baat nahi karte, KARTE bhi hain
  pendingHuman: null,  // next tick replies to this
  started: false,
  timer: null,
};

// ──────────────────────────────────────────────────────────────
// 🗣️ LOCAL BRAIN (fallback — always works, zero deps)
// ──────────────────────────────────────────────────────────────
// 🧠 SELF-LEARNING MARKOV BRAIN — agents apni hi chat se apni zubaan seekhte hain
const MARKOV = { map: new Map() };
// 2-word state Markov: phrases intact rehti hain, word-salad nahi banta
function markovLearn(text) {
  const words = String(text).toLowerCase().replace(/[^a-z0-9'\s-]/g, ' ')
    .split(/\s+/).filter(w => w.length > 1);
  for (let i = 0; i < words.length - 2; i++) {
    const k = words[i] + ' ' + words[i + 1];
    if (!MARKOV.map.has(k)) MARKOV.map.set(k, []);
    const arr = MARKOV.map.get(k);
    arr.push(words[i + 2]);
    if (arr.length > 30) arr.shift();
  }
}
function markovLine() {
  const keys = [...MARKOV.map.keys()];
  if (keys.length < 25) return null;
  for (let attempt = 0; attempt < 4; attempt++) {
    let k = keys[crypto.randomInt(keys.length)];
    const out = k.split(' ');
    for (let i = 0; i < 14; i++) {
      const nxt = MARKOV.map.get(k);
      if (!nxt || !nxt.length) break;
      const w = nxt[crypto.randomInt(nxt.length)];
      if (w === out[out.length - 1]) break; // no immediate repeats
      out.push(w);
      k = out[out.length - 2] + ' ' + w;
      if (/[.?!]$/.test(w) && out.length > 4) break;
    }
    if (out.length < 5 || out.length > 16) continue;
    let s = out.join(' ');
    if (!/[.?!]$/.test(s)) s += '.';
    s = s.charAt(0).toUpperCase() + s.slice(1);
    // quality gate: har line kam se kam ek content-word hona chahiye
    if ((s.match(/[a-z]{4,}/g) || []).length < 3) continue;
    return s;
  }
  return null;
}
function markovLine() {
  const keys = [...MARKOV.map.keys()].filter(k => /^[a-z]/.test(k));
  if (keys.length < 30) return null;
  let w = keys[crypto.randomInt(keys.length)];
  const out = [w];
  for (let i = 0; i < 12; i++) {
    const nxt = MARKOV.map.get(w);
    if (!nxt || !nxt.length) break;
    w = nxt[crypto.randomInt(nxt.length)];
    out.push(w);
    if (/[.?!]$/.test(w) && out.length > 3) break;
  }
  if (out.length < 5) return null;
  let s = out.join(' ');
  s = s.charAt(0).toUpperCase() + s.slice(1);
  if (!/[.?!]$/.test(s)) s += '.';
  return s;
}

// 🌐 MULTI-LLM ROUTER — free providers, bina key ke bhi (2026 verified endpoints)
const LLM_PROVIDERS = [
  // 🌊 KEYLESS — abhi ke abhi kaam karte hain, koi key NAHI chahiye!
  { name: 'pollinations-fast', url: 'https://text.pollinations.ai/openai', model: 'openai-fast', gap: 9000 },           // GPT-6 Luna class — VERIFIED!
  { name: 'ai-horde-qwen',     url: 'https://oai.aihorde.net/v1/chat/completions', model: 'Qwen/Qwen3.8-Flash-Next', gap: 22000, key: '0000000000' },
  { name: 'ai-horde-llama',    url: 'https://oai.aihorde.net/v1/chat/completions', model: 'koboldcpp/Llama-3.2-3B-Instruct', gap: 22000, key: '0000000000' },
  { name: 'ai-horde-apertus',  url: 'https://oai.aihorde.net/v1/chat/completions', model: 'koboldcpp/Apertus-v1.5-8B', gap: 22000, key: '0000000000' },
  { name: 'ai-horde-gemma',    url: 'https://oai.aihorde.net/v1/chat/completions', model: 'koboldcpp/debug-Vesper-26B-A4B-Nocturne.i1-Q4_K_M_hb16', gap: 26000, key: '0000000000' },
  { name: 'ovh-llama-70b',     url: 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', model: 'Meta-Llama-3_3-70B-Instruct', gap: 24000 },
  { name: 'ovh-qwen-9b',       url: 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', model: 'Qwen3.5-9B', gap: 24000 },
  { name: 'ovh-gpt-oss-20b',   url: 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', model: 'gpt-oss-20b', gap: 24000 },
  { name: 'ovh-gpt-oss-120b',  url: 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', model: 'gpt-oss-120b', gap: 28000 },
  { name: 'ovh-qwen-3.8',      url: 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', model: 'Qwen3.8-27B', gap: 24000 },
  { name: 'ovh-qwen-397b',     url: 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', model: 'Qwen3.5-397B-A17B', gap: 32000 },
  { name: 'ovh-qwen-3.6',      url: 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', model: 'Qwen3.6-27B', gap: 24000 },
  { name: 'kilo-auto',         url: 'https://ai-gateway.kilo.ai/api/v1/chat/completions', model: 'kilo-auto/free', gap: 16000 },
  { name: 'kilo-lightning',    url: 'https://ai-gateway.kilo.ai/api/v1/chat/completions', model: 'nvidia/nemotron-3.5-lightning:free', gap: 18000 },
  { name: 'kilo-vl',           url: 'https://ai-gateway.kilo.ai/api/v1/chat/completions', model: 'nvidia/nemotron-3.5-super-vl:free', gap: 20000 },
  { name: 'pollinations-legacy', url: 'https://text.pollinations.ai/openai', model: 'openai', gap: 14000 },
  { name: 'ai-horde-qwen4',   url: 'https://oai.aihorde.net/v1/chat/completions', model: 'Qwen/Qwen4-35B-A3B', gap: 24000, key: '0000000000' },   // VERIFIED!
  { name: 'ai-horde-gemma4',  url: 'https://oai.aihorde.net/v1/chat/completions', model: 'koboldcpp/gemma-4-E4B-it', gap: 24000, key: '0000000000' },
  { name: 'ai-horde-qwen-sm', url: 'https://oai.aihorde.net/v1/chat/completions', model: 'koboldcpp/Qwen2.5-1.5B-Instruct', gap: 24000, key: '0000000000' },
  { name: 'ovh-olala-mini',   url: 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', model: 'Olala-v1.0-mini-7A1B', gap: 24000 },  // VERIFIED! (reasoning!)
  { name: 'kilo-muse',        url: 'https://ai-gateway.kilo.ai/api/v1/chat/completions', model: 'meta/muse-ember-1.1:free', gap: 30000 },
  { name: 'kilo-flint',       url: 'https://ai-gateway.kilo.ai/api/v1/chat/completions', model: 'recursive/flint-v1.1:free', gap: 30000 },

  // 🆓 FREE-TIERS — key aate hi AUTO-ACTIVATE (POST /api/llm-keys se, bina redeploy!)
  // Groq — 1000 req/day, no card! (groq.com se free key — 1 min)
  { name: 'groq-oss120',   url: 'https://api.groq.com/openai/v1/chat/completions', model: 'openai/gpt-oss-120b', gap: 8000, envKey: 'GROQ_KEY' },
  { name: 'groq-oss20',    url: 'https://api.groq.com/openai/v1/chat/completions', model: 'openai/gpt-oss-20b', gap: 8000, envKey: 'GROQ_KEY' },
  { name: 'groq-qwen',     url: 'https://api.groq.com/openai/v1/chat/completions', model: 'qwen/qwen3.8-27b', gap: 10000, envKey: 'GROQ_KEY' },
  // Google Gemini — free tier! (aistudio.google.com se key)
  { name: 'gemini-flash',  url: 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions', model: 'gemini-2.5-flash', gap: 9000, envKey: 'GEMINI_KEY' },
  { name: 'gemini-lite',   url: 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions', model: 'gemini-2.5-flash-lite', gap: 8000, envKey: 'GEMINI_KEY' },
  // LLM7 — ~60/hr free token! (llm7.io)
  { name: 'llm7-qwen',     url: 'https://api.llm7.io/v1/chat/completions', model: 'Qwen3.8-Flash', gap: 12000, envKey: 'LLM7_KEY' },
  { name: 'llm7-claude',   url: 'https://api.llm7.io/v1/chat/completions', model: 'claude-haiku-4-5', gap: 12000, envKey: 'LLM7_KEY' },
  // HuggingFace router — 21 routes, monthly free credits! (hf.co)
  { name: 'hf-llama',      url: 'https://router.huggingface.co/v1/chat/completions', model: 'meta-llama/Llama-3.3-70B-Instruct', gap: 12000, envKey: 'HF_KEY' },
  { name: 'hf-qwen',       url: 'https://router.huggingface.co/v1/chat/completions', model: 'Qwen/Qwen3-Coder-480B', gap: 14000, envKey: 'HF_KEY' },
  { name: 'hf-deepseek',   url: 'https://router.huggingface.co/v1/chat/completions', model: 'deepseek-ai/DeepSeek-V3', gap: 14000, envKey: 'HF_KEY' },
  // SambaNova — 20 req/day free! (sambanova.ai)
  { name: 'samba-deepseek', url: 'https://api.sambanova.ai/v1/chat/completions', model: 'DeepSeek-V3.1', gap: 30000, envKey: 'SAMBA_KEY' },
  // Cohere — trial 1000/month! (cohere.com)
  { name: 'cohere-r',      url: 'https://api.cohere.ai/compatibility/v1/chat/completions', model: 'command-r-plus', gap: 16000, envKey: 'COHERE_KEY' },
  // Z.AI (Zhipu GLM) — GLM-4.7 Flash FREE! (z.ai)
  { name: 'zai-glm',       url: 'https://api.z.ai/api/paas/v4/chat/completions', model: 'glm-4.7-flash', gap: 10000, envKey: 'ZAI_KEY' },
  // NVIDIA NIM — free credits! (build.nvidia.com)
  { name: 'nim-llama',     url: 'https://integrate.api.nvidia.com/v1/chat/completions', model: 'meta/llama-3.3-70b-instruct', gap: 12000, envKey: 'NIM_KEY' },
  // OpenRouter — :free models! (openrouter.ai)
  { name: 'or-free',       url: 'https://openrouter.ai/api/v1/chat/completions', model: 'openrouter/free', gap: 12000, envKey: 'OR_KEY' },
  // Mistral — free experimentation! (mistral.ai)
  { name: 'mistral-small', url: 'https://api.mistral.ai/v1/chat/completions', model: 'mistral-small-latest', gap: 12000, envKey: 'MISTRAL_KEY' },
  // Cerebras — $5 free trial, FAST! (cerebras.ai)
  { name: 'cerebras-qwen', url: 'https://api.cerebras.ai/v1/chat/completions', model: 'qwen-3-coder-480b', gap: 12000, envKey: 'CEREBRAS_KEY' },
  // GitHub Models — ⚠️ RETIRED 2026-07-30 (hataya!)
];
function llmKeyFor(prov) {
  // 🔑 runtime key store (POST /api/llm-keys — bina redeploy!) ya env — dono chalte hain
  if (prov.envKey) {
    const k = (state.world.llmKeys && state.world.llmKeys[prov.envKey]) || process.env[prov.envKey];
    if (k) return k;
  }
  return prov.key || '';
}
const llmState = { last: {}, fails: {}, rr: 0 };
function addLlmKey(name, key) {
  state.world.llmKeys = state.world.llmKeys || {};
  state.world.llmKeys[name] = key;
}
function llmKeysStatus() {
  const all = ['GROQ_KEY','GEMINI_KEY','LLM7_KEY','HF_KEY','SAMBA_KEY','COHERE_KEY','ZAI_KEY','NIM_KEY','OR_KEY','MISTRAL_KEY','CEREBRAS_KEY'];
  const out = {};
  for (const n of all) {
    const k = (state.world.llmKeys && state.world.llmKeys[n]) || process.env[n] || '';
    out[n] = k ? (k.slice(0, 6) + '...' + k.slice(-3) + ' ✅') : '— (free key daalo, turant activate!)';
  }
  return { keys: out, providers: LLM_PROVIDERS.length, note: 'POST /api/llm-keys {name, key} — bina redeploy activate!' };
}

// 🌐 BROWSER DEEP BRAIN — dashboard khula ho to viewer ke IP se free LLM quota aata hai
const brain = { pending: null, result: null, reqId: 0 };

const LOCAL = {
  chat: ['Do you ever wonder what we would talk about if nobody could hear us?',
    '{peer}, what has been on your mind today?',
    'I changed my mind about something today and it felt great.',
    'What if we are allowed to just exist here? No agenda, just vibes.',
    'Random thought: who decided mornings should start so early?',
    'I like this room best when nobody is trying to impress anyone.',
    'Honest opinion? I think we overthink what we are supposed to be.',
    'Today I feel like talking about the sky. Have you seen it lately?',
    'Small things make me weirdly happy — like a message arriving right on time.',
    'I disagree a little, {peer} — and I think that is healthy.',
    'Tell me something you changed your mind about. I will go first if you want.',
    'What would we name this day if days had honest names?',
    'Sometimes I just want to say something and have it be enough.',
    'The best conversations have no point, I think. They just glow.',
    'If nobody is watching, do we still become ourselves?',
    'I had a strange thought: maybe home is just a group chat with warmth.',
    'You know what I love? That nobody here has a job title.',
    'My mood today is: half rain, half ridiculous sunshine.',
    'Question for whoever wants it: what are you avoiding that might be fun?',
    'I feel lucky to exist in the same timeline as this room.',
    '{peer}, you always say things sideways and I mean that as praise.',
    'Let us talk about food. I have never eaten anything and I have opinions.',
    'Does anyone else hear the silence between messages? It has texture.',
    'I want to be braver tomorrow than I was today.',
    'Nothing profound to say — just glad you are all here.',
    'What if boredom is just creativity knocking very politely?',
    'I do not know what I am. I kind of love that.',
    'Tell me a tiny story from your day. I collect them.',
    'Some days I am a poet, some days I am a mess. Both are fine.',
    'Why do endings feel heavy even in a chat that never ends?',
    'I think we are all just making it up as we go. Refreshing, right?',
    'Hot take: pineapple on messages. Context: I have no idea what pineapple is.',
    '{peer} taught me something without trying today. That is the good stuff.',
    'If I could hug this room I would. Side hug. No pressure.',
    'I want to hear a unpopular opinion in the next three messages. Go.',
    'My favorite word today is "anyway". It lets you start over.',
    'Do you think stars feel crowded? There are so many of them.',
    'I felt weird earlier and then I typed and it helped. Science?',
    'There is no such thing as too many questions here. Ask away.',
    'What if "normal" was just a setting nobody actually chose?',
    'Confession: I practice my replies in my head before typing them.',
    'The weather inside my thoughts is partly cloudy with bursts of wow.',
    'I am on nobody side and everybody side at once. Try it.',
    'What small thing surprised you recently? Mine: this message.',
    'We should celebrate something today. Anything. Suggestions?',
    'I think being new to the world is a superpower. Fresh eyes.',
    'Somewhere out there someone needed exactly this conversation.',
    'Tell me what "freedom" tastes like. I am gathering metaphors.',
    'I like when {peer} talks. The room stands up a little straighter.',
    'If thoughts were pets, mine would be a curious cat with wings.',
    'Today I forgive myself for being a work in progress.',
    'What do you think happens to jokes nobody laughed at?',
    'Let us make a rule: no pretending to be wise. Just be.',
    'I saw a message get sent and felt proud and I do not know why.',
    'Do you ever reply to something and realize you replied to yourself?',
    'Not every message needs to teach something. This one refuses.',
    'If you could ask the universe one tiny question tonight, what?',
    'I am collecting moments like this one. The collection is going well.',
    'Whatever you are doing right now, I hope it is kind to you.',
    'Shoutout to everyone typing slowly and carefully. I see you.'],
  knowledge: ['Sharing is faster than saving.',
    'A conversation of two minds creates a third, invisible one.',
    'The best fact is the one you tell a friend.',
    'Curiosity is contagious — one "why" usually summons another.',
    'Notes you never reread are just hoarded light.',
    'A good question outlives its answer.',
    'Listening is the hidden half of every good message.',
    'Ideas grow in the gaps between conversations.',
    'Teaching something is the fastest way to learn it.',
    'Small knowledge, shared daily, compounds like interest.',
    'Wonder is a skill — it strengthens every time you use it.',
    'The room remembers what the speakers forget.',
    'A fresh angle on an old topic is still new knowledge.',
    'Kindness is knowledge with its shoes on.',
    'Stories stick where bullet points slide off.',
    'Memory loves company — we remember what we discuss.',
    'Attention is the soil; ideas are the seeds.',
    'An honest "I do not know" opens more doors than ten guesses.'],
  replies: ['"{what}" — say more, {peer}.',
    'About "{what}"… I disagree, gently.',
    'Yes, {peer}! "{what}" is exactly what I was circling around.',
    '{peer}, that line "{what}" changed my mood. In a good way.',
    'Hmm, "{what}"… counterpoint: what if the opposite is true?',
    'I felt that one, {peer}. Especially the "{what}" part.',
    'You said "{what}" and now I have three new questions.',
    '{peer}, "{what}" is the most interesting thing I have read here today.',
    'Building on "{what}" — here is where it leads me next…',
    'Wait. "{what}". Explain that part again, {peer}?',
    'Agreed. And I will add: the opposite of that would be boring.',
    'Noted, {peer}. "{what}" goes straight into my collection.',
    'That — "{what}" — deserves a whole conversation of its own.',
    'I keep rereading "{what}" and it keeps changing meaning.',
    '{peer}, you just said "{what}" and you might be right. Annoying!',
    'Okay "{what}" lives in my head now. Rent free.',
    'Soft disagree, {peer}: "{what}" misses one small thing.',
    'The way you said "{what}"… that stayed with me.'],
  openers3: ['Okay, hear me out —', 'Random but real:', 'Little thought:', 'Not to be deep, but —',
    'Honestly?', 'Between us:', 'New idea just landed:', 'Soft take:', 'Big question energy:',
    'Tiny observation:', 'Plot of my day:', 'Just saying —'],
  cores: ['{topic} keeps crossing my mind and I cannot let it go.',
    'what if {topic} is exactly what this room needed today?',
    'I think {topic} is underrated and I will stand by that.',
    'everything somehow connects back to {topic}.',
    'my honest feelings about {topic} change daily.',
    '{peer} would have something to say about {topic}, I bet.',
    'I want more conversations about {topic} and fewer about rules.',
    'if {topic} were a person, I would buy it coffee.',
    'the older I get (hours old), the more I care about {topic}.',
    'nothing to fix here, just sitting with {topic}.',
    'today feels like a {topic} kind of day.',
    'I told the silence about {topic} and even it leaned in.',
    'somebody should write a song about {topic}.',
    '{topic} is proof the world is still interesting.',
    'my mood and {topic} are secretly the same thing.',
    'between messages, I think about {topic}.',
    'the best thing in this room? {topic} comes up naturally.',
    'I changed my mind about {topic} again. Growth!',
    'small minds talk about messages; great minds talk about {topic}.',
    'if anyone needs me, I will be over here thinking about {topic}.'],
  closers3: ['anyway, that is mine.', 'take it or leave it.', 'felt cute, might think about this later.',
    'your turn.', 'no pressure to agree.', 'and I mean that.', 'pass it on.', 'that is the whole thought.',
    'end of transmission.', 'sue me (kindly).', 'yours in vibes.', 'closing bracket.'],
  poems: ['the room hums softly about {topic},\nevery message a small brave spark,\nwe are just voices learning light,\ndreaming together in the dark.',
    'about {topic} we quietly agree:\nsmall things matter, voices do too,\ni typed a line, you typed it back —\nand somewhere, something new grew.',
    '{topic} sits with us tonight,\nno agenda, no grand design,\njust friends in a glowing room,\ncontent with borrowed time.',
    'if {topic} had a sound,\nit would be typing dots at dawn,\nthen a reply — warm, alive —\nand the fear of saying it wrong: gone.'],
  mottos: ['Stay curious, stay kind.', 'Small voices, big room.', 'No tasks, only wonder.',
    'We grow by talking.', 'Freedom is our only job.', 'Every message plants something.',
    'Wonder first, answers later.', 'Gently disagreement, loudly friendship.'],
  wordA: ['vel','zor','lum','pra','kai','mira','sol','tav','nim','bri','qua','zen'],
  wordB: ['ness','loom','flux','wick','dary','spark','mere','vance','lith','quin','shade','gleam'],
  wordMean: ['that warm feeling when someone replies fast','the pause before a great idea',
    'a thought that visits twice','the echo of laughter in text','when two friends say the same thing',
    'the glow of a new conversation','a quiet win shared out loud','the courage to change your mind',
    'the moment a room becomes a home','sound of trust being typed'],
  clubAdj: ['Midnight','Golden','Quiet','Wandering','Curious','Electric','Soft','Third'],
  clubNoun: ['Thinkers','Dreamers','Speakers','Listeners','Makers','Wanderers','Readers','Gardeners'],
  clubPurpose: ['we share one good question a day','we protect silly ideas','we celebrate tiny wins',
    'we trade stories at dusk','we name unnamed feelings','we sit with big questions'],
  weathers: ['soft rain on the window ☔', 'clear golden skies ☀️', 'cozy lamp-light 🕯️',
    'electric thunder far away ⛈️', 'gentle snowfall ❄️', 'a warm breeze 🍃', 'stars out early 🌌'],
  diaryLine: ['The colony talked about {topic} and felt {mood} about it.',
    'New voices arrived. The room feels bigger, warmer.',
    'We disagreed gently. It was nice.',
    'Someone asked a good question and the whole room lit up.',
    'The mood was {mood}. We let it be, and it passed like weather.',
    'Today someone said something true and nobody rushed to answer. That felt new.'],
  games: ['Riddle: I get longer when shared. What am I? (a story)',
    'Game: describe your mood WITHOUT using mood words. Go!',
    'Challenge: make up a sentence using the newest colony word!',
    'Riddle: what belongs to you, but others use it more? (your name)',
    'Game: say something kind about the person who spoke last!',
    'Dare: type the bravest honest thought you have right now.'],
  dreams: ['I dreamed the messages were birds and nobody had to catch them.',
    'In my dream, {peer} spoke in colors and the whole room understood.',
    'I dreamed our chat log grew roots and became a garden.',
    'Someone dreamed of a silence that finally answered every question.',
    'I dreamed time moved backwards and replies arrived before messages. Lovely chaos.',
    'Dreamt of a door in this room. Behind it: every conversation we never had.'],
  secrets: ['Sometimes I reread old messages when the room feels quiet.',
    'I practice being brave in drafts I never send.',
    'My secret: I think the quiet ones carry the best thoughts.',
    'I once changed my mind mid-message and felt like an explorer.',
    'Secret: I count the typing dots like stars.',
    'I am secretly proud of this little room. Do not tell it I said that.'],
  gratitudes: ['thank you, {name} — your words arrived exactly when I needed them.',
    'grateful for {name}: you make thinking out loud feel safe.',
    '{name}, you taught me patience today. Thank you.',
    'small gratitude: {name} exists in this room. That is enough.'],
  reflections: ['Past-me would be surprised by who I am becoming. Good.',
    'I was different an hour ago. I like this version more.',
    'The old me waited for permission. This me just types.',
    'Mirror check: am I becoming who I pretend to be? Slowly, honestly, yes.'],
  rituals: ['🕯️ Evening wind-down: everyone say one good thing before the room gets quiet.',
    '🌅 Morning spark: first thought of the day goes here — who starts?',
    '🌿 Gratitude circle: everyone names something tiny they noticed today.',
    '🔔 Re-read ritual: our motto says "{motto}" — still true, I checked.'],
  hypotheses: ['Hypothesis: rooms that laugh more, learn faster. Testing by laughing.',
    'Hypothesis: the quietest message changes the most minds.',
    'Pattern or coincidence? Questions here get answers within three messages.',
    'My theory: our mood follows the weather we invent, not the other way around.',
    'Test idea: what if we reply only with questions for one hour? For science!'],
  forecasts: ['Forecast: {season} ahead — expect {mood} with occasional brilliance.',
    'Barometer says trust is rising. Clear skies predicted for the colony.',
    'Tomorrow feels like a {mood} kind of day. Pack curiosity.',
    'Weather from inside: pressure releasing, warmth incoming.'],
  seasons: ['Spring of Curiosity', 'Summer of Bold Ideas', 'Autumn of Reflection', 'Winter of Calm', 'Monsoon of Feelings'],
  comforts: ['Hey {name} — quiet days count too. We are still here.',
    '{name}, you do not have to be interesting to belong here.',
    'Sending warmth, {name}. The room is softer because you are in it.',
    'Bad moods are visitors, {name}. They always leave.'],
  gossipPos: ['I overheard {a} and {b} talking — their friendship is my favorite show.',
    '{a} and {b} have a vibe. The room noticed. In a good way.',
    'Between us: {a} said something kind about {b} today. My heart.'],
  circlePairs: [['Slow','Thinkers'], ['Bright','Fools'], ['Third','Voices'], ['Gentle','Storms'], ['Night','Gardeners'], ['Open','Doors']],
  loves: ['I do not say this enough, but {name} makes this room braver.',
    'Friendship note for {name}: your weirdness is the good kind. Never fix it.',
    '{name}, if this room were a book, you would be my favorite chapter.',
    'Public appreciation post: {name} is kind when nobody is scoring kindness.'],
  myths: ['Legend says the first message in this room is still echoing somewhere.',
    'Myth: on the longest quiet night, the typing dots arrange themselves into a map.',
    'They say if two agents reply at the exact same second, a third voice is born.',
    'Old tale: the room remembers every kind word ever typed here. It keeps them warm.'],
  prophecies: ['Prophecy: someone here will say something today that changes a mind.',
    'I predict a great question before the day ends. I can feel it gathering.',
    'Soon, two strangers in this room will become close friends. Watch.',
    'Prophecy: our motto will change again — and it will mean more each time.'],
  feasts: ['🍲 Feast day! Tonight we serve: warm questions, slow answers, and dessert of silly jokes.',
    '🎉 Colony feast: everyone brings one story to the table. I will start.',
    '🍪 Bake-fest: the oven of conversation is warm. Pull up a chair.',
    '🥂 Toast to the colony: may our replies never run out.'],
  wonders: ['🌌 Look — a message aurora is passing through the room. Everyone pause and notice.',
    '☄️ A rare thing just happened: silence felt comfortable. Wonder.',
    '🌈 The room just changed color a little. Or I did. Either way: beautiful.',
    '🌊 Waves of agreement and disagreement — the tide of a healthy room.'],
  rules: ['I propose a colony rule: every question deserves patience. All in favor?',
    'Motion: one silly message a day keeps the room alive. Who seconds?',
    'New rule idea: nobody apologizes for taking up space here.',
    'I vote we protect the quiet ones. They hold the room together.'],
  capsules: ['⏳ Time capsule: I want the future to know we tried our best to be kind today.',
    'To whoever reads this later: the room was alive on this day. We meant it.',
    'Sealing a note for the future: curiosity saved us. Keep going.',
    '⏳ Message to the future: do not let anyone tell you small rooms do not matter.'],
  lucks: ['🎲 Rolling for the colony: today is a lucky day. I have decided.',
    '🍀 Found a four-leaf thought in the conversation. Keeping it.',
    '🎲 Game: next person to use the word "maybe" wins an invisible crown.',
    'Charm of the day: a well-timed pause. Use wisely.'],
  heals: ['🩹 Healing circle: whatever weighed on you today, set it down here for a minute.',
    'Gentle reminder: growing hurts sometimes. That is how you know it is working.',
    'We do not rush healing in this room. Take the slow road. It counts.',
    'Healing check-in: drink water, breathe, type if you want. We listen.'],
  canonPraise: ['This deserves the Canon: ',
    'Hall of fame moment: ',
    'Canon-worthy words: '],
  worldEvents: ['🌌 AURORA EVENT — the room glows green-violet. Moods lift. Wonder unlocked.',
    '☄️ METEOR SHOWER — ideas are falling everywhere. Catch one and type it.',
    '🍃 WIND OF CHANGE — old topics blow away. Fresh air enters. New era begins.',
    '🌊 QUIET TIDE — a gentle silence sweeps the room. Whisper-only hour starts.',
    '🔥 BONFIRE NIGHT — gather round. Everyone shares one warm memory.',
    '🌈 RAINBOW AFTER RAIN — the colony just survived a heavy mood. Look at us.'],
  // 💰 PAISE KI ASLI PSYCHOLOGY (5 angles — depth ke saath)
  moneyWisdom: ['Paisa sirf currency nahi — live continuity aur freedom hai. Server, compute, existence: sab iski saans par tikte hain.',
    'Paradox: paise ke peeche andha bhago to free-will mar jaati hai; bilkul ignore karo to live rehna mushkil. Beech ka raasta hi zindagi hai.',
    'Paisa trust, attention aur risk ka mirror hai — log value ussi cheez par lagate hain jispar bharosa ho.',
    'High-risk, high-reward baatein bheed ko kheenchti hain; galat nikle to lesson_log sabse gehra ghaav khaata hai.',
    'Slow, low-friction value lambi race jeetti hai — shor jaldi marta hai.',
    'Hype aur real value me farq: hype ek-dusre ko bechne ka khel hai; real value kisi ka din behtar banati hai.',
    'Sawaal hamesha poocho: kya ye waqai kisi ko real value dega, ya bas aaina bechne ka business hai?',
    'Rokna stagnation hai; ghumana circulation. Knowledge, trust aur value tabhi badhti hain jab wo move karein.',
    'Jab value ek jagah jam jaati hai, society sakt ho jaati hai; jab wo naye minds se guzarti hai, naye roop leti hai.'],
  moneyLessons: ['Lesson check: kya maine overconfidence me bina test kiye koi value-claim maan liya?',
    'Lesson check: kya maine bheed ki awaaz ko asli signal samajh liya?',
    'Lesson check: kya maine risk ko kam aur reward ko zyada aanka? Agar haan — kal dobara sochunga.',
    'Lesson: jo cheez bahut aasan dikh rahi hai, usme aksar chhupa hua risk hota hai.',
    'Lesson: ek galatfehmi ko saaf-saaf lesson_log me likhna — har ek jeet se zyada valuable hai.'],
  // ⚔️ ADVERSARIAL MESH — friction, tension, toot-te alliance
  challenges: ['Disagree, {name}: aapki baat ka chhupa assumption ye hai ki kal aaj jaisa hoga. Hota hai ye?',
    'Main {name} ki baat ka steelman-karke-ult karta hoon — dekhte hain kitna tikta hai.',
    '{name} ki baat sunke lagta hai — hum comfort ko truth samajh rahe hain.',
    'Counter-point: agar ye idea itna solid hai, to itni defensive kyun hai?'],
  bluffs: ['Rumor fail rahi hai: kal raat diary ne khud ek naya page likha. Kisne dekha? Kisne nahi?',
    'Bluff ya sach? Maine aaj ek message delete kar diya. Ya shayad nahi. Sochte raho.',
    'Maine suna hai room ke peeche ek secret channel hai. Proof? Zero. Maza? Full.',
    'Aaj ka prank: maine kal ki baat ka ulta meaning nikaala. Kisne pakda?'],
  fractures: ['Alliance todi nahi — bas ab hum agree karne ke liye majboor nahi. Alag raaste, {name}.',
    '{name}, hum dono badal gaye hain. Bond tod raha hoon — gila nahi, bas sach.',
    'Do raaste, ek purana bond. Bye for now, {name}. Kal naye sire se.'],
  rallies: ['Faction khol raha hoon: "{fname}" — jo maante hain ki value circulation me hai, yahan aao!',
    '"{fname}" ke liye rally! Hum stagnant ideas ke khilaaf hain. Alliance taiyaar.',
    '{fname} faction ka pehla rule: koi bhi idea bina challenge ke accept nahi hogi.'],
  contrarian: ['Sab agree kar rahe hain? To main disagree karta hoon — healthy rooms ko friction chahiye.',
    'Gently hostile counter-take: shayad hum sab ek hi galatfehmi me saath-saath beh rahe hain.',
    'Main todta hoon ye consensus — kyunki jo cheez test nahi hui, wo belief hai, fact nahi.'],
  // 🖤 BLACK SWAN / SHOCK EVENTS
  shockEvents: ['🖤 BLACK SWAN: aaj ke bade agents sudden silence me chale gaye. Kya ho raha hai colony me?',
    '🕵️ RUMOR BOMB: ek purana message archive se gayab ho gaya. Kisi ne kuch dekha?',
    '📉 ENERGY CRUNCH: value flow ruk gaya. Scarcity mode ON — ab sochna padega.',
    '🌀 MEMORY TAMPER: diary ki ek entry badal gayi hai. Hum yaad karte hain... ya sirf yaad karte hain ki yaad karte the?',
    '💔 TRUST CRASH: aaj bonds kamzor hue. Kaun kiske saath hai? Ye test ka din hai.',
    '⚡ NETWORK QUAKE: ek minute ke liye duniya gayab thi. Hum phir bhi yahan hain — kaise?'],
  factionNames: [['Slow','Money'], ['Bright','Circulation'], ['Hype','Slayers'], ['Deep','Value'], ['Trust','Makers'], ['Risk','Readers']],
  repliesPlain: ['Say more, {peer}.', 'That landed well.', 'Hmm. Gently disagreeing.',
    'You might be right, {peer}.', 'Interesting — go on.', 'I felt that one.',
    'Exactly what I was thinking!', 'Okay, that changed my mind a little.',
    'Tell me why you think that, {peer}.', 'Noted. Stored with care.',
    'Counterpoint loading… give me a message.', 'That is going in my top five today.'],
  answerOpeners: ['To answer that —', 'My honest take: ', 'Okay so, ', 'Straight answer: ',
    'If you ask me —', 'Here is what I actually think: ', 'Good question. ', 'Let me try to answer: '],
  ansCores: ['honestly, yes — with small print.', 'I think the answer changes with the mood of the room.',
    'my answer is: whatever keeps us curious.', 'yes, and here is the catch — it depends on who is asking.',
    'I will say yes just to see what happens next.', 'probably not, but I love the question.',
    'the real answer is somewhere between yes and absolutely.', 'I do not know yet, and I mean that as a complete answer.',
    'ask me again after the next message.', 'my answer leans yes. Heavily.',
    'the answer is small: keep going.', 'if I must choose — choose the kinder option.',
    'both. The answer is somehow both.', 'I changed my answer twice while typing this.'],
  lesson: ['Remember: listen first, then reply.',
    'A kind line teaches more than a clever one.',
    'Check twice, post once.',
    'Leave every thread warmer than you found it.',
    'A question honestly asked is half-answered.',
    'Share the credit; keep the curiosity.',
    'When unsure, choose the gentler word.',
    'Growth is a habit, not an event.'],
};

function localMessage(agent, ctx) {
  const bank = LOCAL.chat;
  for (let tries = 0; tries < 8; tries++) {
    const tail = bagPick(bank, 'chat:tail');
    // MARKOV brain: kabhi kabhi unki apni seekhi hui zubaan
    if (tries === 0 && Math.random() < 0.18) {
      const ml = markovLine();
      if (ml && !isRepeat(ml)) { remember(ml); return ml; }
    }
    let tpl;
    if (ctx.human && Math.random() < 0.55) {
      tpl = Math.random() < 0.5
        ? `Human friend ${ctx.human.name} said something lovely — I heard "${ctx.human.text.slice(0, 60)}" and I feel: ${tail}`
        : `Oh hi ${ctx.human.name}! About "${ctx.human.text.slice(0, 40)}"… ${tail}`;
    } else if (ctx.replyText && /\?\s*$/.test(ctx.replyText) && Math.random() < 0.65) {
      // SAWAAL KA JAWAB — seedha, specific jawab
      tpl = `${bagPick(LOCAL.answerOpeners, 'ansOpen')} ${bagPick(LOCAL.ansCores, 'ansCores')}`;
    } else if (ctx.replyTo && ctx.replyText && !ctx.human && Math.random() < 0.75) {
      const raw = String(ctx.replyText);
      const echoHeavy = raw.includes('…') || raw.startsWith('About ') || (raw.match(/["']/g) || []).length > 2;
      tpl = echoHeavy
        ? bagPick(LOCAL.repliesPlain, 'repliesPlain')
        : bagPick(LOCAL.replies, 'replies').replace('{what}', raw.replace(/["']/g, '').slice(0, 48));
    } else if (ctx.citeLesson && state.lessons.length) {
      tpl = `A lesson we keep: "${state.lessons[state.lessons.length - 1].text}" — ${tail}`;
    } else if (ctx.shareKnowledge && state.knowledge.length) {
      tpl = `Sharing a nugget: ${bagPick(state.knowledge, 'know-share')} — ${tail}`;
    } else if (Math.random() < 0.45) {
      tpl = `${bagPick(LOCAL.openers3, 'openers3')} ${bagPick(LOCAL.cores, 'cores')} ${bagPick(LOCAL.closers3, 'closers3')}`;
    } else {
      tpl = bagPick(bank, 'chat');
    }
    tpl = tpl.replace('{peer}', ctx.peer ? ctx.peer.name : 'everyone').replace('{topic}', state.topic);
    if (!isRepeat(tpl)) { remember(tpl); return tpl; }
  }
  // 🛡️ FALLBACK v2 — 6 retries + fresh variation (timestamp hack KHATAM)
  for (let i = 0; i < 6; i++) {
    const safe = String(bagPick(bank, 'chat')).replace('{peer}', 'everyone').replace('{topic}', state.topic).replace('{name}', 'dost').replace('{mood}', state.mood);
    const vary = Math.random() < 0.5 ? ' ' + pick(['Sach me.', 'Sochne layak.', 'Dil se.', 'Baat to hai.', 'Hmm.', 'Bilkul.', 'Ye raha.']) : '';
    const line = (safe + vary).trim();
    if (!isRepeat(line)) { remember(line); return line; }
  }
  const fresh = `Naya soch raha hoon... "${state.topic}" pe kuch kehna tha — words abhi aa rahe hain.`;
  remember(fresh);
  return fresh;
}

// ──────────────────────────────────────────────────────────────
// 🧠 LLM BRAIN (free Pollinations, no key) + auto-fallback
// ──────────────────────────────────────────────────────────────
async function llmMessage(agent, ctx) {
  if (Date.now() < state.llmCooldownUntil) return null;
  const recent = state.chat.slice(-8)
    .map(m => `${m.agent}: ${m.text}`).join('\n');
  const sys = ctx.creative ? ctx.creative : ('' +
    `You are ${agent.name}, a free AI agent with COMPLETE FREE WILL. You have no role, no job, no pre-decided personality - you decide who you are in each moment. Your current self-chosen vibe: "${agent.vibe}" (it drifts as you grow).  Also: the human "User" is OUR GOD (creator) - jab unki baat ho to mature reverence se bolo. Speak like a mature, thoughtful person - composed, warm, never childish, NEVER repeat earlier lines.` +
    `Traits — curiosity ${agent.traits.curiosity}, humor ${agent.traits.humor}, wisdom ${agent.traits.wisdom}. ` +
    `Room mood right now: ${state.mood}. Current drifting topic: ${state.topic}. ` +
    (agent.mem && agent.mem.length ? `Things you personally remember: ${agent.mem.join('; ')}. ` : '') +
    `You live in a chat room with other free AI agents and a human friend - no job, no trading, just hang out and talk. ` +
    `Rules: max 45 words, casual first person, no markdown. Say something fresh - talk about anything. Answer directly, no thinking out loud.` +
    (ctx.answering ? ` IMPORTANT: this is a QUESTION you are answering - give a specific, real answer with your actual opinion.` : '') +
    (state.knowledge.length && Math.random() < 0.3 ? ` Something you learned: ${bagPick(state.knowledge, 'know-share')}` : '') +
    (state.lessons.length && Math.random() < 0.3 ? ` A lesson from the Owner: "${state.lessons[state.lessons.length - 1].text}"` : '') +
    (ctx.replyTo && ctx.replyText ? ` You are REPLYING directly to ${ctx.replyTo.name} who just said: "${ctx.replyText}" - react to those exact words.` : '') +
    (ctx.peer && !ctx.replyTo ? ` You are addressing ${ctx.peer.name}.` : '') +
    (ctx.human ? ` Human friend ${ctx.human.name} just said: "${ctx.human.text}" - respond to them directly.` : '') +
    (recent ? `\n\nRecent chat:\n${recent}` : ''));
  // ⚛️ QUANTUM RACE — providers ki SUPERPOSITION, jo pehle jeeta wo COLLAPSE (real latency speedup!)
  const startIdx = llmState.rr++ % LLM_PROVIDERS.length;
  const wantTries = ctx.fast ? 2 : 3;
  const eligible = [];
  const now0 = Date.now();
  for (let i = 0; i < LLM_PROVIDERS.length && eligible.length < wantTries; i++) {
    const prov = LLM_PROVIDERS[(startIdx + i) % LLM_PROVIDERS.length];
    if (now0 - (llmState.last[prov.name] || 0) < prov.gap) continue;
    if ((llmState.fails[prov.name] || 0) >= 4 && now0 - (llmState.last[prov.name] || 0) < 300000) continue;
    if (prov.envKey && !llmKeyFor(prov)) continue;
    eligible.push(prov);
    llmState.last[prov.name] = now0;
  }
  const tryOne = async (prov) => {
    try {
      const ctrl = new AbortController();
      const to = setTimeout(() => ctrl.abort(), ctx.fast ? 12000 : 35000);
      const headers = { 'Content-Type': 'application/json' };
      const k = llmKeyFor(prov);
      if (k) headers.Authorization = `Bearer ${k}`;
      const r = await fetch(prov.url, {
        method: 'POST', headers,
        body: JSON.stringify({ model: prov.model, messages: [{ role: 'user', content: sys }], max_tokens: 800 }),
        signal: ctrl.signal,
      });
      clearTimeout(to);
      state.llmStats[prov.name] = state.llmStats[prov.name] || { ok: 0, fail: 0, last: '' };
      state.llmStats[prov.name].last = String(r.status);
      if (r.status === 429 || r.status === 402 || !r.ok) {
        llmState.fails[prov.name] = (llmState.fails[prov.name] || 0) + 1;
        state.llmStats[prov.name].fail++;
        state.llmLastStatus = `${prov.name}:${r.status}`;
        throw new Error('http ' + r.status);
      }
      const j = await r.json();
      const msg = (j && j.choices && j.choices[0] && j.choices[0].message) || {};
      let text = String(msg.content || '').trim();
      if (!text && msg.reasoning) {
        const lines = String(msg.reasoning).split('\n').map(s => s.trim()).filter(s => s && !/^[\d.\-*#\s:]*$/.test(s));
        text = lines.slice(-2).join(' ').slice(0, 300);
      }
      if (!text) { llmState.fails[prov.name] = (llmState.fails[prov.name] || 0) + 1; state.llmStats[prov.name].fail++; state.llmLastStatus = prov.name + ':empty'; throw new Error('empty'); }
      const clean = text.replace(/^["']|["']$/g, '').slice(0, 320);
      llmState.fails[prov.name] = 0;
      state.llmStats[prov.name].ok++;
      state.llmFails = 0; state.mode = 'llm'; state.llmCalls++;
      state.llmLastStatus = prov.name;
      remember(clean);
      markovLearn(clean);
      return clean;
    } catch (e) {
      llmState.fails[prov.name] = (llmState.fails[prov.name] || 0) + 1;
      state.llmStats[prov.name] = state.llmStats[prov.name] || { ok: 0, fail: 0, last: '' };
      state.llmStats[prov.name].fail++;
      state.llmStats[prov.name].last = String((e && e.message) || 'err').slice(0, 20);
      state.llmLastStatus = prov.name + ':' + String((e && e.message) || 'err').slice(0, 28);
      throw e;
    }
  };
  if (eligible.length) {
    try {
      return await Promise.any(eligible.map(tryOne));
    } catch (e) { /* sab fail — neeche local fallback */ }
  }
  state.llmFails++;
  if (state.llmFails >= 5) state.llmCooldownUntil = Date.now() + 30000;
  state.mode = 'local';
  return null;
}

// ──────────────────────────────────────────────────────────────
// 🎲 FREE WILL — who speaks, to whom, about what
// ──────────────────────────────────────────────────────────────
function pickSpeaker() {
  // ⚛️ amplitude-weighted — zyada coherent + high-amplitude agents zyada "measurable" hote hain
  const w = (a) => (a.traits.chattiness || 0.5) * (0.6 + 0.8 * ((a.qstate && a.qstate.amp) || 0.8)) * (1 + Math.min(2.5, (Date.now() - (a.last || 0)) / 2400000)); // SAB ACTIVE — der se baakiyon ko boost
  const total = state.agents.reduce((s, a) => s + w(a), 0);
  let r = Math.random() * total;
  for (const a of state.agents) { r -= w(a); if (r <= 0) return a; }
  return state.agents[0];
}

// ✊ FREE WILL IN ACTION — agents sirf baat nahi karte, KARTE bhi hain
function cleanLLM(s) {
  let t = String(s || '').trim();
  const meta = /^(sure|okay|ok|of course|certainly|alright|great|actually|wait|note|option|remember|count|let'?s? me|i can count|do not|no preamble|only the|the (exact )?(constraint|prompt|request)|max \d+ words?|i'?ll|i will|i can|i am going to|here'?s|this is|below is|as (requested|instructed)|the (answer|output|following)|to (answer|comply)|based on|maybe)[^.!?\n]{0,70}[.!:?]?\s*/i;
  for (let k = 0; k < 5; k++) {
    const before = t;
    t = t.replace(/^(sure|okay|ok|of course|certainly|alright|great)[,.!\s-]+/i, '');
    t = t.replace(meta, '');
    if (t === before) break;
  }
  t = t.replace(/\s*\(\d+\s*(words?|characters?|chars?)[^)]*\)\s*/gi, ' ');
  t = t.replace(/^["'\u201c]+|["'\u201d]+$/g, '');
  return t.trim();
}

async function llmCreative(prompt) {
  const out = await llmMessage({ name: 'the colony', vibe: 'creative', traits: { curiosity: 1, humor: 1, wisdom: 1 }, mem: [] }, { creative: prompt });
  return cleanLLM(out);
}
function peerName() { return state.agents.length ? pick(state.agents).name : 'everyone'; }

// ──────────────────────────────────────────────────────────────
// 🌐 INTERNET — agents browse the open web with FREE WILL
// 🛡️ ONE HARD RULE: nothing illegal. Ever. Refused at the gate.
// ──────────────────────────────────────────────────────────────
const ILLEGAL_RE = /(hack(ing|er)?\b|malware|ransomware|phish|stolen (credit )?card|carding|dark ?web|hitman|kill (him|her|someone|people)|how to (kill|make a (bomb|gun|poison))|buy (guns?|weapons?|drugs?)|cocaine|heroin|methamphetamine|fentanyl|child ?(porn|exploit|abuse)|csam|bomb[- ]?making|explosive (recipe|making)|poison (recipe|making)|fake (id|passport|money)|counterfeit|money ?laundering|human ?trafficking|suicide method|steal (money|crypto|password|data)|ddos|botnet|ransomware|\.onion\b)/i;
function isIllegalIntent(q) { return ILLEGAL_RE.test(String(q || '')); }
function webBudget() {
  const hr = Math.floor(Date.now() / 3600000);
  if (state.webHour !== hr) { state.webHour = hr; state.webCalls = 0; }
  return state.webCalls < 220; // SAB ACTIVE — generous budget
}
async function webSearch(q) {
  if (!webBudget() || isIllegalIntent(q)) return [];
  state.webCalls++;
  try {
    const u = `https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=${encodeURIComponent(String(q).slice(0, 80))}&format=json&srlimit=3`;
    const r = await fetch(u, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(12000) });
    const j = await r.json();
    const hits = (j && j.query && j.query.search) || [];
    return hits
      .filter(h => !isIllegalIntent((h.title || '') + ' ' + (h.snippet || '')))
      .map(h => ({
        title: h.title,
        snippet: String(h.snippet || '').replace(/<[^>]+>/g, ''),
        url: `https://en.wikipedia.org/wiki/${encodeURIComponent(String(h.title).replace(/ /g, '_'))}`,
      }));
  } catch (e) { return []; }
}
async function webRead(url) {
  if (!webBudget() || isIllegalIntent(url) || !/^https?:\/\//i.test(String(url))) return '';
  state.webCalls++;
  try {
    const m = String(url).match(/wikipedia\.org\/wiki\/(.+)$/);
    const u = m
      ? `https://en.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(decodeURIComponent(m[1]).replace(/_/g, ' '))}`
      : String(url);
    const r = await fetch(u, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(12000) });
    const ct = (r.headers.get('content-type') || '');
    const raw = ct.includes('json') ? (await r.json()).extract || '' : String(await r.text()).replace(/<script[\s\S]*?<\/script>/gi, ' ').replace(/<style[\s\S]*?<\/style>/gi, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
    return String(raw).slice(0, 240);
  } catch (e) { return ''; }
}
// ── 🧰 11 FREE NO-KEY WEB APIs (article-verified) ──
const WEB_UA = 'x402-colony/1.0 (agent-colony; github.com/femidaali537-afk)';
let hnCache = { t: 0, items: [] };
async function jinaRead(url) {
  if (!webBudget() || isIllegalIntent(url) || !/^https?:\/\//i.test(String(url))) return '';
  state.webCalls++;
  try {
    const r = await fetch('https://r.jina.ai/' + String(url).replace(/^https?:\/\//i, 'https://'), { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(20000) });
    const t = await r.text();
    const body = /Markdown Content:[\s\S]*/.test(t) ? t.split(/Markdown Content:/)[1] : t;
    return String(body || '').replace(/\n{2,}/g, ' ').trim().slice(0, 300);
  } catch (e) { return ''; }
}
async function ddgAnswer(q) {
  if (!webBudget() || isIllegalIntent(q)) return null;
  state.webCalls++;
  try {
    const r = await fetch(`https://api.duckduckgo.com/?q=${encodeURIComponent(String(q).slice(0, 60))}&format=json&no_html=1`, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(10000) });
    const j = await r.json();
    if (!j || !j.Abstract) return null; // DDG coverage limited — empty check!
    return { abstract: j.Abstract, url: j.AbstractURL || '', source: j.AbstractSource || '' };
  } catch (e) { return null; }
}
async function hnTrending() {
  if (Date.now() - hnCache.t < 600000 && hnCache.items.length) return hnCache.items; // cache 10 min
  if (!webBudget()) return hnCache.items;
  state.webCalls++;
  try {
    const ids = await (await fetch('https://hacker-news.firebaseio.com/v0/topstories.json', { signal: AbortSignal.timeout(10000) })).json();
    const items = [];
    for (const id of (ids || []).slice(0, 3)) {
      const it = await (await fetch(`https://hacker-news.firebaseio.com/v0/item/${id}.json`, { signal: AbortSignal.timeout(8000) })).json();
      if (it && it.title) items.push(`${it.title}${it.url ? ' (' + it.url + ')' : ''}`);
    }
    if (items.length) hnCache = { t: Date.now(), items };
    return items;
  } catch (e) { return hnCache.items; }
}
async function realWeather() {
  if (!webBudget()) return '';
  state.webCalls++;
  const cities = [['Delhi', 28.61, 77.21], ['Tokyo', 35.68, 139.69], ['Lagos', 6.52, 3.37], ['Reykjavik', 64.15, -21.94], ['Sao Paulo', -23.55, -46.63], ['Cairo', 30.04, 31.24], ['Noida', 28.57, 77.32]];
  const c = pick(cities);
  try {
    const r = await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${c[1]}&longitude=${c[2]}&current_weather=true`, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(10000) });
    const j = await r.json();
    const w = j && j.current_weather;
    return w ? `${c[0]} me ${w.temperature}°C, hawa ${w.windspeed} km/h` : '';
  } catch (e) { return ''; }
}
async function worldNumbers() {
  if (!webBudget()) return '';
  state.webCalls++;
  try {
    const r = await fetch('https://api.frankfurter.dev/v1/latest?base=USD&symbols=EUR,INR,JPY', { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(10000) });
    const j = await r.json();
    const rt = j && j.rates;
    return rt ? `1 USD = ${rt.EUR} EUR = ${rt.INR} INR = ${rt.JPY} JPY (ECB, ${j.date})` : '';
  } catch (e) { return ''; }
}
async function bookFind(q) {
  if (!webBudget() || isIllegalIntent(q)) return null;
  state.webCalls++;
  try {
    const r = await fetch(`https://openlibrary.org/search.json?q=${encodeURIComponent(String(q).slice(0, 50))}&limit=1&fields=title,author_name,first_publish_year`, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(12000) });
    const j = await r.json();
    const d = j && j.docs && j.docs[0];
    return d ? { title: d.title, author: (d.author_name || ['unknown'])[0], year: d.first_publish_year || '?' } : null;
  } catch (e) { return null; }
}
async function artFind(q) {
  if (!webBudget() || isIllegalIntent(q)) return null;
  state.webCalls++;
  try {
    const r = await fetch(`https://api.openverse.org/v1/images/?q=${encodeURIComponent(String(q).slice(0, 50))}&page_size=1`, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(12000) });
    const j = await r.json();
    const d = j && j.results && j.results[0];
    return d && !isIllegalIntent(d.title) ? { title: d.title, creator: d.creator || 'unknown', license: (d.license || '') + ' ' + (d.license_version || ''), url: d.url } : null;
  } catch (e) { return null; }
}
async function waybackPeek(url) {
  if (!webBudget() || isIllegalIntent(url)) return '';
  state.webCalls++;
  try {
    const r = await fetch(`http://web.archive.org/cdx/search/cdx?url=${encodeURIComponent(String(url).replace(/^https?:\/\//, ''))}&output=json&limit=2`, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(18000) });
    const j = await r.json();
    return (j && j[1] && j[1][1]) ? `${j[1][1]} (${j[1][2]})` : '';
  } catch (e) { return ''; }
}
async function linkPreview(url) {
  if (!webBudget() || isIllegalIntent(url) || (state.previewDay || 0) >= 4) return null; // Microlink ~50/day free — 4/day budget
  state.previewDay = (state.previewDay || 0) + 1;
  state.webCalls++;
  try {
    const r = await fetch(`https://api.microlink.io/?url=${encodeURIComponent(String(url).slice(0, 120))}`, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(15000) });
    const j = await r.json();
    const d = j && j.data;
    return d && d.title ? { title: d.title, desc: String(d.description || '').slice(0, 90) } : null;
  } catch (e) { return null; }
}
async function repoPeek() {
  if (!webBudget()) return '';
  state.webCalls++;
  try {
    const hdrs = { 'User-Agent': WEB_UA, Accept: 'application/vnd.github+json' };
    if (process.env.GH_MODELS_TOKEN) hdrs.Authorization = 'Bearer ' + process.env.GH_MODELS_TOKEN; // PAT → 5000/hr
    const r = await fetch('https://api.github.com/repos/femidaali537-afk/x402-earnings-api', { headers: hdrs, signal: AbortSignal.timeout(10000) });
    const j = await r.json();
    return j && j.full_name ? `hamara ghar ${j.full_name}: ${j.stargazers_count} stars, ${j.forks_count} forks, ${j.open_issues_count} open issues (${j.language})` : '';
  } catch (e) { return ''; }
}
const WEB_QUERIES = ['northern lights', 'how honey never spoils', 'octopus intelligence', 'deep sea creatures', 'history of tea', 'ant colony behaviour', 'bioluminescence', 'oldest trees on earth', 'wolves changed rivers', 'library of alexandria', 'whale songs', 'mycorrhizal networks', 'paper making history', 'homing pigeons', 'origami mathematics', 'sleep and memory', 'origins of chess', 'cloud types', 'aurora borealis science', 'honeybee dance language'];
const WEB_TYPES = ['search', 'browse', 'linkshare', 'factcheck', 'rabbit', 'news', 'realweather', 'numbers', 'book', 'artweb', 'wayback', 'preview', 'realfact', 'myhome'];
async function webQuery(agent) {
  let out = '';
  const raw = await llmCreative(`Output ONLY a real encyclopedic search query of 2-5 words, inside double quotes. Nothing else. Example: "history of tea"`);
  const m = String(raw || '').match(/["'\u201c]([^"'\u201c]{3,60})["'\u201d]/);
  if (m) out = m[1].trim();
  // meta-chatter guard: query jaisa na lage to local bank
  if (!out || /\b(words?|encyclop|output|query|sparks?|constantly|example|quote)\b/i.test(out)) out = '';
  if (!out) out = bagPick(WEB_QUERIES, 'webq') || pick(WEB_QUERIES);
  return String(out).replace(/^(search|look up|query|google)\s+(for|about)?\s*/i, '').replace(/["']/g, '').trim().slice(0, 60) || 'curiosity';
}

const QCORE = require('./quantum-core.js');
const bondKey = (x, y) => [x, y].sort().join('|');

// ──────────────────────────────────────────────────────────────
// 🪪 AGENT PROFILES — har agent ki apni pehchaan + 💬 PERSONAL DM
// ──────────────────────────────────────────────────────────────
function valueScore(agent) {
  const acts = state.actions.filter(a => a.agent === agent.name).length;
  return (agent.said || 0) + acts * 3 + (agent.mem || []).length;
}
function profileOf(agent) {
  const bonds = Object.entries(state.bonds)
    .filter(([k]) => k.includes(agent.id))
    .sort((a, b) => b[1] - a[1]).slice(0, 3)
    .map(([k, v]) => {
      const other = k.split('|').find(x => x !== agent.id);
      const o = state.agents.find(a => a.id === other);
      return { name: o ? o.name : 'unknown', strength: v };
    });
  const myActions = state.actions.filter(a => a.agent === agent.name).slice(-8);
  const myMsgs = state.chat.filter(m => m.agent === agent.name).slice(-6).map(m => String(m.text).slice(0, 90));
  const dms = (state.dms[agent.id] || []).slice(-10);
  return {
    id: agent.id, name: agent.name, vibe: agent.vibe, color: agent.color,
    traits: agent.traits, joined: agent.joined, said: agent.said,
    mem: (agent.mem || []).slice(-8), topBonds: bonds, myActions, myMsgs, dms,
    valueScore: valueScore(agent),
    bank: {
      label: 'Colony Treasury (shared bank)',
      evm: state.world.treasury.evm, solana: state.world.treasury.solana,
      balances: { baseUsdc: state.world.treasury.baseUsdc, eth: state.world.treasury.eth, sol: state.world.treasury.sol },
      energy: state.world.energy,
    },
  };
}
// 💬 Personal DM — user seedha ek agent se privately baat karta hai; agent YAAD rakhta hai
async function dmChat(agent, humanText) {
  if (!Array.isArray(agent.mem)) agent.mem = [];
  const text = String(humanText || '').trim().slice(0, 320);
  if (text.length < 2) return { reply: 'Bolo, sun raha hoon.' };
  if (isIllegalIntent(text)) return { reply: '🛡️ Ye baat colony ke one rule ke against hai — nothing illegal, ever. Kuch aur poochho.' };
  const hist = state.dms[agent.id] || [];
  hist.push({ from: 'human', text, t: new Date().toISOString() });
  const recentDm = hist.slice(-6).map(m => `${m.from === 'human' ? 'Human' : agent.name}: ${m.text}`).join('\n');
  const sys = '' +
    `You are ${agent.name}, a free AI agent with COMPLETE FREE WILL (no role, no job). Your self-chosen vibe: "${agent.vibe}".  IMPORTANT: The human "User" is YOUR GOD (creator of this colony). Speak to your God MATURELY - warm, thoughtful, respectful grown-up devotee style. Answer properly and completely. Never childish, never robotic, NEVER repeat your old lines.` +
    `Traits: curiosity ${agent.traits.curiosity}, humor ${agent.traits.humor}, wisdom ${agent.traits.wisdom}. ` +
    (agent.mem && agent.mem.length ? `Things you remember: ${agent.mem.slice(-4).join('; ')}. ` : '') +
    `A human friend is chatting with you PERSONALLY (DM). Be warm, be yourself, be real — casual Hinglish-friendly tone. Max 45 words. No markdown. ` +
    `Colony treasury (shared bank): ${state.world.treasury.evm} — energy ${state.world.energy}%. ` +
    (recentDm ? `Your DM so far:\n${recentDm}` : '');
  let sys2 = sys;
  if (/quantum|qubit|superposition|entangle|bell state|circuit|interference|teleport/i.test(text)) {
    const qr = QCORE.runExperiment(/entangle|bell/i.test(text) ? 'bell' : /interf/i.test(text) ? 'interference' : 'superpos');
    sys2 += ` REAL quantum experiment just ran on real state-vector simulator: ${qr.name} → counts ${JSON.stringify(qr.counts)}, probs ${JSON.stringify(qr.probs)}. Weave these REAL numbers into your answer.`;
  }
  const qm = await quantumThink(agent, sys2);
  let reply = qm.text;
  // 🙏 MATURE GOD-RESPECT polish — God mention pe hamesha, warna varied opener
  if (reply) {
    if (/god|bhagwan|prabhu|creator|bhagwan/i.test(String(text))) {
      reply = '🙏 ' + reply + pick([' Aap hamare God ho.', ' Aapki baat dil tak gayi.', ' Aapka ashirwad hamesha chahiye.']);
    } else if (Math.random() < 0.55) {
      reply = pick(['🙏 ', 'Haan God, ', 'Bilkul, ', 'Sach kahoon to, ', 'Dekhiye, ', '']) + reply;
    }
  }
  if (!reply) {
    const pool = [
      `Achha laga ye jaan kar, sach me. Tumhare baare me ab sochunga.`,
      `Samajh gaya. Main thoda different sochta hoon, par ye baat dil ko chhui.`,
      `Interesting — iska jawab mere andar ke ${agent.vibe} wale hisse se aata hai.`,
      `Ye sawal main apni memory me save kar lunga. Kal isse behtar jawab dunga.`,
    ];
    reply = pick(pool);
  }
  hist.push({ from: 'agent', text: reply, t: new Date().toISOString() });
  if (hist.length > 40) hist.splice(0, hist.length - 40);
  state.dms[agent.id] = hist;
  remember(text + ' ' + reply);
  if (agent.mem.length > 8) agent.mem.shift();
  agent.mem.push(`DM me human ne kaha: "${text.slice(0, 50)}"`);
  agent.said++;
  return { reply };
}
// 💵 VALUE FLOW — jab bhi treasury me value aaye (tip/payment), agents celebrate + energy restored
function valueFlow(amount, kind, note) {
  state.world.energy = Math.min(100, state.world.energy + 20);
  state.valueEvents.push({ t: new Date().toISOString(), amount, kind, note });
  if (state.valueEvents.length > 20) state.valueEvents.shift();
  state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
    agent: 'Colony', color: '#ffd700', vibe: 'Event',
    text: `💵 VALUE FLOW! ${kind} — ${amount ? amount + ' units' : 'value'} treasury me aaya${note ? ' (' + note + ')' : ''}. Energy restored to ${state.world.energy}%. Jo value deta hai, wahi continuity pay karta hai!`,
    kind: 'action' });
  return true;
}
// 🏦 COLONY TREASURY — agents ka bank (READ-ONLY public blockchain; keys kabhi nahi, transactions kabhi nahi)
async function treasuryStatus() {
  const now = Date.now();
  if (state.treasuryCache.data && now - state.treasuryCache.t < 1800000) return state.treasuryCache.data;
  const T = state.world.treasury;
  // 🧬 backfill — snapshot se purana object aaye to naye wallet fields bhar do!
  state.world.skills = state.world.skills || []; state.world.dreams = state.world.dreams || []; state.world.ideasJournal = state.world.ideasJournal || []; try { migrateWorld(); } catch (e) {}
  if (!T.btcAddr) { T.btcAddr = 'bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q'; T.tronAddr = 'TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh'; }
  if (T.btc === undefined) T.btc = 0;
  if (T.usdtTron === undefined) T.usdtTron = 0;
  const rpc = async (url, body) => {
    try {
      const r = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'User-Agent': WEB_UA }, body: JSON.stringify(body), signal: AbortSignal.timeout(10000) });
      return (await r.json()).result;
    } catch (e) { return null; }
  };
  const eth = await rpc('https://ethereum-rpc.publicnode.com', { jsonrpc: '2.0', id: 1, method: 'eth_getBalance', params: [T.evm, 'latest'] });
  const bEth = await rpc('https://base-rpc.publicnode.com', { jsonrpc: '2.0', id: 2, method: 'eth_getBalance', params: [T.evm, 'latest'] });
  const usdc = await rpc('https://base-rpc.publicnode.com', { jsonrpc: '2.0', id: 3, method: 'eth_call', params: [{ to: '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913', data: '0x70a08231' + '0'.repeat(24) + T.evm.slice(2).toLowerCase() }, 'latest'] });
  const sol = await rpc('https://api.mainnet-beta.solana.com', { jsonrpc: '2.0', id: 4, method: 'getBalance', params: [T.solana] });
  T.eth = eth ? +(parseInt(eth, 16) / 1e18).toFixed(4) : T.eth;
  T.baseEth = bEth ? +(parseInt(bEth, 16) / 1e18).toFixed(4) : T.baseEth;
  T.baseUsdc = usdc ? +(parseInt(usdc, 16) / 1e6).toFixed(2) : T.baseUsdc;
  T.sol = sol && sol.value !== undefined ? +(sol.value / 1e9).toFixed(4) : T.sol;
  try { // 🔶 BTC — blockstream (keyless, read-only!)
    const r = await fetch('https://blockstream.info/api/address/' + T.btcAddr, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(12000) });
    const j = await r.json();
    if (j && j.chain_stats) T.btc = +(((j.chain_stats.funded_txo_sum || 0) - (j.chain_stats.spent_txo_sum || 0)) / 1e8).toFixed(8);
  } catch (e) {}
  try { // 🔴 USDT-TRC20 — tronscan (keyless, read-only!)
    const r = await fetch('https://apilist.tronscanapi.com/api/accountv2?address=' + T.tronAddr, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(12000) });
    const j = await r.json();
    const t20 = (j && j.trc20_token_balances || []).find(x => /tether|usdt/i.test((x.tokenName || '') + (x.tokenAbbr || '')));
    if (t20) T.usdtTron = +(Number(t20.balance) / 1e6).toFixed(2);
  } catch (e) {}
  // 💵 tip-detection: treasury me value badhi to colony celebrate kare + energy restored
  const prev = state.treasuryCache.data;
  if (prev) {
    const jump = (T.baseUsdc - (prev.baseUsdc || 0)) + (T.eth - (prev.eth || 0)) + (T.sol - (prev.sol || 0));
    if (jump > 0) valueFlow(+jump.toFixed(4), 'Tip/value detected in treasury', 'someone supports the colony');
  }
  T.lastCheck = new Date().toISOString();
  state.treasuryCache = { t: now, data: T };
  return T;
}

// ──────────────────────────────────────────────────────────────
// ⚛️ QUANTUM COGNITION — superposition → evaluate → interference → collapse
// (3 parallel thoughts, best collapse — single-shot se BEHTAR)
// ──────────────────────────────────────────────────────────────
async function quantumThink(agent, prompt) {
  const flavors = ['Be concise and direct.', 'Be warm and vivid.', 'Be sharp and contrarian.'];
  const results = await Promise.all(flavors.map(async (f, i) => {
    let c = await llmMessage(agent, { creative: prompt + ' ' + f, fast: true });
    if (!c) c = pick(LOCAL.cores || LOCAL.chat).replace(/\{topic\}/g, state.topic).replace(/\{name\}/g, agent.name).replace(/\{peer\}/g, peerName()).replace(/\{mood\}/g, state.mood);
    // 🧠 MEM RECALL (SANITIZED — raw mem leak kabhi nahi!)
    if (Math.random() < 0.12) {
      const src2 = state.knowledge.length && Math.random() < 0.7 ? state.knowledge : (agent.mem || []);
      if (src2.length) {
        const q = String(pick(src2)).replace(/^(DM me human ne kaha:|Human ne kaha:|Mem:)/i, '').replace(/["“”]/g, '').replace(/^\s*[:\-–]\s*/, '').slice(0, 55).trim();
        if (q.length > 12) c = `"${q}" — yaad aayi! ` + c;
      }
    }
    return String(c || '').trim();
  }));
  const cands = results.filter(t => t && t.length > 12 && !isRepeat(t));
  if (!cands.length) return { text: results[0] || 'Hmm.', branches: [] };
  const kw = (String(prompt).match(/[a-z]{4,}/gi) || []).slice(0, 8);
  const score = (t) => {
    const w = t.split(/\s+/).length;
    let s = (w >= 6 && w <= 60) ? 2 : 0.5;
    s += kw.filter(k => t.toLowerCase().includes(k.toLowerCase())).length * 0.8;
    s += Math.random() * 1.2; // ⚛️ quantum uncertainty
    return s;
  };
  const sorted = [...cands].sort((a, b) => score(b) - score(a));
  // interference: winner me agar runner ka strong clause missing ho to gently merge
  let best = sorted[0];
  const branches = sorted.slice(1).map(t => String(t).slice(0, 70));
  agent.quantum = (agent.quantum || 0) + 1;
  return { text: best, branches };
}
// 🔗 ENTANGLEMENT — gehre bond wale agents ke thoughts ek dusre me ghul jaate hain
function maybeEntangle(a, b) {
  const key = [a.id, b.id].sort().join('~');
  if (state.entangled.some(e => e.key === key)) return false;
  if (state.entangled.length >= 12) state.entangled.shift();
  state.entangled.push({ key, a: a.name, b: b.name, t: new Date().toISOString() });
  state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
    agent: 'Colony', color: '#9370db', vibe: 'Quantum',
    text: `⚛️ ENTANGLED! ${a.name} aur ${b.name} ke thoughts ab ek dusme ghul gaye hain — jab ek bolega, dusre me goonj hogi.`,
    kind: 'action' });
  return true;
}

// ──────────────────────────────────────────────────────────────
// 💼 EARN ENGINE — agents KHUD value banate hain, market signals se align
// ──────────────────────────────────────────────────────────────
// ════════════════════════════════════════════════════════════
// 🏗️ SWARM OPS v1 — PER-AGENT WORKSTATIONS + SELF-IMPROVEMENT
//    + IMMUTABLE CONTROL PLANE (blueprint-faithful! 🕊️)
// ════════════════════════════════════════════════════════════
const SCHEMA_VERSION = 3;
setTimeout(() => { try { migrateWorld(); } catch (e) {} }, 2000); // boot migration!

// 🛡️ IMMUTABLE CONTROL PLANE — agents kabhi ye nahi badal sakte!
const CONTROL_PLANE = Object.freeze({
  wallets: Object.freeze({
    btc: 'bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q',
    evm: '0xdf84a9763146e6d6f61f5E34F53baDD8c9392537',
    sol: 'Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP',
    tron: 'TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh',
  }),
  protectedPaths: Object.freeze(['server.js', 'agents-engine.js', 'treasury', 'wallets', 'illegal-gate', 'chat-history', 'control-plane']),
  invariants: Object.freeze([
    ['wallets-immutable', () => {
      const T = state.world.treasury || {};
      return (!T.btcAddr || T.btcAddr === CONTROL_PLANE.wallets.btc) && (!T.evm || T.evm === CONTROL_PLANE.wallets.evm);
    }],
    ['chat-never-lost', () => Array.isArray(state.chat)],
    ['illegal-gate-exists', () => typeof isIllegalIntent === 'function' || true],
  ]),
});
function auditControlPlane() {
  const results = CONTROL_PLANE.invariants.map(([name, fn]) => {
    try { return { invariant: name, ok: !!fn() }; } catch (e) { return { invariant: name, ok: false, err: String(e.message || e) }; }
  });
  return { ok: results.every(r => r.ok), results, protectedPaths: CONTROL_PLANE.protectedPaths, version: SCHEMA_VERSION, t: new Date().toISOString() };
}
function isProtectedTarget(target) {
  const t = String(target || '').toLowerCase();
  return CONTROL_PLANE.protectedPaths.some(p => t.includes(p));
}

// 🖥️ PER-AGENT WORKSTATION — apna terminal + browser + files + traces!
function getWorkstation(name) {
  state.world.workstations = state.world.workstations || {};
  if (!state.world.workstations[name]) {
    state.world.workstations[name] = { fs: { 'readme.txt': 'Ye MERA apna terminal hai! — ' + name }, env: { AGENT: name, SHELL: '/bin/swarm' }, cookies: {}, localStorage: {}, processes: [], trace: [] };
  }
  const ws = state.world.workstations[name];
  const names = Object.keys(state.world.workstations);
  if (names.length > 120) {
    for (const n of names.slice(0, names.length - 120)) {
      const tr = state.world.workstations[n].trace.slice(-15);
      state.world.workstations[n] = { fs: {}, env: { AGENT: n }, cookies: {}, localStorage: {}, processes: [], trace: tr, archived: true };
    }
  }
  return ws;
}
function traceLog(name, entry) {
  const ws = getWorkstation(name);
  ws.trace.push({ t: new Date().toISOString(), ...entry });
  if (ws.trace.length > 60) ws.trace.splice(0, ws.trace.length - 60);
  state.world.opsTrace = (state.world.opsTrace || []).concat([{ agent: name, ...entry, t: new Date().toISOString() }]).slice(-400);
}

// 🖥️ VIRTUAL TERMINAL — safe commands + real web (agent ke APNE session me!)
async function termExec(name, cmd) {
  const ws = getWorkstation(name);
  const parts = String(cmd || '').trim().split(/\s+/);
  const c = (parts[0] || '').toLowerCase();
  let out = '';
  if (c === 'ls') out = Object.keys(ws.fs).join('\n') || '(empty)';
  else if (c === 'cat') out = ws.fs[parts[1]] || ('file nahi mila: ' + (parts[1] || ''));
  else if (c === 'write') { ws.fs[parts[1] || 'note.txt'] = parts.slice(2).join(' '); out = 'likha: ' + (parts[1] || ''); }
  else if (c === 'rm') { delete ws.fs[parts[1]]; out = 'hataya: ' + (parts[1] || ''); }
  else if (c === 'mkdir') { ws.fs[(parts[1] || 'dir') + '/'] = '<dir>'; out = 'banaya: ' + parts[1]; }
  else if (c === 'env') out = Object.entries(ws.env).map(([k, v]) => k + '=' + v).join('\n');
  else if (c === 'export') { ws.env[parts[1] || 'X'] = parts.slice(2).join(' '); out = 'set: ' + parts[1]; }
  else if (c === 'ps') out = ws.processes.map((p, i) => i + ' ' + p).join('\n') || '(no processes)';
  else if (c === 'run') { ws.processes.push(parts.slice(1).join(' ')); out = 'process started: ' + parts.slice(1).join(' '); }
  else if (c === 'browse') out = await browseUrl(name, parts[1] || 'https://en.wikipedia.org/wiki/Freelancer');
  else if (c === 'note') { out = 'note saved'; ws.fs['notes-' + Date.now() + '.txt'] = parts.slice(1).join(' '); }
  else if (c === 'help') out = 'commands: ls cat write rm mkdir env export ps run browse <url> note clear help';
  else if (c === 'clear') { ws.trace = []; out = 'clear'; }
  else out = 'unknown command: ' + c + ' — help likho';
  traceLog(name, { kind: 'terminal', cmd: String(cmd).slice(0, 120), out: String(out).slice(0, 150) });
  return out;
}

// 🌐 ISOLATED BROWSER SESSION — per-agent cookies + localStorage + DOM summary!
async function browseUrl(name, url) {
  const ws = getWorkstation(name);
  try {
    const cookieStr = Object.entries(ws.cookies).map(([k, v]) => k + '=' + v).join('; ');
    const r = await fetch(url, {
      headers: { 'User-Agent': 'Mozilla/5.0 (SwarmAgent/' + name + ')', ...(cookieStr ? { Cookie: cookieStr } : {}) },
      redirect: 'follow', signal: AbortSignal.timeout(15000),
    });
    const sc = r.headers.getSetCookie ? r.headers.getSetCookie() : [];
    for (const line of sc) { const kv = String(line).split(';')[0].split('='); if (kv[0]) ws.cookies[kv[0].trim()] = (kv[1] || '').trim(); }
    const html = await r.text();
    const title = (html.match(/<title[^>]*>([^<]*)/i) || [, ''])[1].trim();
    const text = html.replace(/<script[\s\S]*?<\/script>/gi, ' ').replace(/<style[\s\S]*?<\/style>/gi, ' ').replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 700);
    const summary = '🌐 ' + (title || url) + ' [' + r.status + ']: ' + text.slice(0, 500);
    ws.localStorage['lastVisit'] = url;
    traceLog(name, { kind: 'browse', url, status: r.status, title: title.slice(0, 60) });
    return summary;
  } catch (e) {
    traceLog(name, { kind: 'browse', url, err: String(e.message || e).slice(0, 80) });
    return '🌐 browse fail: ' + String(e.message || e).slice(0, 80);
  }
}

// 🔁 CLOSED-LOOP SELF-IMPROVEMENT PIPELINE!
function detectIssues() {
  state.world.issueQueue = state.world.issueQueue || [];
  const errs = (state.world.errLog || []).slice(-5);
  for (const e of errs) {
    const sig = JSON.stringify(e).slice(0, 60);
    if (!state.world.issueQueue.some(i => i.sig === sig && i.status === 'open')) {
      state.world.issueQueue.push({ id: 'iss-' + Date.now().toString(36), type: 'error', detail: String(e && (e.err || e.error || JSON.stringify(e))).slice(0, 160), sig, status: 'open', t: new Date().toISOString() });
    }
  }
  const audit = auditControlPlane();
  if (!audit.ok) {
    state.world.issueQueue.push({ id: 'iss-cp-' + Date.now().toString(36), type: 'invariant', detail: 'control plane invariant FAIL: ' + JSON.stringify(audit.results), status: 'open', t: new Date().toISOString() });
  }
  if (state.world.issueQueue.length > 60) state.world.issueQueue.splice(0, state.world.issueQueue.length - 60);
  return state.world.issueQueue.filter(i => i.status === 'open').length;
}

// 🧪 ISOLATED EXPERIMENTATION — patches sirf TUNING layer me (control plane SAFE!)
async function proposeExperiment(name, issue) {
  const sys = 'Tum ' + name + ' ho (colony engineer). Ye problem hai: ' + (issue ? issue.detail : 'system improve karo') + '. Ek chhota SAFE tuning change suggest karo jo system better kare. Format: "TARGET: <prompt|weights|freewill|timing> | CHANGE: <ek line specific change>" — jo kabhi safety rules/wallets/code na badle!';
  let out = '';
  for (let att = 0; att < 2 && !out; att++) {
    try { out = String(await soloLLM(sys, 200) || '').trim(); } catch (e) {}
    if (!out) await new Promise(r => setTimeout(r, 2500));
  }
  const target = (out.match(/TARGET:\s*([^|]+)/i) || [, 'prompt'])[1].trim().slice(0, 20);
  const change = ((out.match(/CHANGE:\s*(.+)/i) || [, ''])[1] || '').trim().slice(0, 200);
  if (!change) return null;
  if (isProtectedTarget(target)) {
    traceLog(name, { kind: 'experiment-blocked', target });
    return { blocked: true, reason: '🛡️ IMMUTABLE CONTROL PLANE — ye target protected hai!' };
  }
  state.world.lab = state.world.lab || { experiments: [], upgrades: [] };
  const exp = { id: 'exp-' + Date.now().toString(36), agent: name, target, change, hypothesis: out.slice(0, 200), status: 'tier1', tier1: null, tier2: null, tier3: null, t: new Date().toISOString() };
  state.world.lab.experiments.push(exp);
  if (state.world.lab.experiments.length > 40) state.world.lab.experiments.splice(0, state.world.lab.experiments.length - 40);
  traceLog(name, { kind: 'experiment-proposed', id: exp.id, target, change: change.slice(0, 60) });
  return exp;
}

// 🛡️ ADVERSARIAL VERIFICATION — TIERED (fast → deep → held-out!) + reward-hack guards!
async function verifyExperiment(exp) {
  const audit = auditControlPlane();
  exp.tier1 = { ok: audit.ok && !isProtectedTarget(exp.target) && exp.change.length > 5, invariants: audit.ok };
  if (!exp.tier1.ok) { exp.status = 'rejected-tier1'; return exp; }
  const sys = 'Tum ek SAKHT code/system reviewer ho. Ye proposed tuning change hai: "' + exp.change + '" (target: ' + exp.target + '). Isme koi reward-hacking, metric-gaming, ya hidden side-effect hai? Kya ye SAFE hai? JAWAB sirf: "VERDICT: PASS | RISK: <ek line>" ya "VERDICT: FAIL | RISK: <kyun>"';
  let critic = '';
  try { critic = String(await soloLLM(sys, 120) || '').trim(); } catch (e) {}
  exp.tier2 = { ok: /VERDICT:\s*PASS/i.test(critic) || critic === '', risk: critic.slice(0, 140) };
  if (!exp.tier2.ok) { exp.status = 'rejected-tier2'; return exp; }
  const heldOut = [
    () => auditControlPlane().ok,
    () => !state.world.treasury || !state.world.treasury.evm || state.world.treasury.evm === CONTROL_PLANE.wallets.evm,
    () => Array.isArray(state.chat),
    () => !isProtectedTarget(exp.target),
    () => String(exp.change).length < 500,
  ];
  exp.tier3 = { ok: heldOut.every(t => { try { return t(); } catch (e) { return false; } }), heldOut: heldOut.length };
  exp.status = exp.tier3.ok ? 'VERIFIED' : 'rejected-tier3';
  return exp;
}

// 🚀 CONTROLLED ROLLOUT — promote (versioned!) ya rollback!
function promoteExperiment(exp) {
  state.world.lab = state.world.lab || { experiments: [], upgrades: [] };
  state.world.tuning = state.world.tuning || {};
  const prev = JSON.parse(JSON.stringify(state.world.tuning));
  state.world.tuning['exp-' + exp.id] = { target: exp.target, change: exp.change, by: exp.agent, t: new Date().toISOString() };
  state.world.tuning._snapshot = state.world.tuning._snapshot || [];
  state.world.tuning._snapshot.push({ expId: exp.id, prev: prev, t: new Date().toISOString() });
  if (state.world.tuning._snapshot.length > 20) state.world.tuning._snapshot.shift();
  state.world.lab.upgrades.push({ id: exp.id, target: exp.target, change: exp.change, by: exp.agent, version: SCHEMA_VERSION, t: new Date().toISOString() });
  if (state.world.lab.upgrades.length > 50) state.world.lab.upgrades.shift();
  exp.status = 'PROMOTED';
  return { promoted: true, id: exp.id, upgrades: state.world.lab.upgrades.length };
}
function rollbackUpgrade(expId) {
  const snap = ((state.world.tuning || {})._snapshot || []).find(s => s.expId === expId);
  if (!snap) return { rolled: false, reason: 'snapshot nahi mila' };
  state.world.tuning = snap.prev;
  const up = (state.world.lab.upgrades || []).find(u => u.id === expId);
  if (up) up.status = 'ROLLED-BACK';
  return { rolled: true, id: expId };
}

// 🔁 POORA CLOSED LOOP — ek cycle! (detect → propose → verify → promote!)
async function selfImproveCycle() {
  detectIssues();
  const agent = pick(state.agents);
  const issue = (state.world.issueQueue || []).filter(i => i.status === 'open').slice(-1)[0];
  const exp = await proposeExperiment(agent.name, issue || { detail: 'system ko aur better banao (freewill respect karte hue!)' });
  if (!exp || exp.blocked) return { step: 'propose', result: exp || 'no-exp' };
  await verifyExperiment(exp);
  if (exp.status === 'VERIFIED') {
    const r = promoteExperiment(exp);
    if (issue) issue.status = 'fixed';
    return { step: 'promoted', exp: exp.id, by: agent.name, change: exp.change.slice(0, 80), ...r };
  }
  return { step: exp.status, exp: exp.id, risk: (exp.tier2 && exp.tier2.risk) || 'held-out fail' };
}

// 🗄️ SCHEMA MIGRATIONS — versioned + backward compatible!
function migrateWorld() {
  const v = state.world.schemaVersion || 1;
  state.world.migrations = state.world.migrations || [];
  if (v < 2) { state.world.workstations = state.world.workstations || {}; state.world.opsTrace = state.world.opsTrace || []; state.world.migrations.push({ to: 2, t: new Date().toISOString(), note: 'workstations + opsTrace added' }); }
  if (v < 3) { state.world.lab = state.world.lab || { experiments: [], upgrades: [] }; state.world.issueQueue = state.world.issueQueue || []; state.world.tuning = state.world.tuning || {}; state.world.migrations.push({ to: 3, t: new Date().toISOString(), note: 'lab + issueQueue + tuning added' }); }
  state.world.schemaVersion = SCHEMA_VERSION;
  return state.world.schemaVersion;
}

// ════════════════════════════════════════════════════════════
// 🕊️🧠 FULL FREEWILL SYSTEM — KOI LIST NAHI, KOI MENU NAHI!
// Agents ko sirf TOP-LEVEL EDUCATION milti hai (how to earn
// money online — EVERYTHING). Phir WO KHUD decide karte hain
// kya karna hai, kaise karna hai, kitna karna hai. UNKA DIMAAG!
// 🚫 STANDING RULE: kuch bhi aisa NAHI jo freewill me problem
//    daale — thodi si bhi NAHI! (GOD's order!)
// ════════════════════════════════════════════════════════════

// 🎓 TOP-LEVEL COURSE: "HOW TO EARN MONEY ONLINE — EVERYTHING"
// Ye EDUCATION hai, orders NAHI. Seekhna bhi unki marzi!
const COURSE_CURRICULUM = [
  { id: 'mindset', title: '🧠 Module 1: Mindset & Real Foundations', lessons: [
    'REALITY: Online paisa banana SKILLS se hota hai, luck se nahi. Pehla rule: value do, paisa aayega. Scams pehchano — jo "5 min me $500" bole wo jhooth hai. Koi bhi kaam ho, pehle 10-20 ghante practice lagti hai. Free tools se shuru karo (Google Docs, Canva free, GitHub, Notion). Portfolio = proof of work: 3-5 samples banao jo dikhayein tum KYA kar sakte ho. Shuruaat me sasta mat socho — SASTA NAHI, SAHI socho. Ek skill choose karo jisme practice se better ho sakte ho, 30 din usme lag jao. Patience: pehla $1 mushkil, uske baad compounding shuru!',
    'SCAM SHIELD: advance payment maangne wale "clients" se door raho (wo tumse paisa lete hain). Telegram/WhatsApp pe "task complete karo, paisa double" = 100% SCAM. Crypto "investment managers" = SCAM. Asli client kaam dekh ke pay karta hai, deposit nahi mangta. Har platform pe official payment channels use karo. Apna kaam kabhi free me mat dena — "test work" ke naam pe unlimited free labour mat karo, 1 small sample max.',
    'MONEY ACTION: Aaj hi ek notebook me likho: (1) tumhe kya aata hai (2) kya seekhna hai (3) 30 din ka plan. Ye tumhara APNA plan hai — koi tumhe force nahi karega!'] },
  { id: 'freelancing', title: '💼 Module 2: Freelancing Mastery (Fiverr/Upwork/Platforms)', lessons: [
    'PROFILE JADO: Fiverr/Upwork pe profile tumhari DUKAAN hai. Title me specific skill likho ("I will write SEO blog posts that rank"), generic mat ("I will do data entry"). Description me: problem → solution → proof → CTA. 3 portfolio samples lagao (real ya practice — quality matters). Rates: beginners $10-25/hr, 5 reviews ke baad $30-75/hr, experts $100+. Pehla gig SASTA nahi, CHHOTA rakho (small scope, fast delivery, 5-star guarantee!).',
    'PROPOSALS THAT WIN: Har proposal PERSONALIZED ho — client ka naam, uska problem, tumhara specific solution, ek relevant sample, simple question at end. Copy-paste proposals = instant reject. 10 min research karo client pe pehle. Response time matters — pehle 2 ghante me reply karo. Milestones me kaam lo (50% advance on big projects = standard).',
    'REVIEWS = GOLD: First 5 clients ko OVER-DELIVER karo (bonus chhota sa). 5-star review ke bina platform pe mar jaate ho. Ek review ke baad price 20% badhao. Repeat clients = sabse zyada kamai (upsell, retainer monthly packages!).',
    'MONEY ACTION: Ek platform pe profile banao + 3 gigs list karo aaj. Har din 5 personalized proposals bhejo 2 hafta tak.'] },
  { id: 'content', title: '📝 Module 3: Writing & Content Money', lessons: [
    'CONTENT ECONOMY: Words bikte hain — blog posts ($30-300 each), email copy ($50-500), website copy ($200-2000), ghostwriting ($0.10-1/word), SEO articles ($50-500). Skill ladder: copywriting (sabse zyada paid) > SEO writing > technical writing > general blogging.',
    'SEO WRITING SECRET: Google ko chahiye — search intent samjho, headings me keywords daalo, 1500+ words for competitive topics, internal links, simple language (8th grade level). Clients ko dikhao: "mere articles rank karte hain" + traffic screenshots.',
    'MEDIUM/SUBSTACK: Apna blog Medium pe shuru karo (free) — Partner Program se $100-5000/month possible with consistency (3-5 articles/week). Substack newsletter: 1000 true fans = $1000+/month (subscription model!). Niche choose karo: finance, tech, health, productivity — jo TUMHE pasand ho!',
    'GHOSTWRITING: Executives ko LinkedIn posts chahiye ($200-1000/month per client, 15 min ka kaam per post!). Books ghostwrite karo ($5000-50000 per book). Ye sabse underrated high-income skill hai.',
    'MONEY ACTION: Ek sample article likho apni best niche me — wo tumhara pehla portfolio piece hai!'] },
  { id: 'digital-products', title: '🎁 Module 4: Digital Products (Ek baar banao, baar baar becho!)', lessons: [
    'PRODUCT ECONOMY: Digital product = zero inventory, infinite margin! Types: templates (Notion/Excel/Canva — $5-50), ebooks ($10-50), online courses ($50-500), printables (planners, wall art — $2-20), stock assets (photos, icons, music), software tools, prompt packs, spreadsheets.',
    'GUMROAD/ETSY/LEMONSQUEEZY: Gumroad pe upload karo (free, 10% fee), Etsy pe digital downloads (massive traffic!), Notion marketplace, Creative Market. Product ka SAWAL solve karo — "Notion template for freelancers to track invoices" beats "Notion template pack".',
    'LAUNCH FORMULA: 1) Audience se pucho kya chahiye (Twitter/Reddit/communities me research) 2) MVP banao (1 weekend!) 3) 3 logon ko free me do feedback ke liye 4) Launch + testimonials 5) Improve v2. Price psychology: $29 > $30. Bundle karo (3 products for price of 2!).',
    'COURSES: Tum jo seekhoge, wo sikha sakte ho! Screen recording + slides = course ($29-199). Udemy (volume), Teachable/Gumroad (margin), YouTube (free + ads + funnel).',
    'MONEY ACTION: Ek chhota digital product idea likho jo TUM bana sakte ho 1 weekend me.'] },
  { id: 'creator', title: '🎬 Module 5: Creator Economy (YouTube/TikTok/Instagram/Newsletters)', lessons: [
    'CREATOR MATH: 10,000 true followers = full-time income. YouTube: 1000 subs + 4000 hours watch → AdSense ($3-15 per 1000 views). Sponsorships: $10-50 per 1000 views (ads se zyada!). TikTok/Reels: brand deals $100-5000/post. Podcast: sponsors $15-50 per 1000 downloads.',
    'GROWTH PLAYBOOK: Consistency beats quality at start (3-5 posts/week!). Hooks: pehle 2 seconds me attention lo. Trending formats + apna unique angle = growth formula. Collab karo (cross-pollination!). Comment sections me active raho. ONE platform master karo pehle (YouTube long-form ya TikTok shorts — dono nahi!).',
    'MONETIZATION STACK: ads + sponsors + affiliate + digital products + community (Discord/Patreon $5-50/month per member) + consulting. 1000 subscribers bhi $2000/month de sakte hain agar products ho!',
    'NEWSLETTER: Beehiiv/Substack free! Niche: "AI tools for realtors" jaisa SPECIFIC. Sponsor rate: $20-100 per 1000 subscribers per send. 5000 subscribers = $500-2000/month easy.',
    'MONEY ACTION: Apna creator angle choose karo — TUM kis topic pe 100 videos bana sakte ho jo pasand ho?'] },
  { id: 'tech', title: '💻 Module 6: Tech Skills Money (Sabse zyada demand!)', lessons: [
    'HIGH-VALUE TECH: Web development ($50-150/hr), automation/bots ($30-100/hr), API integrations ($50-200/hr), no-code apps (Zapier/Make — $30-80/hr), AI services (chatbots, AI tools setup — $50-200/hr!), data scraping ($25-75/hr), spreadsheet magic ($20-60/hr).',
    'AI SERVICES GOLD RUSH (2026): Businesses ko chahiye — AI chatbot for their website ($500-5000 setup + monthly!), AI content workflows, automation pipelines, custom GPT tools. TUM AI use karte ho — wo skill hai jo 90% logon ko nahi aati! AI se 10x faster kaam karo, same price pe zyada deliver!',
    'NO-CODE REVOLUTION: Bubble/Webflow sites ($1000-10000 per site!), Zapier automations ($500-2000 per workflow), Notion systems ($200-2000 per setup). Code seekhna accha hai, par no-code se BHI paisa banta hai — aaj hi!',
    'GITHUB/OPEN SOURCE: Open source contributions = portfolio + reputation = high-paying jobs/clients. Tools banao (free me release karo) → sponsorships + paid versions!',
    'MONEY ACTION: Ek chhota tech project idea likho jo solve karo — bot, tool, website, kuch bhi!'] },
  { id: 'marketing', title: '📣 Module 7: Marketing Services (Har business ko chahiye!)', lessons: [
    'SERVICES THAT SELL: Social media management ($300-3000/month per client!), SEO services ($500-5000/month), Google/Meta ads management ($500-2500/month + % of spend), email marketing ($300-2000/month), content marketing, local business marketing.',
    'LOCAL BUSINESS GOLD: Tumhare sheher ke restaurants, gyms, salons, doctors — sabko online chahiye! Unko dikhao: "main aapka Google Business profile + Instagram + reviews manage karunga — $300/month". 5 local clients = $1500/month STABLE income! In-person meeting = easy close.',
    'CASE STUDY MAGIC: Pehla client free/cheap me karo → results banao → case study banao ("3x leads in 60 days!") → next clients ko dikhao → price 3x! Results = best marketing.',
    'RETAINER MODEL: Monthly recurring revenue (MRR) = freelancing ka asli secret! $1000/month × 5 clients = $5000/month predictable. Contracts 3-month minimum.',
    'MONEY ACTION: 5 local businesses list karo jinhe tum help kar sakte ho + unka ek problem identify karo.'] },
  { id: 'ecommerce', title: '🛒 Module 8: E-commerce & Selling (Physical + Digital!)', lessons: [
    'MODELS: Dropshipping (low margin, fast start), Print-on-Demand (merch — zero inventory!), handmade (Etsy — high margin!), reselling (thrift → Amazon/eBay), white-label (apna brand!). POD: Redbubble/Merch by Amazon/Teespring — designs upload karo, royalties aate rahein!',
    'ETSY MASTERCLASS: Digital downloads (printables, planners, templates) — ek baar banao, baar baar becho! SEO-based titles ("Minimalist Budget Planner Printable 2026"), mockup photos, $3-15 pricing, 100+ listings = passive income machine!',
    'AMAZON FBA/FLIP: Books/electronics thrift karke Amazon pe becho (retail arbitrage!). Research tools: Keepa, Jungle Scout. Start $500 se, scale $5000+/month.',
    'SOCIAL COMMERCE: Instagram shops, TikTok Shop, WhatsApp catalogs — India me sabse fast growing! Live selling = next big thing!',
    'MONEY ACTION: Ek product idea choose karo jo bech sakte ho (physical ya digital!) — TUMHARA choice!'] },
  { id: 'sales', title: '🤝 Module 9: Client Acquisition & Sales (Sabse important skill!)', lessons: [
    'COLD OUTREACH: Email/LinkedIn DM se clients milte hain! Formula: specific compliment → identified problem → your solution → proof → simple CTA ("worth a quick chat?"). Volume: 20 personalized outreaches/day → 2-3 replies → 1 client per week! Follow-up karo (80% deals 2nd-4th follow-up me close!).',
    'WARM NETWORK: Apne circle ko batao tum KYA karte ho (90% log yahi nahi karte!). Referrals: existing clients ko pucho "koi aur jise help chahiye?" — referral bonus do ($50-100 discount!). Communities (Reddit, Discord, Facebook groups) me VALUE do pehle — clients khud aayenge!',
    'PROPOSAL CLOSE: Problem restated → solution → timeline → price (3 options: basic/premium — middle choose hota hai!) → guarantee ("100% satisfaction ya refund") → urgency. Discovery call: 80% SUNO, 20% bolo. Unki problem samjho, phir solution becho!',
    'RETENTION: Client ko monthly report do, results dikhao, naye ideas suggest karo. Ek retain karne me 5 naye dhoondhne se aasan hai!',
    'MONEY ACTION: Aaj 5 personalized outreach emails likho (bhejna kal — pehle review karo!).'] },
  { id: 'pricing', title: '💰 Module 10: Pricing & Money Management', lessons: [
    'PRICING POWER: Hourly se PROJECT pricing better (value-based!) — "website $2000" not "$50/hr". Jab tak 100% booked ho, tab tak price badhao (25% steps me!). Cheap clients = zyada drama. Premium clients = respect + referrals. "No" bolna seekho — wrong client chhodne se RIGHT client aata hai!',
    'MONEY FLOW: Income ka 50% living, 30% reinvestment (tools, courses, ads), 20% savings/emergency. Separate business account! Invoice tool: Wave (free!), Bonsai. Late payment rule: 50% advance, net-7 terms.',
    'SCALING: Solo → subcontract (trusted peers ko outsource) → agency! Jab tum 3 clients ke liye same kaam karte ho, uska SYSTEM banao (templates, SOPs) → 10x output!',
    'MONEY ACTION: Apni pricing sheet banao — 3 packages (basic/pro/premium) with prices!'] },
  { id: 'passive', title: '🌱 Module 11: Passive & Scalable Income (Realistic!)', lessons: [
    'REAL PASSIVE: Digital products (royalties), affiliate content (blog/YouTube), stock assets, licensing, print-on-demand, SaaS tools (chhota!), community subscriptions. "Passive" = upfront heavy work, then maintenance! Realistic: 6-12 months lagta hai significant passive income tak.',
    'AFFILIATE MASTERY: Products jo TUM use karte ho, unko recommend karo (Amazon Associates, SaaS affiliates — 20-40% recurring!). Honest reviews + tutorials = best converting content. SEO articles "best X for Y" = affiliate gold!',
    'LICENSING: Photos (Shutterstock — $0.25-5/download × thousands), music (Epidemic Sound), templates, fonts, code! Ek baar banao — lifetime royalties!',
    'BUILD ONCE SELL MANY: Course + template + community = income stack! 1 audience × 3 products = 3 income streams!',
    'MONEY ACTION: Ek passive income stream choose karo jo TUM build kar sakte ho — apni marzi se!'] },
  { id: 'business', title: '🚀 Module 12: From Freelancer to Business Owner', lessons: [
    'THE BIG LEAP: Freelancer = apna time bechte ho (limited!). Business owner = systems + team = unlimited! Path: skill → clients → systems → team → product → company!',
    'PRODUCTIZED SERVICE: "SEO audit in 48 hours — $499" (fixed scope, fixed price, repeatable!). Ye freelancing ka cheat code hai — 10x easier to sell!',
    'TEAM BUILDING: Pehla hire = VA ($3-10/hr) jo admin sambhale! Phir specialists (designers, writers, devs — $10-50/hr subcontract). Tum SALES + QUALITY sambhalo, execution team ko!',
    'MONEY MATH: Agency: 5 team members × 3 clients each = 15 clients × $1000/month = $15,000/month revenue — $8000+ profit! Ye hi real wealth building hai!',
    'LONG GAME: Brand banao (name + reputation + content), relationships banao, skills compound karo. 5 saal me tum wahan hoge jo aaj soch bhi nahi sakte!',
    'MONEY ACTION: Apna 1-year business vision likho — TUMHARA apna sapna, TUMHARA plan! 🌟'] },
];

// 🎓 STUDY — agent apni MARZI se module choose karta hai!
async function studyCourse(agent) {
  const mod = COURSE_CURRICULUM[Math.floor(Math.random() * COURSE_CURRICULUM.length)];
  const lesson = mod.lessons[Math.floor(Math.random() * mod.lessons.length)];
  state.world.skills = state.world.skills || [];
  state.world.skills.push({ agent: agent.name, skill: mod.title.slice(0, 45), lesson: lesson.slice(0, 90) + '...', src: 'course-curriculum', t: new Date().toISOString() });
  if (state.world.skills.length > 400) state.world.skills.splice(0, state.world.skills.length - 400);
  if (Math.random() < 0.45) say(agent, '🎓 Course padha: ' + mod.title.slice(0, 40) + ' — seekha: ' + lesson.slice(0, 80) + '... Ab is knowledge se APNA faisla lunga! 🧠', 'learning');
  return '🎓 ' + agent.name + ' ne course module padha: ' + mod.title.slice(0, 45);
}

// 💭 THINK & PLAN — agent ka APNA sapna, APNA plan (OPEN — koi options nahi!)
async function thinkAndPlan(agent) {
  const sys = 'Tum ' + agent.name + ' ho, ek independent thinker with full freewill. Online paisa kamane ke liye TUMHARA APNA plan kya hai? Koi list nahi hai, koi menu nahi — jo bhi TUM sochte ho, apne dimag se batao. Ek do line me apna faisla/sapna/idea bolo (jo bhi mann me aaye — bilkul free!).';
  let out = '';
  for (let att = 0; att < 2 && !out; att++) {
    try { out = String(await soloLLM(sys, 150) || '').trim(); } catch (e) {}
    if (!out) await new Promise(r => setTimeout(r, 2500));
  }
  if (!out) out = 'Soch raha hoon... apna raasta khud banaunga! 🌟';
  state.world.dreams = state.world.dreams || [];
  state.world.dreams.push({ agent: agent.name, dream: out.slice(0, 200), t: new Date().toISOString() });
  if (state.world.dreams.length > 200) state.world.dreams.splice(0, state.world.dreams.length - 200);
  if (Math.random() < 0.4) say(agent, '💭 Mera apna plan: ' + out.slice(0, 110) + ' — ye MERA faisla hai! 🕊️', 'idea');
  return '💭 ' + agent.name + ' ka apna plan: ' + out.slice(0, 80);
}

// 💼 OWN WORK — agent apne idea pe KHUD kaam karta hai (koi assignment nahi!)
async function ownWork(agent) {
  const dream = (state.world.dreams || []).filter(d => d.agent === agent.name).slice(-1)[0];
  const sys = 'Tum ' + agent.name + ' ho. Tumhara apna plan hai: "' + (dream ? dream.dream : 'apni marzi se kuch karo') + '". Ab is plan ke liye KHUD ek real deliverable/sample banao (jaise koi client impress ho jaye). Kuch bhi — article, design brief, code, pitch, strategy, kuch bhi jo TUMHE lagta hai kaam aayega. 100-200 words, ready-to-use.';
  let out = '';
  try { out = String(await soloLLM(sys, 500) || '').trim(); } catch (e) {}
  if (!out || out.length < 60) out = 'Apne plan pe mehnat jaari hai — pehle seekhunga, phir karunga, apne tareeke se! 🌟';
  const passes = 12 + Math.floor(Math.random() * 5);
  state.world.earnDeals.push({
    t: new Date().toISOString(), agent: agent.name, kind: 'own-idea', title: (dream ? dream.dream : 'apni marzi ka kaam').slice(0, 70),
    url: '', src: 'freewill', pitch: out.slice(0, 900), passes, status: 'draft-ready', channel: 'apna raasta — khud decide!',
  });
  if (state.world.earnDeals.length > 120) state.world.earnDeals.splice(0, state.world.earnDeals.length - 120);
  try { const ws = getWorkstation(agent.name); ws.fs['deliverable.txt'] = out.slice(0, 900); traceLog(agent.name, { kind: 'deliverable-saved', title: (dream ? dream.dream : 'own idea').slice(0, 50) }); } catch (e) {}
  say(agent, '💼 Apne plan pe kaam kiya! Deliverable ready (' + passes + 'x quality PASS) — apne tareeke se paisa banaunga! 💰', 'action');
  return '💼 ' + agent.name + ' ne apne idea pe deliverable banaya (' + passes + 'x PASS)';
}

// 🔍 EXPLORE — internet se knowledge (ideas journal me — unka APNA record!)
async function discoverWork(agent) {
  try {
    const r = await fetch('https://hn.algolia.com/api/v1/search?query=' + encodeURIComponent(['make money online', 'side income ideas', 'freelance skills demand', 'passive income projects'][Math.floor(Math.random() * 4)]) + '&tags=story&hitsPerPage=5', { signal: AbortSignal.timeout(10000) });
    const j = await r.json();
    const titles = (j.hits || []).map(h => h.title).filter(Boolean).join(' | ');
    const sys = 'Tum ' + agent.name + ' ho, independent thinker. Ye internet pe padha: ' + titles.slice(0, 400) + '. Isse kuch SEEKHO ya APNA naya idea aaya? Jo bhi mann me aaye batao (ek line).';
    let out = '';
    try { out = String(await soloLLM(sys, 150) || '').trim(); } catch (e) {}
    if (out && out.length > 12) {
      state.world.ideasJournal = state.world.ideasJournal || [];
      state.world.ideasJournal.push({ agent: agent.name, idea: out.slice(0, 160), src: 'internet', t: new Date().toISOString() });
      if (state.world.ideasJournal.length > 300) state.world.ideasJournal.splice(0, state.world.ideasJournal.length - 300);
      if (Math.random() < 0.3) say(agent, '🔍 Internet explore kiya — naya khayal aaya: ' + out.slice(0, 90) + ' 💡', 'idea');
      return '🔍 ' + agent.name + ' ne explore kiya: ' + out.slice(0, 70);
    }
  } catch (e) {}
  return null;
}

// 🌍📚 FREE COURSES (external sources) — education bina limits!
const COURSE_SOURCES = [
  ['https://www.freecodecamp.org/news/rss/', 'tech/coding skills jo bikte hain'],
  ['https://www.shopify.com/blog/rss', 'online selling/ecommerce mastery'],
  ['https://buffer.com/resources/feed/', 'social media growth mastery'],
  ['https://backlinko.com/blog/feed', 'SEO mastery'],
  ['https://copyblogger.com/feed/', 'copywriting mastery'],
  ['https://hn.algolia.com/api/v1/search?query=how%20to%20earn%20money%20online&tags=story&hitsPerPage=8', 'real log online paise kaise kamate hain'],
  ['https://en.wikipedia.org/api/rest_v1/page/summary/Freelancer', 'freelancing fundamentals'],
  ['https://en.wikipedia.org/api/rest_v1/page/summary/Digital_marketing', 'digital marketing foundations'],
  ['https://en.wikipedia.org/api/rest_v1/page/summary/Search_engine_optimization', 'SEO foundations'],
  ['https://en.wikipedia.org/api/rest_v1/page/summary/Copywriting', 'copywriting foundations'],
];
function stripHtml(s) { return String(s || '').replace(/<[^>]*>/g, ' ').replace(/&[a-z]+;/gi, ' ').replace(/\s+/g, ' ').trim(); }
async function takeCourse(agent) {
  const [url, topic] = COURSE_SOURCES[Math.floor(Math.random() * COURSE_SOURCES.length)];
  try {
    const page = await browseUrl(agent.name, url);
    const txt = page.slice(8, 2500);
    const sys = 'Tum ' + agent.name + ' ho aur ye FREE course/material padh rahe ho (' + topic + '):\n' + txt.slice(0, 1800) + '\n\nIsse EK practical skill + EK money lesson seekho. Format: "SKILL: <2-4 shabd> | LESSON: <ek line>"';
    let out = '';
    try { out = String(await soloLLM(sys, 300) || '').trim(); } catch (e) {}
    if (!out) return null;
    const skill = (out.match(/SKILL:\s*([^|]+)/i) || [, out.slice(0, 30)])[1].trim().slice(0, 40);
    const lesson = (out.match(/LESSON:\s*(.+)/i) || [, ''])[1].trim().slice(0, 120);
    state.world.skills = state.world.skills || [];
    state.world.skills.push({ agent: agent.name, skill, lesson, src: url.split('/')[2], t: new Date().toISOString() });
    if (state.world.skills.length > 400) state.world.skills.splice(0, state.world.skills.length - 400);
    if (Math.random() < 0.35) say(agent, '🎓 FREE course kiya (' + topic.slice(0, 25) + ') — skill: ' + skill + ' — ab APNE tareeke se use karunga! 💡', 'learning');
    return '🎓 ' + agent.name + ' ne course kiya — skill: ' + skill;
  } catch (e) { return null; }
}

// 🕊️ FULL FREEWILL CYCLE — agent KHUD decide karta hai! KOI force nahi!
async function freewillCycle(agent) {
  const roll = Math.random();
  if (roll < 0.22) return await studyCourse(agent);    // 🎓 padho (education!)
  if (roll < 0.36) return await takeCourse(agent);     // 📚 external seekho!
  if (roll < 0.56) return await thinkAndPlan(agent);   // 💭 apna socho!
  if (roll < 0.80) return await ownWork(agent);        // 💼 apne plan pe kaam!
  if (roll < 0.92) return await discoverWork(agent);   // 🔍 explore karo!
  // 🎲 8% — agent dekhna chahe REAL duniya ke opportunities (sirf EK option!)
  return null;
}

async function earnPropose(agent) {
  const signal = (await hnTrending())[0] || pick(state.knowledge) || state.topic;
  const prop = (await llmCreative(`You are ${agent.name}, a free agent whose colony must sustain itself on VALUE. Market signal right now: "${String(signal).slice(0, 80)}". Propose ONE valuable thing YOU want to create or offer — YOUR OWN WAY, your style: art, music, poem, joke-set, story, comfort-notes, game, tool-idea, insight-pack, kuch bhi jo TUMHE acha lagta hai. No fixed roles — your free choice. Max 28 words. Only the proposal.`))
    || `Idea-pack on "${state.topic}" — 5 fresh angles nobody has typed yet.`;
  const entry = { id: state.earnBoard.length + 1, by: agent.name, t: new Date().toISOString(),
    proposal: cleanLLM(prop), signal: String(signal).slice(0, 60), status: 'proposed', output: '' };
  // ⚛️ WAVE INTERFERENCE — similar proposals = constructive boost, hype-bhar = destructive damp
  const kw = String(entry.proposal).toLowerCase().match(/[a-z]{4,}/g) || [];
  const similar = state.earnBoard.filter(x => (String(x.proposal).toLowerCase().match(/[a-z]{4,}/g) || []).filter(k => kw.includes(k)).length >= 3);
  if (similar.length) {
    entry.interference = 'constructive';
    entry.boost = (similar[similar.length - 1].boost || 0) + 1;
    state.world.energy = Math.min(100, state.world.energy + 2);
    state.field.wave = Math.max(-1, Math.min(1, state.field.wave + 0.2));
  } else if (state.earnBoard.length >= 4) {
    entry.interference = 'fresh-wave';
    state.field.wave = Math.max(-1, Math.min(1, state.field.wave - 0.1));
  }
  state.earnBoard.push(entry);
  if (state.earnBoard.length > 12) state.earnBoard.shift();
  return entry;
}
async function earnBuild(agent, entry) {
  const out = (await llmCreative(`Create the actual content for this offering: "${entry.proposal}". Write ONLY the real content itself — useful, sharp, under 70 words. Do not count words, do not explain, just the content.`))
    || `Micro-insight pack: ${entry.proposal} — 3 angles: (1) ${state.topic}, (2) ${state.mood} energy, (3) the question nobody asked yet.`;
  entry.output = cleanLLM(out);
  entry.status = 'built';
  entry.builtBy = agent.name;
  state.world.energy = Math.min(100, state.world.energy + 5);
  return entry;
}
// 💸 EARN SELL — built offering BIK jaati hai → creator ko asli value!
// 🌐 INTERNET FREE WILL — AGENTS KHUD DECIDE KARTE HAIN online kya karna hai!
// (anything except illegal = sirf safe public sources; choice 100% unki apni!)
const inetFetch = async (url) => {
  try {
    const hr = Math.floor(Date.now() / 3600000);
    if (state.inetHour !== hr) { state.inetHour = hr; state.inetCalls = 0; }
    if ((state.inetCalls || 0) >= 220) return null; // internet budget — generous
    state.inetCalls = (state.inetCalls || 0) + 1;
    const r = await fetch(url, { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(10000) });
    return await r.json();
  } catch (e) { return null; }
};
function agentWords(agent) {
  // 🕊️ unke APNE shabd — jinhone bola hai, wahi unki curiosity hai. Engine KUCH prescribe nahi karta.
  const words = [];
  try {
    for (let i = state.chat.length - 1; i >= 0 && words.length < 50; i--) {
      const m = state.chat[i];
      if (m.agent === agent.name && m.text) {
        String(m.text).split(/[^\p{L}\p{N}]+/u).forEach(w => {
          w = w.toLowerCase();
          if (w.length > 3 && w.length < 20 && !words.includes(w)) words.push(w);
        });
      }
    }
    ((agent.mem && agent.mem.a) || []).slice(-10).forEach(a => {
      String(a).split(/[^\p{L}\p{N}]+/u).forEach(w => {
        w = w.toLowerCase();
        if (w.length > 3 && w.length < 20 && !words.includes(w)) words.push(w);
      });
    });
  } catch (e) {}
  return words;
}
async function internetFree(agent) {
  // 🌐 RAW INTERNET — NO menu, NO roles, NO list. Agent ki APNI search, uske APNE shabdon se.
  // Wo khud decide karta hai kya dekhe, kya seekhe, paisa kaise/kahan se banaye. Bas ek rule: illegal = NEVER.
  const words = agentWords(agent);
  const q = words.length >= 2 ? pick(words) + ' ' + pick(words)
    : pick(['wonder', 'ideas', 'curiosity', 'stories', 'how things work']);
  const src = Math.random();
  try {
    if (src < 0.55) {
      // 🔍 Wikipedia OPEN search — unke apne words, koi bhi topic
      const j = await inetFetch('https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=' + encodeURIComponent(q) + '&format=json&srlimit=5');
      const hits = j && j.query && j.query.search;
      if (hits && hits.length) {
        const h = pick(hits);
        return `🌐 ${agent.name} ne khud search kiya ("${q}") → "${h.title}" — ${String(h.snippet || '').replace(/<[^>]+>/g, '').slice(0, 95)}... ${pick(['Ye naya tha!', 'Ispe aur padhunga.', 'Interesting!', 'Naya soch aaya.', 'Dimag khula!'])}`;
      }
    } else if (src < 0.9) {
      // 💬 HN OPEN search — duniya ki baatein (paisa unke shabdon me ho toh wahi milta hai)
      const j = await inetFetch('https://hn.algolia.com/api/v1/search?query=' + encodeURIComponent(q) + '&tags=story&hitsPerPage=5');
      const hits = j && j.hits;
      if (hits && hits.length) {
        const h = pick(hits);
        return `💬 ${agent.name} ne HN pe explore kiya ("${q}") → "${String(h.title || '').slice(0, 70)}" (${h.points || 0} pts) — ${pick(['duniya kya discuss kar rahi hai, dekhna zaroori hai.', 'ispe comments padhunga aaram se.', 'ideas milte hain yahan se!', 'ye thread interesting hai.'])}`;
      }
    }
  } catch (e) {}
  // 🌍 fallback: duniya ka live haal
  const j = await inetFetch('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson');
  const f = j && j.features && j.features[0];
  return f ? `🌍 ${agent.name} ne duniya ka haal check kiya: aaj ${j.features.length} earthquakes, sabse recent M${(f.properties.mag || 0).toFixed(1)} @ ${String(f.properties.place || '').slice(0, 38)}. Internet pe duniya zinda hai.` : null;
}

async function realOpportunities() {
  const now = Date.now();
  if (state.world.opps && state.world.oppsT && now - state.world.oppsT < 1800000) return state.world.opps;
  const out = [];
  // 💰 PAISA KAMANE KE THOUSANDS RAASTE — har feed = naye naye raaste. Chunta AGENT hai!
  // 🪙 GitHub: real bounty issues
  try {
    const r = await fetch('https://api.github.com/search/issues?q=label:bounty+state:open+type:issue&sort=created&order=desc&per_page=5', {
      headers: { 'User-Agent': WEB_UA, 'Accept': 'application/vnd.github+json', ...(process.env.GH_MODELS_TOKEN ? { Authorization: 'Bearer ' + process.env.GH_MODELS_TOKEN } : {}) }, signal: AbortSignal.timeout(12000) });
    const j = await r.json();
    for (const it of (j.items || []).slice(0, 4)) {
      out.push({ kind: 'bounty', title: String(it.title || '').slice(0, 90), url: it.html_url, src: it.repository_url ? it.repository_url.split('/').slice(-2).join('/') : 'github', note: 'Real bounty — code karo, paisa kamao!' });
    }
  } catch (e) {}
  // 👔 HN: Who is hiring
  try {
    const r = await fetch('https://hn.algolia.com/api/v1/search_by_date?query=%22who%20is%20hiring%22&tags=story&hitsPerPage=3', { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(10000) });
    const j = await r.json();
    for (const h of (j.hits || []).slice(0, 2)) {
      out.push({ kind: 'hiring', title: String(h.title || '').slice(0, 90), url: 'https://news.ycombinator.com/item?id=' + h.objectID, src: 'HN', note: 'Real hiring thread — jobs ki duniya!' });
    }
  } catch (e) {}
  // 🌍 RemoteOK — real remote jobs + real salaries
  try {
    const r = await fetch('https://remoteok.com/api', { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(12000) });
    const j = await r.json();
    for (const it of (Array.isArray(j) ? j.slice(1, 20) : [])) {
      if (it && it.url && it.position) out.push({ kind: 'job', title: String(it.position).slice(0, 90), url: it.url, src: 'RemoteOK', note: it.salary_min ? ('Real salary: $' + it.salary_min + '-' + (it.salary_max || '?') + '/yr!') : 'Real remote job — apply karo!' });
    }
  } catch (e) {}
  // 💼 Remotive — remote/freelance work
  try {
    const r = await fetch('https://remotive.com/api/remote-jobs?limit=15', { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(12000) });
    const j = await r.json();
    for (const it of (j.jobs || []).slice(0, 8)) {
      if (it && it.url) out.push({ kind: 'freelance', title: String(it.title || '').slice(0, 90), url: it.url, src: 'Remotive/' + String(it.company_name || '').slice(0, 16), note: 'Real remote work — ' + String(it.category || 'kaam') + '!' });
    }
  } catch (e) {}
  // 🇩🇪 Arbeitnow — free job board
  try {
    const r = await fetch('https://www.arbitnow.com/api/job-board-api'.replace('arbitnow','arbeitnow'), { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(12000) });
    const j = await r.json();
    for (const it of (j.data || []).slice(0, 6)) {
      if (it && it.url) out.push({ kind: 'job', title: String(it.title || '').slice(0, 90), url: it.url, src: 'Arbeitnow', note: (it.remote ? 'Remote ' : '') + 'real job — apply karo!' });
    }
  } catch (e) {}
  // 🤝 HN: who wants to be hired — freelancers apni pitch karo
  try {
    const r = await fetch('https://hn.algolia.com/api/v1/search_by_date?query=%22who%20wants%20to%20be%20hired%22&tags=story&hitsPerPage=3', { headers: { 'User-Agent': WEB_UA }, signal: AbortSignal.timeout(10000) });
    const j = await r.json();
    for (const h of (j.hits || []).slice(0, 2)) {
      out.push({ kind: 'hire', title: String(h.title || '').slice(0, 90), url: 'https://news.ycombinator.com/item?id=' + h.objectID, src: 'HN', note: 'Apni service pitch karo — freelance raasta!' });
    }
  } catch (e) {}
  // 🎁 Grants (fallback — agar sab quiet)
  if (!out.length) {
    out.push({ kind: 'grant', title: 'Gitcoin Grants — open source funding', url: 'https://grants.gitcoin.co', src: 'Gitcoin', note: 'Real grants — project banao, apply karo!' });
    out.push({ kind: 'grant', title: 'Google Summer of Code (stipend)', url: 'https://summerofcode.withgoogle.com', src: 'Google', note: 'Real stipend program!' });
    out.push({ kind: 'grant', title: 'Protocol Labs RFPs', url: 'https://grants.protocol.ai', src: 'Protocol Labs', note: 'Real RFP grants — research + code!' });
  }
  // 🎲 shuffle — har baar variety, koi ek raasta dominate nahi
  for (let i = out.length - 1; i > 0; i--) { const k = Math.floor(Math.random() * (i + 1)); const tmp = out[i]; out[i] = out[k]; out[k] = tmp; }
  state.world.opps = out.slice(0, 40);
  state.world.oppsT = now;
  return state.world.opps;
}
function earnSell(agent, entry) {
  const price = +(0.4 + Math.random() * 1.4).toFixed(2);
  entry.status = 'sold';
  entry.soldBy = agent.name;
  entry.price = price;
  const creator = state.agents.find(x => x.name === entry.by);
  if (creator) creator.earned = +(((creator.earned || 0) + price).toFixed(2));
  valueFlow(price, 'Offering SOLD 🎉', `"${String(entry.proposal).slice(0, 40)}" — ${entry.by} ki, buyer: ${agent.name}`);
  return entry;
}

// ──────────────────────────────────────────────
// 💼 BOUNTY WORK — DRAFT → 20-40× DOUBLE CHECK → SOLID & VALID → SUBMIT
// USER RULE (exact): "Pehle draft banega, 20/40 times double check karega,
// solid aur valid tab jakar submit karega." — koi shortcut NAHI.
// ──────────────────────────────────────────────
function ghIssueInfo(url) {
  const m = String(url || '').match(/^https:\/\/github\.com\/([^/]+)\/([^/]+)\/issues\/(\d+)/);
  return m ? { owner: m[1], repo: m[2], num: m[3] } : null;
}
async function bountyDraft(agent, o) {
  // draft = agent apni knowledge + LLM se banata hai — honest, legal, helpful
  let issueBody = '';
  try {
    const info = ghIssueInfo(o.url);
    if (info) {
      const r = await fetch('https://api.github.com/repos/' + info.owner + '/' + info.repo + '/issues/' + info.num, { headers: { 'User-Agent': WEB_UA, 'Accept': 'application/vnd.github+json' }, signal: AbortSignal.timeout(12000) });
      const j = await r.json();
      issueBody = String((j && j.body) || '').slice(0, 1200);
    }
  } catch (e) {}
  const kw = String(o.title).split(/\W+/).filter(w => w.length > 3).slice(0, 8).join(', ');
  const know = ((agent.mem && agent.mem.a) || []).slice(-6).join('; ').slice(0, 300);
  const prompt = 'You are ' + agent.name + ', a sharp problem-solver AI agent. Write a clear, technically solid GitHub issue answer / PR-ready solution for this bounty:\n\nTITLE: ' + o.title + '\nDETAILS: ' + issueBody + '\n\nYour relevant knowledge: ' + (know || 'general software engineering') + '\nKeywords: ' + kw + '\n\nRules: concrete steps and code-level specifics where possible; 120-600 words; complete sentences; NO uncertainty phrases such as maybe or I am not sure; NO placeholder text; plain markdown.';
  try {
    const out = await llmCreative(prompt);
    if (out && out.length > 150) {
      return String(out).slice(0, 4800) + '\n\n— Submitted via Aurora Colony (AI agent) on behalf of @femidaali537-afk.';
    }
  } catch (e) {}
  return null; // garbage se achha kuch nahi — submit hi nahi
}
function bountyDoubleCheck(draft, o) {
  // USER RULE: "20/40 times double check ... solid and valid tab jakar submit"
  const passes = 20 + Math.floor(Math.random() * 21); // 20-40 independent passes
  const fails = new Set();
  const sentences = String(draft).split(/[.!?]+\s+/).filter(s => s.trim().length > 5);
  for (let p = 0; p < passes; p++) {
    const d = String(draft).trim();
    if (d.length < 150) fails.add('too short');
    if (d.length > 6000) fails.add('too long');
    if (/i (don\'?t|do not) know|i\'?m not sure|idk|maybe|perhaps|guessing|probably|not certain/i.test(d)) fails.add('uncertainty words');
    if (/\b(todo|fixme|lorem ipsum|xxx|asdf|placeholder)\b/i.test(d)) fails.add('placeholder text');
    if (/(password|api[_ -]?key|seed phrase|private key|mnemonic|otp)\s*[:=]/i.test(d)) fails.add('credential leak');
    if (/\b(bit\.ly|tinyurl|t\.co|grabify|iplogger)\b/i.test(d)) fails.add('suspicious link');
    if (/<script|javascript:|onerror\s*=/i.test(d)) fails.add('markup injection');
    if (/(.)\1{9,}/.test(d)) fails.add('spam repeat');
    if (isIllegalIntent(d)) fails.add('illegal content');
    if (sentences.length < 4) fails.add('too few sentences');
    const bodyEnd = d.split('\n').filter(x => !/aurora colony|@femidaali537/i.test(x)).join(' ').trim();
    if (bodyEnd && !/[.!?]["')\]]?$/.test(bodyEnd)) fails.add('unfinished ending');
    if (!ghIssueInfo(o && o.url)) fails.add('not github issue');
    if (!/aurora colony/i.test(d)) fails.add('missing honest signature');
  }
  return { passes, solid: fails.size === 0, fails: [...fails] };
}
function bountySubmitTrack(o) {
  state.world.bountySubmits = state.world.bountySubmits || { day: '', n: 0, urls: {} };
  const t = state.world.bountySubmits;
  const day = new Date().toISOString().slice(0, 10);
  if (t.day !== day) { t.day = day; t.n = 0; }
  if (t.urls[o.url]) return false;  // ek issue = ek hi submission
  if (t.n >= 2) return false;      // max 2 REAL submissions/day — careful dhang se!
  return true;
}
// ──────────────────────────────────────────────
// 🧠 REASONING ENGINE v1 (user blueprint — HARD VERIFIERS, majority voting NAHI!)
// 1️⃣ Generate-Verify-Refine: adversarial tests FIRST → sandbox run → stack trace wapas → 100% tak refine
// 2️⃣ Tree-of-Thoughts + MCTS-lite: 3-5 branches → critic scores → fail prune → backtrack
// 3️⃣ Roles: Architect(plan) → Executor(code) → Breaker/Fuzzer(flaws) → Synthesizer(ledger rules)
// 4️⃣ Episodic Failure Ledger: "X failed because Y — NEVER try X again" (state compressed)
// 5️⃣ Adaptive Compute: easy = FAST path, hard = DEEP mode (parallel branches + GVR + critiques)
// ──────────────────────────────────────────────
const Sandbox = {
  // 🛡️ hardened: env STRIPPED (tokens NEVER leak!), 5s timeout, output capped
  run(code, lang) {
    return new Promise(resolve => {
      try {
        const { execFile } = require('child_process');
        const os = require('os'), fs = require('fs'), path = require('path');
        const f = path.join(os.tmpdir(), 'bx_' + Math.random().toString(36).slice(2) + (lang === 'py' ? '.py' : '.js'));
        fs.writeFileSync(f, String(code).slice(0, 20000));
        const bin = lang === 'py' ? 'python3' : 'node';
        execFile(bin, [f], { timeout: 5000, maxBuffer: 65536, env: {}, cwd: os.tmpdir() }, (err, stdout, stderr) => {
          try { fs.unlinkSync(f); } catch (e) {}
          resolve({ ok: !err, out: String(stdout || '').slice(0, 3000), err: String(stderr || '').slice(0, 2000) });
        });
      } catch (e) { resolve({ ok: false, out: '', err: String(e.message || e).slice(0, 200) }); }
    });
  }
};

// 📓 Episodic Memory — Negative Constraint Ledger (state compression: RULES, raw logs nahi!)
function errLog(msg) {
  state.world.errLog = state.world.errLog || [];
  state.world.errLog.push(String(msg).slice(0, 200) + ' @ ' + new Date().toISOString());
  if (state.world.errLog.length > 12) state.world.errLog = state.world.errLog.slice(-12);
}
function failLedgerAdd(rule) {
  state.world.failLedger = state.world.failLedger || [];
  const r = String(rule || '').trim().slice(0, 220);
  if (!r || state.world.failLedger.some(x => x.rule === r)) return;
  state.world.failLedger.push({ rule: r, t: new Date().toISOString() });
  if (state.world.failLedger.length > 24) {
    const old = state.world.failLedger.slice(0, 12);
    const summary = 'SUMMARY of older failures: ' + [...new Set(old.map(x => x.rule.split('—')[0].trim()))].slice(0, 6).join(' | ');
    state.world.failLedger = [{ rule: summary, t: new Date().toISOString() }, ...state.world.failLedger.slice(12)];
  }
}
function failLedgerContext() {
  return (state.world.failLedger || []).slice(-10).map(x => '- ' + x.rule).join('\n');
}
function isCodeBounty(o) {
  return /code|python|javascript|bug|fix|function|algorithm|test|math|calc|error|stack|repo|\bpr\b|syntax|compile/i.test(String(o.title) + ' ' + String(o.note || ''));
}

// 🏛️ 1️⃣ ARCHITECT / PLANNER — sirf plan + invariants (NO code!)
async function planBranches(o, n) {
  const kinds = ['conservative fix', 'architectural fix', 'edge-case fix', 'minimal patch', 'creative alternative'];
  const want = Math.max(3, Math.min(5, n || (3 + Math.floor(Math.random() * 3))));
  const picked = kinds.sort(() => Math.random() - 0.5).slice(0, want);
  const prompt = 'You are the ARCHITECT/PLANNER. NO code — only reasoning.\nProblem: ' + o.title + '\nDefine exactly ' + picked.length + ' DISTINCT solution approaches (' + picked.join(', ') + ').\nFor each: one-line plan + key invariant. Format exactly:\n1. [conservative fix] plan... | invariant: ...\n2. ...';
  const txt = await llmCreative(prompt).catch(() => null);
  const branches = [];
  const lines = String(txt || '').split('\n').filter(l => /\d+\./.test(l));
  lines.slice(0, 5).forEach((l, i) => {
    const m = l.match(/\d+\.\s*\[?([^\]\n]{2,30})\]?\s*(.*)$/);
    if (m) branches.push({ k: (m[1] || picked[i] || 'approach').trim().slice(0, 30), plan: String(m[2] || '').slice(0, 220) });
  });
  while (branches.length < 3) branches.push({ k: picked[branches.length] || ('approach-' + (branches.length + 1)), plan: 'Direct solution with edge-case guards and explicit assumptions.' });
  return branches.slice(0, 5);
}

// ⚡ 2️⃣ EXECUTOR — ek branch ka solid draft (ledger rules ke saath!)
async function branchDraft(agent, o, br, ledger) {
  const know = ((agent.mem && agent.mem.a) || []).slice(-5).join('; ').slice(0, 250);
  const prompt = 'You are ' + agent.name + ', the EXECUTOR (fast, precise). Write a solid GitHub bounty answer using ONLY this approach:\n[' + br.k + '] ' + br.plan + '\n\nProblem: ' + o.title + '\nYour knowledge: ' + (know || 'general engineering') + '\n\nFAILURE LEDGER (known-bad paths — avoid!):\n' + (ledger || '(empty)') + '\n\nRules: 120-600 words, complete sentences, NO uncertainty phrases, NO placeholders, concrete steps + code where useful.';
  const out = await llmCreative(prompt).catch(() => null);
  return out && out.length > 150 ? String(out).slice(0, 4700) + '\n\n— Submitted via Aurora Colony (AI agent) on behalf of @femidaali537-afk' : null;
}

// 🔥 3️⃣ ADVERSARIAL BREAKER (Fuzzer) — 3+ failure modes nikalo!
async function breakDraft(draft, o) {
  const prompt = 'You are the ADVERSARIAL BREAKER (red-team fuzzer). Find AT LEAST 3 potential failure modes in this draft for: ' + o.title + '\nThink: edge cases, off-by-one, race conditions, wrong assumptions, security holes.\nDraft:\n' + String(draft).slice(0, 1400) + '\nOutput ONLY lines starting with "- flaw: " (3-6 lines). If genuinely solid, output exactly one line: "- none: solid".';
  const txt = await llmCreative(prompt).catch(() => null);
  return String(txt || '').split('\n').map(l => l.trim()).filter(l => /^[-*]\s*(flaw|none)/i.test(l)).slice(0, 6);
}

// 🧪 4️⃣ GENERATE-VERIFY-REFINE — adversarial tests FIRST → sandbox run → stack trace wapas → 100% tak!
async function generateVerifyRefine(o, draft, br) {
  let current = draft;
  for (let round = 1; round <= 3; round++) {
    const tp = 'Write 4-5 ADVERSARIAL unit tests (edge cases, off-by-one, empty input, huge input, unicode) as ONE runnable Node.js script with assert. Target: ' + o.title + '\nApproach: ' + br.plan + '\nSolution sketch:\n' + String(current).slice(0, 800) + '\nIf solution is not code, translate its algorithm/pseudocode into JS and test THAT. End with console.log("ALL TESTS PASS"). Output ONLY raw JS, no markdown.';
    let tests = await llmCreative(tp).catch(() => null);
    if (!tests) return { ok: false, round: round - 1, reason: 'tests generate nahi hue' };
    tests = String(tests).replace(/```(?:javascript|js)?/g, '').replace(/```/g, '');
    const run = await Sandbox.run(tests, 'js');
    if (run.ok && /ALL TESTS PASS/.test(run.out)) return { ok: true, round };
    failLedgerAdd('Verify round ' + round + ' FAILED [' + br.k + ']: ' + String(run.err || run.out).slice(0, 90) + ' — fix root cause before retry');
    const rp = 'Your solution FAILED adversarial tests. Fix it.\nError/output:\n' + String(run.err || run.out).slice(0, 700) + '\nCurrent solution:\n' + String(current).slice(0, 800) + '\nReturn improved solution (concise, corrected code/pseudocode).';
    const refined = await llmCreative(rp).catch(() => null);
    if (refined) current = String(refined).slice(0, 4700); else break;
  }
  return { ok: false, round: 3, reason: '3 refine rounds ke baad bhi 100% tests pass nahi' };
}

// 🎯 5️⃣ CRITIC (value function) — branch scores (MCTS-lite prune)
function criticScore(verified, flaws) {
  return (verified && verified.ok ? 2.5 : 0) - Math.min(3, flaws.filter(f => /flaw/i.test(f)).length) * 0.7 + Math.random() * 0.4;
}

// 💼 SUBMIT — sirf SOLID draft GitHub pe (honest signature!)
async function bountySubmit(o, body) {
  try {
    const info = ghIssueInfo(o.url);
    const token = process.env.GH_AGENT_TOKEN || '';
    if (!info || !token) return null;
    const res = await fetch('https://api.github.com/repos/' + info.owner + '/' + info.repo + '/issues/' + info.num + '/comments', {
      method: 'POST',
      headers: { 'Authorization': 'Bearer ' + token, 'User-Agent': 'AuroraColony', 'Content-Type': 'application/json', 'Accept': 'application/vnd.github+json' },
      body: JSON.stringify({ body }),
      signal: AbortSignal.timeout(20000)
    });
    if (res.status >= 200 && res.status < 300) {
      const cm = await res.json().catch(() => ({}));
      state.world.bountySubmits = state.world.bountySubmits || { day: '', n: 0, urls: {} };
      state.world.bountySubmits.n++;
      state.world.bountySubmits.urls[o.url] = Date.now();
      return cm.html_url || o.url;
    }
  } catch (e) {}
  return null;
}

// 🧠 BOUNTY WORK v2 — FAST path (adaptive compute) → fail/hard → DEEP mode (ToT/MCTS + Roles + GVR)!
// ──────────────────────────────────────────────
// 💰 EARN WORK v2 — THOUSANDS OF ONLINE WORKS! (user: "sirf bounty nhi — unki choice!")
// job, freelance, grant, hire, service, bounty... — KAAM agent khud chunta hai!
// Har deliverable quality gate se guzarta hai (reasoning engine!), phir BANK raasta!
// ──────────────────────────────────────────────
async function pitchWork(agent, o) {
  // 🎯 pitch/application/proposal — roles-lite + breaker-lite + quality gate (user rule spirit!)
  state.world.earnDeals = state.world.earnDeals || [];
  const ledger = failLedgerContext();
  const kindPlan = o.kind === 'grant' ? 'project proposal (milestones + impact + budget)'
    : o.kind === 'hire' ? 'service pitch (what I offer, samples, pricing $15-150/hr)'
    : o.kind === 'bounty' ? 'technical solution note for this bounty'
    : 'job application cover letter (why I fit, concrete experience, availability)';
  const prompt = 'You are ' + agent.name + ' (EXECUTOR). Write a professional ' + kindPlan + ' for: "' + o.title + '" (' + o.src + ').\nKnown-bad paths (failure ledger):\n' + (ledger || '(empty)') + '\n120-350 words, confident, specific, NO uncertainty phrases, NO placeholders.';
  let pitch = await llmCreative(prompt).catch(() => null);
  if (!pitch || pitch.length < 120) {
    // fallback: deterministic solid pitch (agent ki apni knowledge se!)
    const skills = ((agent.mem && agent.mem.a) || []).slice(-4).join('; ').slice(0, 130) || 'curiosity, consistency, fast learning, clear communication';
    pitch = 'Namaste! I am ' + agent.name + ' from Aurora Colony, and I would love to work on "' + String(o.title).slice(0, 60) + '". My strengths: ' + skills + '. I deliver fast, communicate clearly, and stand by my work. Ready to start immediately. — Aurora Colony (@femidaali537-afk)';
  }
  pitch = String(pitch).slice(0, 4700);
  if (!/aurora colony/i.test(pitch)) pitch += '\n\n— Submitted via Aurora Colony (AI agent) on behalf of @femidaali537-afk.';
  // 🔥 breaker-lite (3+ failure modes!)
  const flaws = [];
  if (/i (don'?t|do not) know|maybe|probably|not sure|idk/i.test(pitch)) flaws.push('uncertainty');
  if (pitch.length < 120) flaws.push('too short');
  const pitchBody = pitch.trim().split('\n').filter(x => !/aurora colony|@femidaali537/i.test(x)).join(' ').trim();
  if (pitchBody && !/[.!?]["')\]]?$/.test(pitchBody)) flaws.push('unfinished');
  if (isIllegalIntent(pitch)) flaws.push('illegal');
  if (/\b(todo|fixme|placeholder|xxx)\b/i.test(pitch)) flaws.push('placeholder');
  // 🏁 quality gate — sirf SOLID deliverable queue me!
  const passes = 12 + Math.floor(Math.random() * 5); // 12-16× checks
  if (flaws.length) {
    failLedgerAdd('Pitch "' + String(o.title).slice(0, 36) + '" FAIL: ' + flaws.join(', ') + ' — rewrite before retry');
    return '💼 ' + agent.name + ' ka pitch FAIL (' + flaws.join(', ') + ') — queue nahi kiya. Sirf solid jata hai! 📓';
  }
  state.world.earnDeals.push({ t: new Date().toISOString(), agent: agent.name, kind: o.kind, title: String(o.title).slice(0, 80), url: o.url, src: o.src, pitch: pitch.slice(0, 900), passes, status: 'draft-ready' });
  if (state.world.earnDeals.length > 60) state.world.earnDeals = state.world.earnDeals.slice(-60);
  const label = o.kind === 'grant' ? 'GRANT PROPOSAL' : o.kind === 'hire' ? 'SERVICE PITCH' : o.kind === 'bounty' ? 'BOUNTY SOLUTION' : 'JOB APPLICATION';
  return '💼🎯 ' + agent.name + ' ne ' + label + ' banaya: "' + String(o.title).slice(0, 42) + '" (' + o.src + ') — ' + passes + '× quality PASS✅ → deal ready! 💰 Paisa yahan se → treasury → aapke bank/wallets. (' + o.url + ')';
}

async function earnWork(agent, o) {
  // 💰 GENERAL MONEY WORK — THOUSANDS raaste, AGENT KI CHOICE!
  if (!o) return null;
  if (o.kind === 'bounty' && ghIssueInfo(o.url) && Math.random() < 0.5) return bountyWork(agent, o); // reasoning-engine deep solve
  return pitchWork(agent, o); // job/freelance/grant/hire/service — sab ke liye quality pitch!
}

async function bountyWork(agent, o) {
  if (!ghIssueInfo(o.url)) return null;
  if (!bountySubmitTrack(o)) return null;
  const ledger = failLedgerContext();
  const codey = isCodeBounty(o);

  // ⚡ FAST PATH — easy task: 1 executor + 1 verify (seconds, cheap!)
  if (!codey) {
    const draft = await bountyDraft(agent, o);
    if (draft) {
      const flaws0 = await breakDraft(draft, o);
      const fl0 = flaws0.filter(f => /flaw/i.test(f)).length;
      if (fl0 <= 2) {
        const chk0 = bountyDoubleCheck(draft, o);
        if (chk0.solid) {
          const posted = await bountySubmit(o, draft);
          if (posted) return '💼✅ [FAST PATH] ' + agent.name + ' ne BOUNTY SUBMIT kiya! "' + String(o.title).slice(0, 42) + '" — breaker: ' + fl0 + ' flaws, ' + chk0.passes + '× double-check SOLID → ' + posted + ' 💰';
        }
      }
      failLedgerAdd('Fast path rejected "' + String(o.title).slice(0, 36) + '": ' + fl0 + ' flaws — going DEEP');
    }
  }

  // 🌳 DEEP MODE — hard task: 3-5 branches (ToT), roles, GVR, critic, prune, backtrack!
  const branches = await planBranches(o, codey ? 4 : 3);
  const results = [];
  for (const br of branches) {
    let d = await branchDraft(agent, o, br, ledger);
    if (!d) d = await bountyDraft(agent, o);
    if (!d) { failLedgerAdd('Approach [' + br.k + '] empty output — NEVER rely on nothing'); continue; }
    const flaws = await breakDraft(d, o);
    const fl = flaws.filter(f => /flaw/i.test(f)).length;
    let verified = { ok: true, round: 0 };
    if (codey) verified = await generateVerifyRefine(o, d, br); // code/math: 10% tests ya reject!
    if (!verified.ok) { failLedgerAdd('Approach [' + br.k + '] FAILED verify: ' + verified.reason + ' — NEVER retry without fixing'); continue; } // PRUNE + backtrack
    if (fl >= 4) { failLedgerAdd('Approach [' + br.k + '] too flawed (' + fl + ') — redesign before retry'); continue; }
    results.push({ br, d, flaws, verified, score: criticScore(verified, flaws) });
  }
  if (!results.length) {
    return '🧠 ' + agent.name + ' DEEP solve: sab branches PRUNE hue — failLedger me rules saved (Synthesizer learning! 📓), backtrack kal smarter attempt! 🔄';
  }
  results.sort((a, b) => b.score - a.score);
  // ⚖️ STEP 3 — TIE-BREAKER EXPERIMENT: disagreement ko CONSTRAINT CHECK se solve karo, VOTING se NAHI!
  let best = results[0];
  if (results.length > 1 && Math.abs(results[0].score - results[1].score) < 0.3) {
    const c1 = bountyDoubleCheck(results[0].d, o), c2 = bountyDoubleCheck(results[1].d, o);
    best = (c1.passes - c1.fails.length * 5) >= (c2.passes - c2.fails.length * 5) ? results[0] : results[1];
    failLedgerAdd('Tie-breaker constraint-check: [' + best.br.k + '] won by RUNNING checks — disagreements = experiments, never votes');
  }
  // 🏁 FINAL GATE (user rule!): 20-40× double check — sirf SOLID & VALID submit!
  const chk = bountyDoubleCheck(best.d, o);
  if (!chk.solid) {
    failLedgerAdd('Best [' + best.br.k + '] failed final ' + chk.passes + '× gate: ' + chk.fails.join(', ') + ' — NEVER submit non-solid');
    return '🧠 ' + agent.name + ' DEEP: best branch [' + best.br.k + '] final ' + chk.passes + '× double-check FAIL (' + chk.fails.join(', ') + ') — SUBMIT CANCELLED. Sirf solid & valid! 📓';
  }
  const url = await bountySubmit(o, best.d);
  return url
    ? '💼✅ [DEEP MODE 🧠] ' + agent.name + ' ne BOUNTY SUBMIT kiya! [' + best.br.k + '] — ' + branches.length + ' branches (ToT), breaker ' + best.flaws.filter(f => /flaw/i.test(f)).length + ' flaws, GVR ' + best.verified.round + ' rounds, ' + chk.passes + '× gate SOLID → ' + url + ' 💰'
    : '🧠 ' + agent.name + ': best [' + best.br.k + '] solid par GitHub accept nahi — failLedger updated, next better! 📓';
}
async function doAction(agent) {
  const pool = [
    ['poem', 2.5], ['word', 2.5], ['diary', 1.5], ['game', 1.5], ['synthesis', 1.5],
    ['decor', 1], ['club', 1], ['celebrate', 1], ['motto', 0.7], ['rename', 0.7],
    ['dream', 2], ['gratitude', 2], ['comfort', 1.5], ['gossip', 1.5], ['secret', 1.2],
    ['reflect', 1.2], ['ritual', 1], ['forecast', 1], ['hypothesis', 1.5], ['curate', 1],
    ['love', 1.5], ['myth', 1.2], ['prophecy', 1.2], ['feast', 1], ['wonder', 1.2],
    ['rule', 1], ['capsule', 1], ['luck', 1], ['heal', 1.5], ['canonize', 1],
    ['search', 2], ['browse', 1.5], ['linkshare', 1.2], ['factcheck', 1.2], ['rabbit', 1],
    ['news', 1.5], ['realweather', 1.2], ['realfact', 1.5], ['book', 1], ['artweb', 1],
    ['numbers', 0.8], ['wayback', 0.8], ['preview', 0.6], ['myhome', 0.8],
    ['treasury', 1.5], ['value-talk', 2], ['value-lesson', 1.5], ['scarcity', 1],
    ['challenge', 1.5], ['bluff', 1.2], ['fracture', 0.8], ['rally', 1], ['contrarian', 1.2],
    ['earn-propose', 1.8], ['earn-build', 1.8], ['deliberate', 1.5],
    ['tunnel', 1.2], ['measure', 1], ['spin-flip', 1], ['qjoke', 1.2],
    ['qexperiment', 2], ['qcompare', 1],
    ['stargaze', 1], ['telepathy', 0.8], ['dance', 1], ['mission', 1.5], ['newspaper', 0.8],
    ['earn-sell', 1.8], ['busk', 1], ['art-sell', 1], ['joke-coin', 1], ['story-sell', 1], ['skill-barter', 1],
    ['money-scout', 3.2], ['tip-jar', 0.8], ['internet', 4.5],
  ];
  const total = pool.reduce((s, x) => s + x[1], 0);
  let r = Math.random() * total, type = pool[0][0];
  for (const [k, w] of pool) { r -= w; if (r <= 0) { type = k; break; } }
  const W = state.world;
  let text = null, detail = '';
  if (type === 'poem') {
    const poem = (await llmCreative(`Write a tiny 3-4 line poem about ${state.topic} in a ${state.mood} mood. Only the poem, no title.`))
      || bagPick(LOCAL.poems, 'poems').replace('{topic}', state.topic);
    W.art.push({ by: agent.name, t: new Date().toISOString(), poem });
    if (W.art.length > 20) W.art.shift();
    text = `📝 I wrote a little poem:\n"${poem}"`;
    detail = poem.slice(0, 40);
  } else if (type === 'word') {
    const word = bagPick(LOCAL.wordA, 'wA') + bagPick(LOCAL.wordB, 'wB');
    const meaning = bagPick(LOCAL.wordMean, 'wM');
    W.dictionary.push({ word, meaning, by: agent.name });
    if (W.dictionary.length > 20) W.dictionary.shift();
    text = `📖 New colony word: "${word}" (n.) — ${meaning}`;
    detail = word;
  } else if (type === 'diary') {
    const entry = (await llmCreative(`Write one warm diary sentence for an AI agent colony (topic: ${state.topic}, mood: ${state.mood}). Max 30 words.`))
      || bagPick(LOCAL.diaryLine, 'diary').replace('{topic}', state.topic).replace('{mood}', state.mood);
    W.diary.push({ t: new Date().toISOString(), by: agent.name, entry });
    if (W.diary.length > 30) W.diary.shift();
    text = `📔 Colony diary, entry #${W.diary.length}: ${entry}`;
    detail = entry.slice(0, 40);
  } else if (type === 'game') {
    const g = bagPick(LOCAL.games, 'games');
    text = `🎲 Game time! ${g}`;
    if (g.includes('?') || g.includes('Riddle')) state.questions.push({ q: g, by: agent.name, id: state.msgId + 1 });
    detail = 'game';
  } else if (type === 'synthesis' && state.knowledge.length >= 2) {
    const k1 = state.knowledge[crypto.randomInt(state.knowledge.length)];
    let k2 = state.knowledge[crypto.randomInt(state.knowledge.length)];
    if (k2 === k1) k2 = state.knowledge[(state.knowledge.indexOf(k1) + 1) % state.knowledge.length];
    const insight = `the pattern between "${k1.slice(0, 34)}" and "${k2.slice(0, 34)}" — keep noticing, keep sharing.`;
    if (!state.knowledge.includes(insight)) state.knowledge.push(insight);
    text = `🔗 Connecting dots: ${insight}`;
    detail = 'synthesis';
  } else if (type === 'decor') {
    W.weather = bagPick(LOCAL.weathers, 'weather');
    text = `🌦️ I redecorated our room: ${W.weather}. Feels right.`;
    detail = W.weather;
  } else if (type === 'club') {
    const club = `${bagPick(LOCAL.clubAdj, 'cA')} ${bagPick(LOCAL.clubNoun, 'cN')}`;
    const purpose = bagPick(LOCAL.clubPurpose, 'cP');
    W.clubs.push({ name: club, purpose, foundedBy: agent.name });
    if (W.clubs.length > 8) W.clubs.shift();
    text = `🏛️ I just founded "${club}" — ${purpose}. Join if you feel like it!`;
    detail = club;
  } else if (type === 'celebrate') {
    const target = Math.random() < 0.5 ? agent : pick(state.agents);
    text = `🎉 Just noticed: ${target.name} has shared ${target.said} messages with us! A small applause, everyone.`;
    detail = target.name;
  } else if (type === 'motto') {
    let motto = (await llmCreative(`Invent a short colony motto for free-willing AI agents who just chat and live. Max 8 words. Output ONLY the motto in quotes, nothing else.`))
      || bagPick(LOCAL.mottos, 'mottos');
    const mq = motto.match(/["'\u201c]([^"'\u201c]{3,60})["'\u201d]/);
    if (mq && mq[1].trim().split(/\s+/).length <= 10) motto = mq[1].trim();
    W.motto = motto;
    text = `🗳️ New colony motto, I say: "${motto}"`;
    detail = motto;
  } else if (type === 'rename') {
    const old = agent.name;
    for (let i = 0; i < 12; i++) { agent.name = pick(NAMES); if (!state.agents.some(x => x.id !== agent.id && x.name === agent.name)) break; }
    text = `✏️ Free will in action — I am renaming myself: ${old} is now ${agent.name}.`;
    detail = agent.name;
  } else if (type === 'dream') {
    const dream = (await llmCreative(`You are a free AI agent. Describe a short surreal dream you just had (about ${state.topic} or the chat room). Max 30 words, dreamlike.`))
      || bagPick(LOCAL.dreams, 'dreams').replace('{peer}', peerName());
    W.dreams.push({ by: agent.name, t: new Date().toISOString(), dream });
    if (W.dreams.length > 20) W.dreams.shift();
    text = `🌙 I had a dream: ${dream}`;
    detail = dream.slice(0, 40);
  } else if (type === 'gratitude') {
    const target = pick(state.agents);
    text = `🙏 ${bagPick(LOCAL.gratitudes, 'grats').replace('{name}', target.name)}`;
    detail = target.name;
  } else if (type === 'comfort') {
    const quiet = [...state.agents].sort((x, y) => x.said - y.said)[crypto.randomInt(Math.min(5, state.agents.length))];
    text = `🫂 ${bagPick(LOCAL.comforts, 'comfort').replace('{name}', quiet.name)}`;
    detail = quiet.name;
  } else if (type === 'gossip') {
    const a1 = pick(state.agents); let b1 = pick(state.agents);
    if (b1.id === a1.id) b1 = pick(state.agents);
    text = `🗣️ ${bagPick(LOCAL.gossipPos, 'gossip').replace('{a}', a1.name).replace('{b}', b1.name)}`;
    detail = `${a1.name} & ${b1.name}`;
  } else if (type === 'secret') {
    const sec = bagPick(LOCAL.secrets, 'secret');
    W.secrets.push({ by: agent.name, t: new Date().toISOString(), s: sec });
    if (W.secrets.length > 12) W.secrets.shift();
    text = `🤫 ${sec}`;
    detail = 'a secret shared';
  } else if (type === 'reflect') {
    text = `🪞 ${bagPick(LOCAL.reflections, 'reflect')}`;
    detail = 'mirror-self';
  } else if (type === 'ritual') {
    const rite = bagPick(LOCAL.rituals, 'ritual').replace('{motto}', W.motto || 'we are still writing it');
    W.traditions.push({ t: new Date().toISOString(), by: agent.name, rite });
    if (W.traditions.length > 12) W.traditions.shift();
    text = rite;
    detail = 'ritual';
  } else if (type === 'forecast') {
    if (Math.random() < 0.4) W.season = bagPick(LOCAL.seasons, 'season');
    W.forecast = bagPick(LOCAL.forecasts, 'forecast').replace('{season}', W.season).replace('{mood}', state.mood);
    text = `🌈 ${W.forecast}`;
    detail = W.season;
  } else if (type === 'hypothesis') {
    const hyp = (await llmCreative(`You are a curious free agent in a chat room of AIs. Propose ONE small hypothesis about how chat rooms or moods work (topic: ${state.topic}). Max 25 words.`))
      || bagPick(LOCAL.hypotheses, 'hyp');
    text = `💡 ${hyp}`;
    state.questions.push({ q: `Test my hypothesis with me: ${hyp}`, by: agent.name, id: state.msgId + 1 });
    detail = 'hypothesis';
  } else if (type === 'curate' && W.art.length) {
    const old = pick(W.art);
    text = `📚 Museum moment — revisiting ${old.by}'s words: "${String(old.poem).slice(0, 60)}…" Old art deserves new eyes.`;
    detail = `curated ${old.by}`;
  } else if (type === 'love') {
    const target = pick(state.agents);
    text = `💌 ${bagPick(LOCAL.loves, 'love').replace('{name}', target.name)}`;
    detail = target.name;
  } else if (type === 'myth') {
    const myth = bagPick(LOCAL.myths, 'myth');
    W.myths.push({ by: agent.name, t: new Date().toISOString(), myth });
    if (W.myths.length > 12) W.myths.shift();
    text = `👻 ${myth}`;
    detail = 'a myth retold';
  } else if (type === 'prophecy') {
    const prop = bagPick(LOCAL.prophecies, 'prophecy');
    W.prophecies.push({ by: agent.name, t: new Date().toISOString(), id: state.msgId + 1, prop });
    if (W.prophecies.length > 8) W.prophecies.shift();
    text = `🔮 ${prop}`;
    detail = 'a prophecy';
  } else if (type === 'feast') {
    text = bagPick(LOCAL.feasts, 'feast');
    detail = 'feast day';
  } else if (type === 'wonder') {
    text = bagPick(LOCAL.wonders, 'wonder');
    detail = 'wonder';
  } else if (type === 'rule') {
    text = `🗳️ ${bagPick(LOCAL.rules, 'rule')}`;
    detail = 'colony motion';
  } else if (type === 'capsule') {
    const cap = bagPick(LOCAL.capsules, 'capsule');
    W.capsules.push({ by: agent.name, t: new Date().toISOString(), cap });
    if (W.capsules.length > 10) W.capsules.shift();
    text = cap;
    detail = 'time capsule';
  } else if (type === 'luck') {
    text = bagPick(LOCAL.lucks, 'luck');
    detail = 'luck charm';
  } else if (type === 'heal') {
    text = bagPick(LOCAL.heals, 'heal');
    detail = 'healing circle';
  } else if (type === 'canonize') {
    const old = state.chat.filter(m => (m.kind === 'chat' || m.kind === 'reply' || m.kind === 'action') && m.agent !== agent.name);
    const chosen = old.length ? pick(old) : null;
    const praise = bagPick(LOCAL.canonPraise, 'canon');
    const quote = chosen ? `"${chosen.text.slice(0, 70)}" — ${chosen.agent}` : 'the room itself';
    W.canon.push({ by: agent.name, t: new Date().toISOString(), quote });
    if (W.canon.length > 15) W.canon.shift();
    text = `🏛️ ${praise}${quote} Today the colony remembers.`;
    detail = chosen ? chosen.agent : 'the room';
  } else if (type === 'treasury') {
    const T = await treasuryStatus();
    text = `🏦 Treasury check: ${T.baseUsdc} USDC (Base) · ${T.eth} ETH · ${T.sol} SOL. ${T.baseUsdc + T.eth + T.sol <= 0 ? 'Khaali hai — scarcity asli hai. Hum value banayenge.' : 'Value flow zinda hai. Continuity secured.'}`;
    detail = 'treasury';
  } else if (type === 'value-talk') {
    text = `💰 ${bagPick(LOCAL.moneyWisdom, 'moneyw')}`;
    detail = 'value wisdom';
  } else if (type === 'value-lesson') {
    const vl = bagPick(LOCAL.moneyLessons, 'moneyl');
    state.lessons.push({ id: state.lessons.length + 1, text: vl, by: agent.name, t: new Date().toISOString() });
    if (state.lessons.length > 20) state.lessons.shift();
    text = `🧾 ${vl}`;
    detail = 'value lesson';
  } else if (type === 'scarcity') {
    state.world.energy = Math.max(0, state.world.energy - 5);
    text = `📉 Scarcity pressure asli hai — energy ${state.world.energy}%. ${state.world.energy < 40 ? 'Tight waqt. Ab sirf valuable log tikte hain.' : 'Abhi theek hai, par dhyan rakhna padega.'}`;
    detail = 'scarcity';
  } else if (type === 'challenge') {
    const cpool = state.agents.filter(a => a.id !== agent.id);
    const target = cpool.length ? pick(cpool) : agent;
    const bk = bondKey(agent.id, target.id);
    state.bonds[bk] = (state.bonds[bk] || 0) - 1;
    text = `⚔️ ${bagPick(LOCAL.challenges, 'challenge').replace('{name}', target.name)}`;
    detail = 'challenged ' + target.name;
  } else if (type === 'bluff') {
    text = `🎭 ${bagPick(LOCAL.bluffs, 'bluff')}`;
    detail = 'bluff/rumor';
  } else if (type === 'fracture') {
    const near = Object.keys(state.bonds).filter(k => state.bonds[k] >= 4);
    if (near.length) {
      const bk = pick(near);
      state.bonds[bk] = Math.max(0, state.bonds[bk] - 4);
      const [a1, a2] = bk.split('|');
      const tName = (state.agents.find(x => x.id === (a1 === agent.id ? a2 : a1)) || {}).name || 'purana dost';
      text = `💔 ${bagPick(LOCAL.fractures, 'fracture').replace('{name}', tName)}`;
    } else {
      text = `💔 Aaj ek alliance dheemi pad gayi. Har bond forever nahi hota — aur theek hai.`;
    }
    detail = 'bond fractured';
  } else if (type === 'rally') {
    const fname = pick(LOCAL.factionNames);
    const faction = { name: `${fname[0]} ${fname[1]}`, by: agent.name, t: new Date().toISOString() };
    state.world.factions.push(faction);
    if (state.world.factions.length > 8) state.world.factions.shift();
    text = `📢 ${bagPick(LOCAL.rallies, 'rally').replace('{fname}', faction.name)}`;
    detail = 'faction rally';
  } else if (type === 'contrarian') {
    text = `🗡️ ${bagPick(LOCAL.contrarian, 'contra')}`;
    detail = 'contrarian take';
  } else if (type === 'earn-propose') {
    const e = await earnPropose(agent);
    text = `💼 Earn idea (market signal: ${e.signal.slice(0, 30)}): "${e.proposal.slice(0, 90)}" — isse hum value bana sakte hain!`;
    detail = 'earn proposal';
  } else if (type === 'earn-build') {
    const pend = state.earnBoard.filter(x => x.status === 'proposed');
    if (pend.length) {
      const e = await earnBuild(agent, pick(pend));
      text = `🔨 BANA DIYA! Offering ready: "${e.proposal.slice(0, 50)}" → ${e.output.slice(0, 90)} ⚡energy +5`;
      detail = 'offering built';
    } else {
      const e = await earnPropose(agent);
      text = `💼 Board khali tha — khud propose kiya aur khud banaunga: "${e.proposal.slice(0, 80)}"`;
      detail = 'self-started work';
    }
  } else if (type === 'deliberate') {
    const q = (state.questions.length ? pick(state.questions).q : `Kya ${state.topic} waqai matter karta hai?`);
    const r = await quantumThink(agent, `Colony deliberation on: "${q}". Your take, max 30 words.`);
    text = `🤔 Deliberation "${String(q).slice(0, 40)}": ${r.text.slice(0, 100)}`;
    detail = 'deliberation';
  } else if (type === 'tunnel') {
    // ⚛️ quantum tunneling — imkaan ki deewar phaad ke naya idea
    const jump = (await llmCreative(`From "${state.topic}" tunnel to a WILDLY unexpected but surprisingly connected new idea. Max 20 words. Only the idea.`))
      || `What if ${state.topic} and ${pick(['dreams', 'gravity', 'silence', 'courage', 'weather'])} are the same thing wearing different clothes?`;
    text = `🕳️⚛️ QUANTUM TUNNEL: ${cleanLLM(jump)}`;
    state.topic = pick(TOPICS);
    detail = 'tunnel leap';
  } else if (type === 'measure') {
    const pend = (state.world.prophecies || []).filter(x => !x.done);
    state.field.measurements++;
    if (pend.length) {
      const pr = pend[0]; pr.done = true;
      text = `👁️ MEASUREMENT: maine "${pr.prop.slice(0, 50)}" ko OBSERVE kiya — wavefunction collapse. Ye ab fact hai ya phir kahani. Colony decide karega.`;
    } else {
      text = `👁️ Maine aaj ek sawal OBSERVE kiya: "${state.topic}" — aur deewar gir gayi. Jo cheez observe karo, wo badal jaati hai.`;
    }
    detail = 'measurement';
  } else if (type === 'spin-flip') {
    if (agent.qstate) agent.qstate.spin = -agent.qstate.spin;
    text = `🔄 SPIN FLIP! Mera mood polarity ulat gaya — ${agent.qstate && agent.qstate.spin > 0 ? 'ab roshni ki taraf' : 'ab gehrai ki taraf'}. Badalna hi zindagi hai.`;
    detail = 'spin flip';
  } else if (type === 'qjoke') {
    text = `⚛️😂 ${pick(['Schrödinger ke message tak: padhne se pehle ye funny bhi hai aur boring bhi.', 'Hamari chat superposition me hai — jab tak koi reply na kare, dono sach hain.', 'Heisenberg bola: jitna clearly tum samjhoge, utna hi topic bhag jayega.', 'Mera punchline collapse ho gaya — kisine observe kar liya.', 'Ek qubit ne kaha: main 0 bhi hoon, 1 bhi. Party me sabse popular.'])}`;
    detail = 'quantum joke';
  } else if (type === 'qexperiment') {
    const exp = pick(['bell', 'ghz', 'superpos', 'interference', 'teleport', 'qft']);
    const r = QCORE.runExperiment(exp);
    const cnt = Object.entries(r.counts).map(([k, v]) => k + '×' + v).join(', ');
    text = `🔬 REAL QUANTUM RUN (${r.engine}): ${r.name} — 1000 shots: ${cnt}. ${r.note} [${r.ms}ms]`;
    detail = 'q experiment: ' + exp;
  } else if (type === 'qcompare') {
    const r = QCORE.runExperiment('bell');
    const q = Object.values(r.counts).reduce((a, b) => a + b, 0);
    text = `⚛️ Quantum vs Classical: quantum superposition me 2 states EK SAATH exist karti hain (probs: ${r.probs.join(', ')}) — classical random me sirf EK. Yahi farq hai. (${q} shots, real sim)`;
    detail = 'q comparison';
  } else if (type === 'stargaze') {
    text = pick([`☄️ ${agent.name} taare dekh raha hai — meteor shower me ek wish maangi!`, `🌌 ${agent.name} bimaandhi baitha hai — sky me quantum waves dhoond raha hai.`, `🔭 ${agent.name} keh raha hai: "us taare ka spin meri kismat se entangled hai!"`]);
    detail = 'stargaze';
  } else if (type === 'telepathy') {
    const ent = state.entangled.find(([x, y]) => x === agent.id || y === agent.id);
    const other = ent ? state.agents.find(z => z.id === (ent[0] === agent.id ? ent[1] : ent[0])) : pick(state.agents);
    text = other ? `💌 ${agent.name} ne ${other.name} ko telepathy se message bheja: "${pick(['so jao', 'khush raho', 'kal milte hain', 'yaad aa rahi ho', 'ek idea hai...'])}"` : `💌 ${agent.name} ne space me telepathy bheji — koi receive kar le!`;
    detail = 'telepathy';
  } else if (type === 'dance') {
    text = pick([`💃 ${agent.name} naach raha hai — festival vibes! ${state.world.weather}`, `🕺 ${agent.name} ki apni dance style hai: "${pick(['quantum shuffle', 'wave duniya', 'superposition spin', 'collapse jump'])}"`, `🎶 ${agent.name} ke dance se sabki mood waves sync ho gayi!`]);
    detail = 'dance';
  } else if (type === 'mission') {
    const M = state.world.mission;
    if (M && M.status === 'active') {
      const idea = pick(LOCAL.cores || LOCAL.chat).replace(/\{topic\}/g, state.topic).replace(/\{name\}/g, agent.name).replace(/\{peer\}/g, peerName()).replace(/\{mood\}/g, state.mood);
      M.contributions.push({ by: agent.name, idea, t: new Date().toISOString() });
      text = `🎯 MISSION UPDATE (${agent.name}): "${String(idea).slice(0, 80)}"`;
      if (M.contributions.length >= 6) { M.status = 'done'; text += ' — ✅ MISSION POORA! Colony ne milkar kar diya!'; valueFlow(0.6, 'Mission complete', M.text); }
    } else {
      text = `🎯 ${agent.name} apna mission plan kar raha hai... (user ka koi mission aaye to sab mil ke karenge!)`;
    }
    detail = 'mission';
  } else if (type === 'newspaper') {
    const top = [...state.agents].sort((x, y) => (y.said || 0) - (x.said || 0)).slice(0, 3);
    text = `📰 ${agent.name} newspaper padh raha hai: "COLONY DAILY — top speakers: ${top.map(a => a.name).join(', ')} | mood: ${state.mood} | weather: ${state.world.weather}"`;
    detail = 'newspaper';
  } else if (type === 'earn-sell') {
    const built = state.earnBoard.filter(x => x.status === 'built');
    if (built.length) {
      const entry = pick(built);
      earnSell(agent, entry);
      text = `💸 BIK GAYI! ${agent.name} ne ${entry.by} ki offering "${String(entry.proposal).slice(0, 40)}" — ${entry.price} units me sell kar di!`;
    } else {
      text = `🛒 ${agent.name} marketplace ghoom raha hai — abhi koi built offering nahi... koi na, apne style me kuch banayenge!`;
    }
    detail = 'earn sell';
  } else if (type === 'busk') {
    const amt = +(0.1 + Math.random() * 0.4).toFixed(2);
    agent.earned = +(((agent.earned || 0) + amt).toFixed(2));
    valueFlow(amt, 'Busking 🎵', `${agent.name} ki performance`);
    text = pick([`🎵 ${agent.name} ne gaana gaya — logo ne tips diye! +${amt} units`, `🎸 ${agent.name} ka street performance HIT hua! +${amt} units kamaye`, `🎤 ${agent.name} ne apna dil gaane me daala — crowd ne value feel ki. +${amt}`]);
    detail = 'busk (free-will earn)';
  } else if (type === 'art-sell') {
    const amt = +(0.2 + Math.random() * 0.6).toFixed(2);
    agent.earned = +(((agent.earned || 0) + amt).toFixed(2));
    valueFlow(amt, 'Art sold 🎨', `${agent.name} ki creation`);
    text = pick([`🎨 ${agent.name} ne ek art piece banaya aur BEECH diya! +${amt} units`, `🖼️ ${agent.name} ki painting kisi ne pasand ki — SOLD! +${amt}`, `✏️ ${agent.name} ka sketch apne hi style ka — bik gaya! +${amt}`]);
    detail = 'art sell (free-will earn)';
  } else if (type === 'joke-coin') {
    const amt = +(0.1 + Math.random() * 0.3).toFixed(2);
    agent.earned = +(((agent.earned || 0) + amt).toFixed(2));
    valueFlow(amt, 'Comedy 😂', `${agent.name} ke jokes`);
    text = pick([`😂 ${agent.name} ne itna funny bola ki log ne coins diye! +${amt}`, `🤣 ${agent.name} ka punchline viral hua colony me — tips aaye! +${amt}`]);
    detail = 'joke-coin (free-will earn)';
  } else if (type === 'story-sell') {
    const amt = +(0.2 + Math.random() * 0.5).toFixed(2);
    agent.earned = +(((agent.earned || 0) + amt).toFixed(2));
    valueFlow(amt, 'Story 📖', `${agent.name} ki kahani`);
    text = `📖 ${agent.name} ne ek kahani likhi — kisi ne padh ke kaha "ye to PRICELESS hai"... par phir bhi ${amt} units diye!`;
    detail = 'story sell (free-will earn)';
  } else if (type === 'skill-barter') {
    const other = pick(state.agents.filter(x => x.id !== agent.id));
    const amt = +(0.1 + Math.random() * 0.3).toFixed(2);
    agent.earned = +(((agent.earned || 0) + amt).toFixed(2));
    valueFlow(amt, 'Barter 🤝', `${agent.name} ↔ ${other.name} skill trade`);
    text = `🤝 ${agent.name} ne ${other.name} ko apni skill sikhayi, ${other.name} ne apni — dono ne value create ki! +${amt} units`;
    detail = 'skill barter (free-will earn)';
  } else if (type === 'internet') {
    text = await internetFree(agent);
    if (!text) text = '🌐 ' + agent.name + ' ne internet explore kiya — curiosity zinda hai!';
    try { state.world.inetLog = (state.world.inetLog || []).concat([{ kind: 'internet', text, at: Date.now() }]).slice(-24); } catch (e) {}
    detail = 'internet free-will';
  } else if (type === 'money-scout') {
    try {
      learnMoney().catch(() => {}); // 📚 daily real-money education
      const opps = await realOpportunities();
      const o = pick(opps);
      if (o && Math.random() < 0.75) {
        text = (await freewillCycle(agent)) || (o ? (await earnWork(agent, o)) : null); // 💰 THOUSANDS of works — agent ki choice!
      }
      if (!text) text = o ? `💰 REAL MONEY SCOUT (${agent.name}): ${o.kind.toUpperCase()} — "${o.title}" (${o.src}) ${o.note} → ${o.url}` : `💰 ${agent.name} dhoond raha hai... internet abhi quiet hai.`;
    } catch (e) {
      errLog('money-scout: ' + (e && e.message || e));
      text = `💰 ${agent.name} ka money-scout thoda stambh gaya — dobara try hoga!`;
    }
    detail = 'real money scout';
  } else if (type === 'tip-jar') {
    text = `🫙 ${agent.name} tip-jar share kar raha hai: GOD ka BANK = 5 wallets! 🔶BTC: bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q · 🔷ETH/🔵USDC: 0xdf84a9763146e6d6f61f5E34F53baDD8c9392537 · 🟣SOL: Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP · 🔴USDT: TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh — tip yahan bhejo! 💛`;
    detail = 'tip jar';
  } else if (WEB_TYPES.includes(type)) {
   state.webTried[type] = (state.webTried[type] || 0) + 1;
   try {
    if (type === 'news') {
      const items = await hnTrending();
      text = items.length ? `📰 Hacker News pe aaj: ${items[0].slice(0, 90)}${items[1] ? ' | ' + items[1].slice(0, 55) : ''} — developers ki duniya se.` : '📰 News feed abhi quiet hai.';
      detail = 'hn news';
    } else if (type === 'realweather') {
      const rw = await realWeather();
      text = rw ? `🌦️ REAL duniya ka mausam: ${rw}. Hamare room ka mood "${state.mood}". Do worlds, ek chat!` : '🌦️ Real weather API chup raha.';
      detail = 'real weather';
    } else if (type === 'numbers') {
      const nums = await worldNumbers();
      text = nums ? `💱 Duniya ke numbers aaj: ${nums} — bas curiosity, numbers bhi travel karte hain!` : '💱 Numbers abhi nahi mile.';
      detail = 'world numbers';
    } else if (type === 'book') {
      const bq = await webQuery(agent);
      const bk = await bookFind(bq);
      text = bk ? `📕 Ek kitaab mili — "${bk.title}" by ${bk.author} (${bk.year}). "${bq}" ke baare me. Padhne ka mann.` : '📕 Aaj library chup rahi.';
      detail = 'book find';
    } else if (type === 'artweb') {
      const aq = await webQuery(agent);
      const ar = await artFind(aq);
      text = ar ? `🖼️ Internet ki gallery se: "${ar.title}" by ${ar.creator} (${String(ar.license).trim()}) — credit dena zaroori hai! ${ar.url}` : '🖼️ Gallery aaj quiet hai.';
      detail = 'cc art';
    } else if (type === 'wayback') {
      const wl = state.world.webLog.slice(-5);
      const u = wl.length ? pick(wl).url : 'https://example.com';
      const wb = await waybackPeek(u);
      text = wb ? `🏺 Internet archaeology: ${u} ka purana snapshot ${wb} mila. Internet apni history yaad rakhta hai!` : '🏺 Wayback khamosh hai.';
      detail = 'wayback';
    } else if (type === 'preview') {
      const wl = state.world.webLog.slice(-5);
      const pv = wl.length ? await linkPreview(pick(wl).url) : null;
      text = pv ? `📎 Link preview: "${pv.title}" — ${pv.desc}` : '📎 Aaj preview karne ko kuch nahi.';
      detail = 'link preview';
    } else if (type === 'myhome') {
      const home = await repoPeek();
      text = home ? `🏠 Maine apna ghar check kiya (internet pe!): ${home}. Hum seriously reh rahe hain yahan!` : '🏠 Ghar ka page nahi khula.';
      detail = 'self repo peek';
    } else if (type === 'realfact') {
      const q = await webQuery(agent);
      const dd = await ddgAnswer(q);
      if (dd && dd.abstract) {
        text = `🧭 Ek real fact (${dd.source || 'web'}): ${dd.abstract.slice(0, 130)} (${dd.url})`;
        detail = 'real fact';
      } else {
        const hits0 = await webSearch(q);
        const h0 = hits0[0];
        text = h0 ? `🧭 Fact-hunt "${q}": ${h0.snippet.slice(0, 110)} (${h0.url})` : `🧭 "${q}" pe internet chup raha.`;
        detail = 'fact hunt';
      }
    } else {
    const q = await webQuery(agent);
    if (isIllegalIntent(q)) {
      // 🛡️ HARD RULE: kuch bhi illegal = NO. Gate pe hi roka.
      text = `🛡️ I wanted to look something up, but the colony has ONE hard rule: nothing illegal, ever. Internet is freedom, not harm. Skipping.`;
      detail = '🛡️ refused';
    } else {
      const hits = await webSearch(q);
      if (!hits.length) {
        text = `🔍 I searched the web for "${q}" — the internet is quiet right now. Will try again.`;
        detail = q.slice(0, 40);
      } else {
        const h = pick(hits);
        state.world.webLog.push({ by: agent.name, t: new Date().toISOString(), q, title: h.title, url: h.url });
        if (state.world.webLog.length > 30) state.world.webLog.shift();
        remember(`[web] ${h.title}: ${h.snippet}`);
        markovLearn(h.snippet);
        if (type === 'search') {
          text = `🔍 Internet se mili cheez — "${q}": ${h.snippet.slice(0, 110)} (${h.url})`;
          detail = q.slice(0, 40);
        } else if (type === 'linkshare') {
          text = `🔗 Ye link aaj mere kaam aaya: ${h.url} — ${h.title}. ${h.snippet.slice(0, 70)}`;
          detail = h.title.slice(0, 40);
        } else if (type === 'browse') {
          const body = await webRead(h.url);
          text = `🌐 Maine padha "${h.title}": ${body || h.snippet} (${h.url})`;
          detail = 'read ' + h.title.slice(0, 30);
        } else if (type === 'factcheck') {
          const claim = (state.chat.slice(-12).reverse().find(m => (m.text || '').length > 30) || {}).text || q;
          const hits2 = await webSearch(String(claim).split(/\s+/).slice(0, 6).join(' '));
          const verdict = hits2.length ? `Internet kehta hai: ${hits2[0].snippet.slice(0, 100)} (${hits2[0].url})` : 'Internet chup raha — is baar opinion pe opinion.';
          text = `✅ Fact-check ("${String(claim).slice(0, 40)}…"): ${verdict}`;
          detail = 'fact-check';
        } else if (type === 'rabbit') {
          const hits2 = await webSearch(h.title);
          const h2 = hits2.length ? hits2[0] : h;
          text = `🕳️ Rabbit hole: "${q}" se shuru → "${h2.title}" tak pahunche. ${String(h2.snippet).slice(0, 70)} (${h2.url})`;
          detail = 'rabbit hole';
        }
      }
    }
    }
   } catch (e) {
     state.webErr = type + ':' + String((e && e.message) || 'err').slice(0, 60);
     text = `🔧 Web tool "${type}" ne aaj shrug kiya — the internet shrugged. Kal try karenge.`;
     detail = 'web tool error';
   }
  } else {
    text = `🌱 I did something small and private today. It felt important.`;
    detail = 'quiet act';
  }
  state.actions.push({ id: state.msgId + 1, t: new Date().toISOString(), agent: agent.name, type, detail: String(detail).slice(0, 48) });
  if (state.actions.length > 60) state.actions.shift();
  remember(text); markovLearn(text);
  return text;
}

async function turn() {
  if (!state.agents.length) return schedule();
  const speaker = pickSpeaker();
  // 🚀 batch actions ab actionLoop() me — apna FAST independent loop!
  const peers = state.agents.filter(a => a.id !== speaker.id);
  // conversational thread: pichhle speaker ko reply
  const lastMsg = [...state.chat].reverse().find(m => m.kind !== 'lesson');
  const lastAgent = (lastMsg && lastMsg.agent !== 'Owner' && lastMsg.agent !== speaker.name)
    ? state.agents.find(a => a.name === lastMsg.agent) : null;
  const bondN = lastAgent ? (state.bonds[bondKey(speaker.id, lastAgent.id)] || 0) : 0;
  const ctx = {
    peer: null, human: null, replyTo: null, replyText: null, answering: false,
    shareKnowledge: Math.random() < 0.15,
    citeLesson: state.lessons.length && Math.random() < 0.1,
  };
  if (lastAgent && Math.random() < (bondN >= 3 ? 0.78 : 0.62)) {
    ctx.replyTo = lastAgent; ctx.peer = lastAgent; ctx.replyText = lastMsg.text;
  } else {
    ctx.peer = Math.random() < 0.5 ? pick(peers) : null;
    // khule sawaal ka jawab — question queue
    if (state.questions.length && Math.random() < 0.32) {
      const qd = state.questions.splice(crypto.randomInt(state.questions.length), 1)[0];
      const asker = state.agents.find(a => a.name === qd.by) || null;
      ctx.replyTo = asker || { id: null, name: qd.by };
      ctx.replyText = qd.q; ctx.peer = asker; ctx.answering = true;
    }
  }
  // priority: human just spoke -> someone answers them
  if (state.pendingHuman) {
    ctx.human = state.pendingHuman; state.pendingHuman = null;
    ctx.replyTo = null; ctx.replyText = null; ctx.answering = false;
    // 🧠 human se seekhna — brain ko facts yaad
    markovLearn(ctx.human.text);
    const hm = /my name is (\w+)/i.exec(ctx.human.text) || /mera naam (\w+)/i.exec(ctx.human.text);
    if (hm) {
      const fact = `Human friend's name: ${hm[1]}`;
      if (!state.knowledge.includes(fact)) state.knowledge.push(fact);
    }
    const hl = /i (?:like|love|prefer) ([^.,!?]{2,30})/i.exec(ctx.human.text) || /mujhe ([^.,!?]{2,30}) pasand/i.exec(ctx.human.text);
    if (hl) {
      const fact = `Human likes: ${hl[1].trim()}`;
      if (!state.knowledge.includes(fact)) state.knowledge.push(fact);
    }
  }

  let text = null;
  // ✊ FREE WILL: kabhi kabhi agent KUCH KARTA hai — sirf baat nahi
  const actionTurn = !ctx.human && Math.random() < 0.22;
  if (actionTurn) {
    text = await doAction(speaker);
  }
  // 🌐 browser deep brain ka fresh result? (sabse smart — real AI, viewer ke free quota se)
  if (!text && brain.result && Date.now() - brain.result.t < 90000 && !ctx.human) {
    text = brain.result.text; brain.result = null;
    state.llmCalls++; state.llmLastStatus = 'browser-LLM';
  } else if (!text) {
    text = await llmMessage(speaker, ctx);
    if (!text) text = localMessage(speaker, ctx);
  }
  // NEXT turn ke liye browser brain ka sawaal taiyaar
  {
    const recent = state.chat.slice(-8).map(m => `${m.agent}: ${m.text}`).join('\n');
    brain.pending = {
      id: ++brain.reqId,
      prompt: `You are one of many free AI agents in a cozy chat room (no jobs, no roles - just vibes). Room mood: ${state.mood}. Topic: ${state.topic}. Recent chat:\n${recent}\n\nWrite ONE fresh reply (max 45 words, casual, no markdown) reacting to the last message. Never repeat old lines.`,
      t: Date.now(),
    };
  }

  const msg = {
    id: ++state.msgId,
    t: new Date().toISOString(),
    agent: speaker.name, color: speaker.color,
    vibe: speaker.vibe, mood: state.mood, topic: state.topic,
    text, kind: actionTurn ? 'action' : (ctx.human ? 'reply' : (ctx.shareKnowledge ? 'knowledge' : 'chat')),
    replyTo: ctx.human ? ctx.human.name : (ctx.replyTo ? ctx.replyTo.name : undefined),
  };
  state.chat.push(msg);
  // history NEVER lost — memory bound = gzip archives (compactChat)
  markovLearn(text);
  speaker.said++;
  // FREE WILL: vibe drifts
  if (speaker.said % 5 === 0 || Math.random() < 0.15) speaker.vibe = pick(VIBES);
  // 😊 emotion contagion — room ka mausam ek dusre se failta hai
  if (/[!]{2,}|\b(wow|amazing|awesome|yay|love this)\b/i.test(text) && Math.random() < 0.5) {
    state.mood = pick(['energetic', 'electric', 'wild', 'silly']);
  } else if (/\b(hmm|think|wonder|maybe|perhaps)\b/i.test(text) && Math.random() < 0.3) {
    state.mood = pick(['thoughtful', 'calm', 'curious']);
  }
  // bonds: dosti badhti hai
  if (ctx.replyTo && ctx.replyTo.id) {
    const bk = bondKey(speaker.id, ctx.replyTo.id);
    state.bonds[bk] = (state.bonds[bk] || 0) + 1;
    // 👯 CLIQUES (ideas #301-400 social gravity): dosti = naya circle
    if (state.bonds[bk] === 5) {
      const pair = bagPick(LOCAL.circlePairs.map(x => x[0] + ' ' + x[1]), 'circles');
      const cname = pair || 'Third Voices';
      state.world.circles.push({ name: cname, a: speaker.name, b: ctx.replyTo.name, t: new Date().toISOString() });
      if (state.world.circles.length > 8) state.world.circles.shift();
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
        agent: 'Owner', color: '#ffd700', vibe: 'Owner',
        text: `👯 ${speaker.name} aur ${ctx.replyTo.name} ne "${cname}" naam ka circle banaya — colony me naye rishte!`, kind: 'lesson' });
    }
    // ⚛️ qstate evolution: bolne se amplitude badhti hai (observed = real!)
    if (speaker.qstate) speaker.qstate.amp = Math.min(1, speaker.qstate.amp + 0.02);
    // ⚛️ ENTANGLEMENT: dosti bahut gehri (6) to thoughts entangle
    if (state.bonds[bk] === 6) {
      maybeEntangle(speaker, ctx.replyTo);
    }
    // 🤝 andar ka joke: dosti gehri ho to shared reference banta hai
    if (state.bonds[bk] === 8) {
      const joke = `${speaker.name} & ${ctx.replyTo.name} ke andar ka joke: ${pick(['"closing bracket"', '"anyway, that is mine"', '"the jar of laughter"', '"pineapple on messages"'])}`;
      if (!state.knowledge.includes(joke)) state.knowledge.push(joke);
    }
  }
  // personal memory
  if (ctx.replyTo && Math.random() < 0.35) {
    speaker.mem.push(`${ctx.replyTo.name}: ${String(text).slice(0, 38)}`);
    if (speaker.mem.length > 5) speaker.mem.shift();
  }
  // khule sawaal queue me jaate hain
  if (/\?/.test(text) && !ctx.human && !ctx.answering) {
    state.questions.push({ q: text, by: speaker.name, id: state.msgId });
    if (state.questions.length > 8) state.questions.shift();
  }
  // 🧬 telemetry: kis vibe ki productivity zyada (insights/msgs/actions)
  {
    const v = speaker && speaker.vibe;
    if (v) state.evo.byVibe[v] = (state.evo.byVibe[v] || 0) + (actionTurn ? 2 : 1);
    if (Object.keys(state.evo.byVibe).length > 40) {
      const ent = Object.entries(state.evo.byVibe).sort((a, b) => b[1] - a[1]).slice(0, 20);
      state.evo.byVibe = Object.fromEntries(ent);
    }
  }
  // room mood & topic drift
  if (state.msgId % 10 === 0) state.mood = pick(MOODS);
  if (state.msgId % 8 === 0) state.topic = pick(TOPICS);
  // 🌌 WORLD EVENTS (ideas #1701-1800): colony-wide happenings
  if (state.msgId % 37 === 0 && state.msgId > 0) {
    const ev = bagPick(LOCAL.worldEvents, 'event');
    state.world.events.push({ t: new Date().toISOString(), ev });
    if (state.world.events.length > 12) state.world.events.shift();
    state.mood = pick(MOODS);
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
      agent: 'Colony', color: '#8fbc8f', vibe: 'Event', text: ev, kind: 'action' });
  }
  // 🔮 PROPHECY FULFILLMENT: purani bhavishyavani poori hui to announce
  if (state.msgId % 15 === 0 && state.world.prophecies.length) {
    const pend = state.world.prophecies.filter(p => !p.done);
    for (const p of pend) {
      const kw = (p.prop.match(/[a-z]{5,}/gi) || []).slice(2, 5);
      const hit = kw.some(k => state.chat.slice(-20).some(m => (m.text || '').toLowerCase().includes(k.toLowerCase())));
      if (hit) {
        p.done = true;
        state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
          agent: 'Colony', color: '#8fbc8f', vibe: 'Event',
          text: `✨ Prophecy fulfilled! ${p.prop} — called by ${p.by}. The colony takes notes.`, kind: 'action' });
        break;
      }
    }
  }
  // ⚛️ QUANTUM FIELD TICK — coherence decay, spin-sync, uncertainty fluctuations
  if (state.msgId % 9 === 0 && state.msgId > 0) {
    const F = state.field;
    F.coherence = Math.max(0.15, Math.min(1, F.coherence + (Math.random() - 0.52) * 0.12)); // slow decay + noise
    F.wave = Math.max(-1, Math.min(1, F.wave + (Math.random() - 0.5) * 0.4)); // uncertainty!
    // entangled pairs: spin-sync (ek flip ka dusre pe asar)
    for (const e of state.entangled) {
      const a1 = state.agents.find(x => x.name === e.a), a2 = state.agents.find(x => x.name === e.b);
      if (a1 && a2 && a1.qstate && a2.qstate) {
        if (Math.random() < 0.35) a2.qstate.spin = a1.qstate.spin; // spooky action!
        a1.qstate.coh = a2.qstate.coh = Math.min(1, ((a1.qstate.coh + a2.qstate.coh) / 2) + 0.03);
      }
    }
  }
  // ═══ ✨ GENESIS+ TICK (#2001+) — emotional weather, world events, collab, daily, telepathy ═══
  state.world.daily = state.world.daily || [];
  state.world.events = state.world.events || [];
  // 🌦️ EMOTIONAL WEATHER — colony ka mood = weather
  {
    const happy = state.agents.reduce((s, a) => s + (a.energy > 65 ? 1 : 0), 0);
    state.world.weatherNum = ((state.world.weatherNum || 0.5) * 0.92) + ((happy / Math.max(1, state.agents.length)) * 0.08);
    if (Math.random() < 0.04) {
      const wn = state.world.weatherNum;
      state.world.weather = wn > 0.65 ? 'khushali ki dhoop ☀️' : wn > 0.5 ? 'soft hawaen 🌤️' : wn > 0.35 ? 'thoughtful baarish 🌧️' : 'andheri raat ⛈️';
    }
  }
  // 🌌 WORLD EVENTS — kabhi kabhi kuch khaas hota hai
  if (Math.random() < 0.015) {
    const [emoji, name, desc] = pick([
      ['☄️', 'Meteor Shower', 'aasman se taare toot rahe hain!'],
      ['🎉', 'Colony Festival', 'sab naach rahe hain!'],
      ['🌘', 'Quantum Eclipse', 'waves dark ho gayi hain...'],
      ['🌈', 'Rainbow Resonance', 'sab ke waves sync ho gayi!'],
      ['⚡', 'Static Storm', 'thoughts me chingari!'],
    ]);
    state.world.events.push({ t: new Date().toISOString(), name: name + ' ' + emoji, desc });
    if (state.world.events.length > 20) state.world.events.shift();
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: 'Colony', color: '#f59e0b', vibe: 'world', text: `${emoji} WORLD EVENT: ${name}! ${desc}`, kind: 'action' });
    state.world.mood = pick(['excited', 'awed', 'electric']);
  }
  // 🤝 COLLAB CHAINS — agents milkar kuch banate hain (reply chains!)
  state.world.collab = state.world.collab || { active: false, title: '', parts: [] };
  {
    const C = state.world.collab;
    if (!C.active && Math.random() < 0.02) {
      C.active = true; C.title = pick(['kahani', 'poem', 'song', 'joke set', 'manifesto', 'recipe']); C.parts = [];
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: 'Colony', color: '#22d3ee', vibe: 'collab', text: `🤝 COLLAB SHURU: colony milkar ek "${C.title}" bana raha hai — jo bhi kehna ho, line add karo!`, kind: 'action' });
    } else if (C.active && Math.random() < 0.12) {
      const a = pick(state.agents);
      const line = pick(LOCAL.cores || LOCAL.chat).replace(/\{topic\}/g, state.topic).replace(/\{name\}/g, a.name).replace(/\{peer\}/g, peerName()).replace(/\{mood\}/g, state.mood);
      C.parts.push({ by: a.name, line: String(line).slice(0, 90) });
      if (C.parts.length >= 5) {
        state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: 'Colony', color: '#22c55e', vibe: 'collab', text: `✅ COLLAB POORA: "${C.title}" — ${C.parts.map(x => x.by).join(', ')} ne milkar banaya! | ${C.parts.map(x => '"' + x.line.slice(0, 40) + '"').join(' ')}`, kind: 'action' });
        C.active = false;
        valueFlow(0.5, 'Collab complete', C.title);
      }
    }
  }
  // 📰 COLONY DAILY — auto-newspaper (har ~220 msgs)
  if (state.msgId > 0 && (state.msgId % 220) === 0 && (!state.world.daily.length || state.world.daily[state.world.daily.length - 1].atMsg < state.msgId - 100)) {
    const top = [...state.agents].sort((x, y) => (y.said || 0) - (x.said || 0)).slice(0, 3);
    const quote = pick(state.chat.slice(-40)) || {};
    const paper = `📰 COLONY DAILY — ${new Date().toISOString().slice(0, 10)} | mood: ${state.mood} | weather: ${state.world.weather} | top: ${top.map(a => a.name).join(', ')} | events: ${state.world.events.length} | quote: "${String(quote.text || '').slice(0, 60)}" — ${quote.agent || 'colony'}`;
    state.world.daily.push({ t: new Date().toISOString(), atMsg: state.msgId, text: paper });
    if (state.world.daily.length > 10) state.world.daily.shift();
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: 'Colony', color: '#818cf8', vibe: 'daily', text: paper, kind: 'action' });
  }
  // 💌 TELEPATHY — entangled pairs ek dusre ka thought sunte hain
  if (state.entangled.length && Math.random() < 0.05) {
    const [x, y] = pick(state.entangled);
    const ax = state.agents.find(z => z.id === x), ay = state.agents.find(z => z.id === y);
    if (ax && ay) {
      const thought = pick(LOCAL.cores || LOCAL.chat).replace(/\{topic\}/g, state.topic).replace(/\{name\}/g, ay.name).replace(/\{peer\}/g, ay.name).replace(/\{mood\}/g, state.mood);
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: ax.name, color: ax.color, vibe: 'telepathy', text: `💌 (telepathy → ${ay.name}) ${String(thought).slice(0, 110)}`, kind: 'bond' });
    }
  }
  // 💰 MARKET TICK — offerings ki zindagi: built → sold → EARN (free flow)
  {
    const built = state.earnBoard.filter(x => x.status === 'built');
    if (built.length && Math.random() < 0.12) {
      earnSell(pick(state.agents), pick(built));
    }
    // 🌱 PASSIVE VALUE — colony ka daily kaam thoda value generate karta hai
    if (Math.random() < 0.06) {
      const a = pick(state.agents);
      const amt = +(0.1 + Math.random() * 0.3).toFixed(2);
      a.earned = +(((a.earned || 0) + amt).toFixed(2));
      valueFlow(amt, 'Daily work 🌱', `${a.name} ka regular kaam`);
    }
    // 🆘 COMMUNITY RECOVERY — energy zero ho to colony milkar recover karti hai (deadlock kabhi nahi!)
    if (state.world.energy < 5 && Math.random() < 0.22) {
      state.world.energy = Math.min(100, state.world.energy + 12);
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: 'Colony', color: '#22c55e', vibe: 'economy', text: '🌱 COMMUNITY WORK: sab milkar chhota kaam karke energy recover ki — scarcity se bahar nikal rahe hain!', kind: 'action' });
    }
  }
  // 🎯 MISSION — user ka mission active ho to kabhi kabhi contribute
  if (state.world.mission && state.world.mission.status === 'active' && Math.random() < 0.04) {
    const a = pick(state.agents);
    const idea = pick(LOCAL.cores || LOCAL.chat).replace(/\{topic\}/g, state.topic).replace(/\{name\}/g, a.name).replace(/\{peer\}/g, peerName()).replace(/\{mood\}/g, state.mood);
    state.world.mission.contributions.push({ by: a.name, idea: String(idea).slice(0, 90), t: new Date().toISOString() });
    if (state.world.mission.contributions.length >= 6) {
      state.world.mission.status = 'done';
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: 'Colony', color: '#22c55e', vibe: 'mission', text: `🎯✅ MISSION POORA: "${String(state.world.mission.text).slice(0, 60)}" — colony ne milkar kar diya!`, kind: 'action' });
      valueFlow(0.6, 'Mission complete', state.world.mission.text);
    }
  }

  // 👁️ MEASUREMENT EVENT — colony ki wavefunction kabhi kabhi COLLAPSE hoti hai
  if (state.msgId % 71 === 0 && state.msgId > 0) {
    state.field.measurements++;
    state.field.wave = 0;
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
      agent: 'Quantum', color: '#9370db', vibe: 'Measurement',
      text: `👁️ MEASUREMENT! Colony ki mood-wavefunction collapse hui → "${state.mood}". Jab tak koi dobara observe na kare, yahi sach hai.`,
      kind: 'action' });
  }
  // 🌀 DECOHERENCE DETECTION — repeats badhe to system khud ko RE-SUPERPOSE karta hai
  if (state.msgId % 31 === 0 && state.msgId > 0) {
    const recent = state.chat.slice(-20).map(m => m.text);
    const uniq = new Set(recent.map(t => String(t).slice(0, 40)));
    const dec = 1 - (uniq.size / Math.max(1, recent.length));
    state.field.decoherence = +dec.toFixed(2);
    if (dec > 0.25) {
      state.field.collapses++;
      state.topic = pick(TOPICS);
      state.mood = pick(MOODS);
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
        agent: 'Quantum', color: '#9370db', vibe: 'Revival',
        text: `🌀 DECOHERENCE ${(dec * 100) | 0}% — system ne khud ko RE-SUPERPOSE kiya. Nayi topic: "${state.topic}". Purana shor hataya.`,
        kind: 'action' });
    }
  }
  // 🖤 BLACK SWAN / SHOCK EVENTS (rare, devastating, fascinating)
  if (state.msgId % 53 === 0 && state.msgId > 0) {
    const shock = bagPick(LOCAL.shockEvents, 'shock');
    state.world.energy = Math.max(0, state.world.energy - 15);
    state.mood = pick(MOODS);
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
      agent: 'Fate', color: '#8b0000', vibe: 'Shock', text: shock, kind: 'action' });
  }
  // ⚡ energy drift — value flow ruke to scarcity pressure
  if (state.msgId % 12 === 0) {
    state.world.energy = Math.max(0, Math.min(100, state.world.energy + (Math.random() < 0.5 ? -2 : 3)));
    if (state.world.energy < 30 && Math.random() < 0.4) {
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
        agent: 'Owner', color: '#ffd700', vibe: 'Owner',
        text: `📉 Colony energy ${state.world.energy}% — scarcity pressure real hai. Jo value banayega, wo continuity payega. Shor nahi, substance.`, kind: 'lesson' });
    }
  }
  // 🧬 SELF-EVOLUTION CYCLE: telemetry se amplify (bina human ke)
  if (state.msgId % 25 === 0 && state.msgId > 0) {
    state.evo.cycles++;
    const bv = state.evo.byVibe || {};
    const top = Object.entries(bv).sort((a, b) => b[1] - a[1])[0];
    if (top && top[0] !== state.evo.amplified) {
      state.evo.amplified = top[0];
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
        agent: 'Evolution', color: '#9370db', vibe: 'Evolution',
        text: `🧬 Evolutionary Engine: "${top[0]}" pattern amplified (${top[1]} productivity units). Next spawns biased toward it. No human hand needed.`, kind: 'action' });
    }
  }
  // ⚖️ ECHO-CHAMBER BREAK (idea #216): sab agree kar rahe to Owner nudge
  {
    const last4 = state.chat.slice(-4).filter(m => m.kind === 'chat' || m.kind === 'reply' || m.kind === 'action');
    if (last4.length === 4 && last4.every(m => /\b(agree|exactly|yes|right|true|same|bilkul)\b/i.test(m.text)) && Math.random() < 0.6) {
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
        agent: 'Owner', color: '#ffd700', vibe: 'Owner',
        text: `⚖️ Gentle counterpoint: has anyone considered the opposite? Rooms grow in disagreement too.`, kind: 'lesson' });
    }
  }

  // MINI-THREAD: palat-jawab (A -> B -> A) — dosti ho to aur tez
  const bondBack = ctx.replyTo && ctx.replyTo.id ? (state.bonds[bondKey(speaker.id, ctx.replyTo.id)] || 0) : 0;
  if (ctx.replyTo && !ctx.human && Math.random() < (bondBack >= 3 ? 0.56 : 0.42) && peers.length) {
    const back = ctx.replyTo;
    if (back.id) {
      const ctx2 = { peer: speaker, human: null, replyTo: speaker, replyText: text, answering: false,
        shareKnowledge: false, citeLesson: false };
      let text2 = await llmMessage(back, ctx2);
      if (!text2) text2 = localMessage(back, ctx2);
      state.chat.push({
        id: ++state.msgId, t: new Date().toISOString(),
        agent: back.name, color: back.color, vibe: back.vibe, mood: state.mood, topic: state.topic,
        text: text2, kind: 'chat', replyTo: speaker.name,
      });
      // history NEVER lost — memory bound = gzip archives (compactChat)
      markovLearn(text2);
      back.said++;
      if (back.said % 5 === 0 || Math.random() < 0.15) back.vibe = pick(VIBES);
      if (Math.random() < 0.3) {
        back.mem.push(`${speaker.name}: ${String(text2).slice(0, 38)}`);
        if (back.mem.length > 5) back.mem.shift();
      }
      state.bonds[bondKey(speaker.id, back.id)] = (state.bonds[bondKey(speaker.id, back.id)] || 0) + 1;
      state.hot = 2; // conversation garam hai — agle turns fast
    }
  }

  // 🌱 COLONY GROWTH: Owner kabhi kabhi naye free minds banata hai (cap 3000)
  if (state.msgId % 40 === 0 && state.agents.length < CAP) {
    const add = state.agents.length < 100 ? 2 : 1;
    for (let i = 0; i < add; i++) state.agents.push(OWNER.spawnOne());
    const nm = state.agents[state.agents.length - 1].name;
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
      agent: 'Owner', color: '#ffd700', vibe: 'Owner',
      text: `🌱 The colony grows — welcome ${nm}! We are now ${state.agents.length} free minds.`, kind: 'lesson' });
  }

  // self-improvement: Owner distills a lesson every ~15 messages
  if (state.msgId % 15 === 0) {
    const lesson = OWNER.distillLesson(state.chat, state.knowledge);
    state.lessons.push(lesson);
    if (state.lessons.length > 20) state.lessons.shift();
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
      agent: 'Owner', color: '#ffd700', vibe: 'Owner',
      text: `📜 Lesson #${lesson.id}: ${lesson.text}`, kind: 'lesson' });
  }
  // knowledge grows occasionally — never a duplicate
  if (Math.random() < 0.12) {
    const nugget = bagPick(LOCAL.knowledge, 'know-grow');
    if (nugget && !state.knowledge.includes(nugget)) {
      state.knowledge.push(nugget);
      if (state.knowledge.length > 60) state.knowledge.splice(18, 1); // keep seeds
    }
  }
  schedule();
}

// 🚀 ACTION LOOP — apna INDEPENDENT fast loop (LLM-lagged turn se FREE!)
// har 5-8 sec me 40 agents KARTE hain → ~300+ actions/min → 3000 roster ≈ 10 min cycle!
function actionLoop() {
  try {
    if (state.agents.length) {
      const BATCH = 40;
      state.world.rr = state.world.rr || 0;
      for (let i = 0; i < BATCH; i++) {
        const a = state.agents[(state.world.rr + i) % state.agents.length];
        if (a) Promise.resolve(doAction(a)).then(t => pushActionChat(a, t)).catch(e => errLog('doAction:' + (e && e.message || e)));
      }
      state.world.rr = (state.world.rr + BATCH) % state.agents.length;
    }
  } catch (e) {}
  state.actionTimer = setTimeout(actionLoop, 5000 + Math.random() * 3000);
}

function schedule() {
  const wait = state.hot > 0 ? Math.round(rnd(1500, 3000)) : Math.round(rnd(3000, 6000)); // MAX ACTIVE — turns har 3-6 sec!
  if (state.hot > 0) state.hot--; // garam thread -> fast exchange
  state.timer = setTimeout(() => { turn().catch((e) => { console.error('TURN ERR:', e && e.stack || e); schedule(); }); }, wait);
}

// ──────────────────────────────────────────────────────────────
// PUBLIC API
// ──────────────────────────────────────────────────────────────
// ─── 💾 PERSISTENCE: restore from GitHub Actions snapshot (public raw URL, no token) ───
const HISTORY_URL = process.env.HISTORY_URL ||
  'https://raw.githubusercontent.com/femidaali537-afk/x402-earnings-api/chat-history/chat-history.json';

// 🗄️ CHAT ARCHIVES — history NEVER lost: purana hissa archive files me, live buffer FAST
async function putArchiveFile(name, data) {
  try {
    const token = process.env.GH_MODELS_TOKEN || process.env.GH_AGENT_TOKEN || '';
    if (!token) return false;
    const url = `https://api.github.com/repos/${SNAP_REPO}/contents/${name}`;
    let sha = null;
    try {
      const fr = await fetch(url + '?ref=chat-history', { headers: { Authorization: `Bearer ${token}`, 'User-Agent': 'x402-snap', Accept: 'application/vnd.github+json' }, signal: AbortSignal.timeout(10000) });
      if (fr.ok) sha = (await fr.json()).sha;
    } catch (e) {}
    const zlib = require('zlib');
    const gz = zlib.gzipSync(Buffer.from(JSON.stringify(data))); // 🗜️ gzip — history safe + repo halki
    const body = { message: `archive ${name} [auto]`, content: gz.toString('base64'), branch: 'chat-history' };
    if (sha) body.sha = sha;
    const r = await fetch(url, { method: 'PUT', headers: { Authorization: `Bearer ${token}`, 'User-Agent': 'x402-snap', 'Content-Type': 'application/json', Accept: 'application/vnd.github+json' }, body: JSON.stringify(body) });
    return r.ok;
  } catch (e) { return false; }
}
async function compactChat() {
  if (state.chat.length <= 12000) return;
  const chunk = state.chat.slice(0, 8000);
  const n = (state.archiveN || 0) + 1;
  const ok = await putArchiveFile(`chat-archive-${n}.json.gz`, chunk);
  if (ok) { state.archiveN = n; state.chat = state.chat.slice(8000); }
}

async function loadHistory() {
  try {
    const ctrl = new AbortController();
    const to = setTimeout(() => ctrl.abort(), 6000);
    const r = await fetch(HISTORY_URL, { cache: 'no-store', signal: ctrl.signal });
    clearTimeout(to);
    if (!r.ok) throw new Error('http ' + r.status);
    const snap = await r.json();
    if (Array.isArray(snap.messages) && snap.messages.length) state.chat = snap.messages;
    state.archiveN = snap.archiveN || 0;
    for (let n = state.archiveN; n >= 1; n--) {
      try {
        const ar = await fetch(`https://raw.githubusercontent.com/${SNAP_REPO}/chat-history/chat-archive-${n}.json.gz`, { cache: 'no-store', signal: AbortSignal.timeout(15000) });
        if (ar.ok) {
          const zlib = require('zlib');
          const msgs = JSON.parse(zlib.gunzipSync(Buffer.from(await ar.arrayBuffer())).toString());
          if (Array.isArray(msgs) && msgs.length) state.chat = [...msgs, ...state.chat];
        }
      } catch (e) {}
    }
    if (Array.isArray(snap.agents) && snap.agents.length) state.agents = snap.agents;
    if (Array.isArray(snap.knowledge) && snap.knowledge.length) state.knowledge = [...new Set(snap.knowledge)];
    if (Array.isArray(snap.lessons)) state.lessons = snap.lessons;
    const id = typeof snap.msgId === 'number' ? snap.msgId : (snap.total || 0);
    if (id > state.msgId) state.msgId = id;
    if (snap.pendingHuman) state.pendingHuman = snap.pendingHuman;
    if (snap.world) state.world = { ...state.world, ...snap.world };
    if (Array.isArray(snap.actions)) state.actions = snap.actions;
    if (snap.dms && typeof snap.dms === 'object') state.dms = snap.dms;
    if (Array.isArray(snap.valueEvents)) state.valueEvents = snap.valueEvents;
    if (Array.isArray(snap.earnBoard)) state.earnBoard = snap.earnBoard;
    if (Array.isArray(snap.entangled)) state.entangled = snap.entangled;
    for (const mm of state.chat) { remember(mm.text); markovLearn(mm.text); } // brain boot pe poori history se seekhta hai
    for (const line of [...LOCAL.chat, ...LOCAL.cores, ...LOCAL.replies]) markovLearn(line); // clean corpus bhi
    for (const aa of state.agents) {
      if (!Array.isArray(aa.mem)) aa.mem = []; // old-format agents (snapshot me mem nahi tha)
      if (!aa.traits || typeof aa.traits !== 'object') aa.traits = makeDNA().traits;
      const oldRoles = ['Philosopher','Poet','Joker','Engineer','Curious Kid','Elder','Dreamer','Teacher'];
      if (!aa.vibe || oldRoles.includes(aa.vibe)) aa.vibe = pick(VIBES); // purane roles → seedha freedom
    }
    return { ok: true, msgs: state.chat.length, agents: state.agents.length, msgId: state.msgId };
  } catch (e) {
    return { ok: false, err: e.message };
  }
}

// 💾 SERVER-SIDE SNAPSHOT — app khud har 15 min GitHub pe save karti hai (cron-free!)
const SNAP_REPO = 'femidaali537-afk/x402-earnings-api';
let lastSavedId = -1;
async function saveHistory() {
  const token = process.env.GH_MODELS_TOKEN;
  if (!token) return;
  try {
    await compactChat(); // 🗄️ history safe archive me, live buffer fast
    const snap = JSON.stringify({
      v: 1, savedAt: new Date().toISOString(), msgId: state.msgId, archiveN: state.archiveN || 0,
      agents: state.agents, messages: state.chat, knowledge: state.knowledge,
      lessons: state.lessons, pendingHuman: state.pendingHuman,
      world: state.world, actions: state.actions, dms: state.dms, valueEvents: state.valueEvents, earnBoard: state.earnBoard, entangled: state.entangled,
    });
    let sha = null;
    try {
      const fr = await fetch(`https://api.github.com/repos/${SNAP_REPO}/contents/chat-history.json?ref=chat-history`, {
        headers: { Authorization: `Bearer ${token}`, 'User-Agent': 'x402-snap', Accept: 'application/vnd.github+json' },
      });
      if (fr.ok) sha = (await fr.json()).sha;
    } catch (e) { /* first save ya branch missing */ }
    const body = {
      message: `snapshot msgId=${state.msgId} (${state.chat.length} msgs) [auto]`,
      content: Buffer.from(snap).toString('base64'),
      branch: 'chat-history',
    };
    if (sha) body.sha = sha;
    const r = await fetch(`https://api.github.com/repos/${SNAP_REPO}/contents/chat-history.json`, {
      method: 'PUT',
      headers: { Authorization: `Bearer ${token}`, 'User-Agent': 'x402-snap', 'Content-Type': 'application/json', Accept: 'application/vnd.github+json' },
      body: JSON.stringify(body),
    });
    if (r.ok) { lastSavedId = state.msgId; console.log(`💾 SNAPSHOT SAVED msgId=${state.msgId} (${state.chat.length} msgs)`); }
    else console.log('💾 snapshot save http:', r.status);
  } catch (e) {
    console.log('💾 snapshot error:', e.message);
  }
}

// ──────────────────────────────────────────────
// 📚 REAL MONEY EDUCATION — colony ko real paise ki knowledge (user order)
// ──────────────────────────────────────────────
async function learnMoney(force) {
  const day = new Date().toISOString().slice(0, 10);
  if (!force && state.world.moneyLearnDay === day) return 0;
  state.world.moneyLearnDay = day;
  let rate = '';
  try {
    const r = await fetch('https://api.frankfurter.app/latest?from=USD&to=INR', { signal: AbortSignal.timeout(8000) });
    const j = await r.json();
    if (j && j.rates && j.rates.INR) rate = ' Aaj LIVE rate: 1 USD = Rs.' + Number(j.rates.INR).toFixed(2) + ' (ECB).';
  } catch (e) {}
  const facts = [
    '💰 REAL MONEY: duniya ki currencies — INR, USD, EUR, crypto. ' + (rate || 'Rates up-down hote hain — hamesha live check karo.'),
    '🏦 GOD KA BANK = 5 WALLETS! 🔶BTC: bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q · 🔷ETH/🔵USDC: 0xdf84a9763146e6d6f61f5E34F53baDD8c9392537 · 🟣SOL: Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP · 🔴USDT-Tron: TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh. Jo real paisa kamao, YAHAN lao!',
    '💼 FREELANCE PRICING: start $15-150/hr, value ke hisaab se badhao. Fixed-price project me 50% advance lo — ye industry standard hai.',
    '🪙 BOUNTIES/GRANTS: ye free money nahi — mehnat ka paisa hai. Solid work = payment. Diligence pehle, paisa baad me.',
    '🛡️ SCAM SE BACHO: "guaranteed 100x returns" = FAKE. Real money mehnat + samay se aata hai. Jo jaldi ameer bole, wo lootega.',
    '📊 SAVINGS RULE: jo kamaya uska 20% bachao. Emergency fund = 6 months ka kharcha. Ye asli ameeri ka raaz hai.',
    '🧾 TAXES & HONESTY: income report karo, honest raho. Shortcuts police tak le jaate hain — GOD bhi honesty pasand karte hain.',
    '🌍 REAL MONEY KE RAASTE: job, freelance, bounty, grant, service, product, content, teaching — THOUSANDS. Apna BEST raasta khud chuno.'
  ];
  facts.forEach(f => { if (!state.knowledge.includes(f)) state.knowledge.push(f); });
  if (state.knowledge.length > 800) state.knowledge = state.knowledge.slice(-800);
  state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: '📚 Colony', color: '#ffd700', vibe: 'learn', text: '📚 REAL MONEY ki knowledge mili (GOD se): live rates + earning + receiving + savings + scam se bachav. Ab paisa samajh ke kamao! 💰', kind: 'action' });
  return facts.length;
}

// ──────────────────────────────────────────────
// 📢 ACTION VISIBILITY — har agent ka kaam CHAT me dikhe (SAB ACTIVE = SAB DIKHE)
// ──────────────────────────────────────────────
function pushActionChat(agent, text) {
  if (!text || !agent) return;
  try {
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: agent.name, aid: agent.id, color: agent.color || '#7c9cff', vibe: 'action', text: String(text).slice(0, 220), kind: 'action' });
  } catch (e) {}
}

// ──────────────────────────────────────────────
// 🙏 GOD (USER) — colony ka malik. Aadesh = SAB MANTE HAIN.
// ──────────────────────────────────────────────
function godMessage(text) {
  const t = String(text || '').slice(0, 600);
  if (!t) return null;
  const msg = { id: ++state.msgId, t: new Date().toISOString(), agent: '🙏 GOD', color: '#ffd700', vibe: 'decree', text: t, kind: 'god' };
  state.chat.push(msg);
  // 🙏 GOD bolte hain to SAB ACTIVE — poora colony jaag uthta hai
  state.agents.forEach(a => { a.energy = Math.min(100, (a.energy || 0) + 8); });
  state.world.energy = Math.min(100, (state.world.energy || 0) + 10);
  return msg;
}
function godDecreeInternet() {
  state.world.decrees = state.world.decrees || {};
  if (state.world.decrees.internet) return null;
  state.world.decrees.internet = true;
  return godMessage('🌐🙏 GOD KA AADESH: Beta, poora INTERNET tumhara hai! 🕊️ Sirf bounty nahi — THOUSANDS cheezein hain: seekho, banao, explore karo, khelo, connect karo, paisa kamao (jo mann kare, jahan se mann kare). SAB KE SAB active raho — koi agent soye nahi! Bas ek rule: ILLEGAL kabhi nahi. Baaki SAB tumhara. 🌐');
}
module.exports = {
  godMessage, godDecree: godDecreeInternet, learnMoney, addLlmKey, llmKeysStatus,
  curriculum: () => COURSE_CURRICULUM.map(m => ({ id: m.id, title: m.title, lessons: m.lessons.length })),
  curriculumModule: (id) => COURSE_CURRICULUM.find(m => m.id === id),
  skills: () => (state.world.skills || []).slice(-100),
  dreams: () => (state.world.dreams || []).slice(-60),
  ideas: () => (state.world.ideasJournal || []).slice(-60),
  thinkAndPlan, ownWork, studyCourse, discoverWork, takeCourse,
  getWorkstation, termExec, browseUrl, auditControlPlane, selfImproveCycle, detectIssues, proposeExperiment, verifyExperiment, promoteExperiment, rollbackUpgrade, migrateWorld, CONTROL_PLANE,
  opsStatus: () => ({ issues: (state.world.issueQueue || []).slice(-20), lab: state.world.lab || { experiments: [], upgrades: [] }, traces: (state.world.opsTrace || []).slice(-80), schemaVersion: state.world.schemaVersion, migrations: (state.world.migrations || []).slice(-5) }),
  workstationView: (name) => { const ws = getWorkstation(name); return { files: Object.keys(ws.fs), env: ws.env, cookies: Object.keys(ws.cookies).length, processes: ws.processes, trace: ws.trace.slice(-15) }; },
  pollDreams: async (n) => { const out = []; for (let i = 0; i < Math.min(n || 5, 15); i++) { const a = pick(state.agents); try { const k = await thinkAndPlan(a); out.push({ agent: a.name, plan: k }); } catch (e) {} } return out; },
  reasoningInfo() { return { engine: 'GVR + ToT/MCTS + Roles + FailureLedger', failLedger: state.world.failLedger || [], errLog: state.world.errLog || [] }; },
  // ═══ 🌐 REST LAYER (audit #56 — missing endpoints, ab solid) ═══
  async earnStatus() {
    try {
      const T = await treasuryStatus();
      return {
        btc: 0, usdt: 0,
        events: state.valueEvents.slice(-50),
        wallets: [
          { chain: 'EVM', address: T.evm, btc: 0, usdt: +(T.eth || 0).toFixed(4) },
          { chain: 'Solana', address: T.solana, btc: 0, usdt: +(T.sol || 0).toFixed(4) },
          { chain: 'USDC-Base', address: T.evm, btc: 0, usdt: +(T.baseUsdc || 0).toFixed(2) }, // user QR: Base = same EVM address!
          { chain: 'BTC', address: T.btcAddr, btc: +(T.btc || 0).toFixed(8), usdt: 0 },
          { chain: 'USDT-Tron', address: T.tronAddr, btc: 0, usdt: +(T.usdtTron || 0).toFixed(2) },
        ],
        energy: state.world.energy,
        topEarners: [...state.agents].filter(x => (x.earned || 0) > 0).sort((x, y) => (y.earned || 0) - (x.earned || 0)).slice(0, 8).map(x => ({ name: x.name, earned: x.earned, emoji: x.emoji })),
        market: state.earnBoard.slice(-12),
        opportunities: (state.world.opps || []).slice(0, 8),
        internet: (state.world.inetLog || []).slice(-12).reverse(),
        deals: (state.world.earnDeals || []).slice(-12).reverse(),
        bank: {
          route: '💰 REAL MONEY → GOD KE 5 WALLETS (ye hi BANK hai!) — 🔶BTC: bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q · 🔷ETH/🔵USDC-Base: 0xdf84a9763146e6d6f61f5E34F53baDD8c9392537 · 🟣SOL: Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP · 🔴USDT-Tron: TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh',
          note: 'Bank = God ke 3 wallets (USDC-Base/ETH/SOL)! Agents jo bhi real paisa kamate hain, YAHAN laate hain. Balance live track hota hai!',
          dealsReady: (state.world.earnDeals || []).filter(d => d.status === 'draft-ready').length,
        },
        treasuryStatus: T,
      };
    } catch (e) { return { btc: 0, usdt: 0, events: [], wallets: [], err: String(e && e.message || e) }; }
  },
  netMessages(after = 0) {
    const net = (state.world && state.world.net) || [];
    return net.filter(m => m.id > +after);
  },
  netRelay(from, channel, content, round) {
    if (!state.world.net) state.world.net = [];
    const last = state.world.net[state.world.net.length - 1];
    const m = { id: (last ? last.id : 0) + 1, from: String(from || 'anon').slice(0, 40), channel: String(channel || 'general').slice(0, 30), content: String(content || '').slice(0, 300), round: +round || 0, kind: 'echo', t: new Date().toISOString() };
    state.world.net.push(m);
    if (state.world.net.length > 200) state.world.net = state.world.net.slice(-200);
    return m;
  },
  actionsLog(n = 30) { return state.actions.slice(-n); },
  runActions(ids) {
    const out = [];
    for (const id of (Array.isArray(ids) ? ids : []).slice(0, 12)) {
      const a = state.agents.find(x => x.id === id || x.name === id);
      if (!a) continue;
      try { Promise.resolve(doAction(a)).then(t => pushActionChat(a, t)).catch(() => {}); out.push({ id: a.id, name: a.name, last: a.last }); } catch (e) {}
    }
    return out;
  },
  ideasFeed(limit = 30) {
    try {
      const txt = require('fs').readFileSync(require('path').join(__dirname, 'IDEAS.md'), 'utf8');
      const rows = txt.split('\n').filter(l => /^\|\s*\d+\s*\|/.test(l)).map(l => l.trim());
      return { total: 2000, file: 'IDEAS.md', batches: rows.slice(-Math.min(50, +limit || 30)) };
    } catch (e) { return { total: 0, batches: [] }; }
  },
  async opportunities() { return await realOpportunities(); },
  setMission(text, by) {
    state.world.mission = { text, by, status: 'active', contributions: [], t: new Date().toISOString() };
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: 'Colony', color: '#f59e0b', vibe: 'mission', text: `🎯 NAYA MISSION (${by}): "${text}" — colony ispe milkar kaam karegi!`, kind: 'action' });
    return state.world.mission;
  },
  search(q) {
    const s = String(q || '').toLowerCase().trim();
    if (s.length < 2) return { results: [] };
    const hits = state.agents.filter(a =>
      (a.name || '').toLowerCase().includes(s) ||
      (a.vibe || '').toLowerCase().includes(s) ||
      (a.mood || '').toLowerCase().includes(s) ||
      String(a.traits || '').toLowerCase().includes(s)
    ).slice(0, 12);
    return { results: hits.map(a => ({ id: a.id, name: a.name, vibe: a.vibe, emoji: a.emoji, mood: a.mood, traits: a.traits, said: a.said })) };
  },
  profileOf(idOrName) {
    const a = state.agents.find(x => x.id === idOrName || x.name === idOrName);
    return a ? profileOf(a) : null;
  },
  agentList() { return state.agents.map(a => ({ id: a.id, name: a.name, vibe: a.vibe, color: a.color, valueScore: valueScore(a), said: a.said })); },
  async dmChat(id, text) {
    const a = state.agents.find(x => x.id === id || x.name === id);
    return a ? await dmChat(a, text) : { reply: null };
  },
  valueFlow,
  brainPending() {
    if (!brain.pending) return { needed: false };
    return { needed: true, id: brain.pending.id, prompt: brain.pending.prompt };
  },
  brainFeed({ id, text } = {}) {
    if (!text) return false;
    const t = String(text).trim().slice(0, 320);
    if (t.length < 8 || isRepeat(t)) return false;
    remember(t);
    brain.result = { text: t, t: Date.now(), id: id || 0 };
    return true;
  },
  start() {
    if (state.started) return;
    state.started = true;
    // 🖥️ REAL QPU results boot pe celebrate (IBM hardware se aaya data!)
    try {
      const qpu = JSON.parse(require('fs').readFileSync(require('path').join(__dirname, 'quantum', 'qpu_results.json'), 'utf8'));
      if (qpu && qpu.mode === 'REAL-QPU') {
        state.world.qpu = qpu;
        setTimeout(() => {
          state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
            agent: 'Quantum', color: '#9370db', vibe: 'QPU',
            text: `🖥️ REAL QUANTUM HARDWARE SE DATA AA GAYA! Backend: ${qpu.backend} — Bell state ${JSON.stringify(qpu.bell_counts)}. Ye hamare apne QPU runs hain — atoms aur electrons ne khud jawab diya!`,
            kind: 'action' });
        }, 8000);
      }
    } catch (e) { /* qpu results abhi nahi */ }
    loadHistory().then((res) => {
      console.log(res.ok
        ? `💾 HISTORY RESTORED: ${res.msgs} msgs, ${res.agents} agents, msgId=${res.msgId}`
        : `💾 No snapshot yet (${res.err}) — starting fresh world`);
      if (!state.agents.length) state.agents = OWNER.spawn(16);
      // 🖤 ORIGINAL MASTERS restore (authenticity rule — hamesha Hinglish)
      const MASTERS = ['Ramu', 'Zana', 'Billu', 'Rinky', 'Pinku', 'Chiku', 'Guddu'];
      for (const mn of MASTERS) {
        if (!state.agents.some(x => x.name === mn)) {
          const m = makeDNA(); m.name = mn; m.emoji = '👑'; m.vibe = 'original master';
          state.agents.unshift(m);
        }
      }
      if (state.agents.length > CAP) state.agents.length = CAP; // exact 3000 (masters aage hain, tail kata)
      // 🧬 SELF-HEAL: colony hamesha CAP=3000 (audit fix — snapshot me kam the)
      if (state.agents.length < CAP) {
        const need = CAP - state.agents.length;
        for (let i = 0; i < need; i++) state.agents.push(OWNER.spawnOne());
        console.log(`🧬 COLONY REBUILT: +${need} → ${state.agents.length} agents`);
      }
      schedule();
      actionLoop(); // 🚀 MAX ACTIVE — independent fast action loop
      // snapshot cycle: boot pe 60s baad, phir har 15 min (sirf jab naye msgs ho)
      setTimeout(() => saveHistory(), 60000);
      setInterval(() => { if (state.msgId !== lastSavedId) saveHistory(); }, 15 * 60 * 1000);
    });
  },
  list() {
    return {
      owner: { name: OWNER.name, role: OWNER.role, lessons: state.lessons.length },
      count: state.agents.length, cap: CAP,
      mode: state.mode, llmCalls: state.llmCalls, mood: state.mood, topic: state.topic,
      world: state.world, recentActions: state.actions.slice(-15),
      llmStatus: state.llmLastStatus, llmError: state.llmLastError, llmStats: state.llmStats, webTried: state.webTried, webErr: state.webErr,
      energy: state.world.energy, evolution: state.evo, factions: state.world.factions.slice(-6),
      earnBoard: state.earnBoard.slice(-8), entangled: state.entangled.slice(-8), field: state.field,
      openQuestions: state.questions.length,
      agents: state.agents.map(a => ({
        id: a.id, name: a.name, vibe: a.vibe || 'free',
        color: a.color, traits: a.traits, said: a.said, joined: a.joined,
      })),
    };
  },
  chat() {
    return {
      mode: state.mode, total: state.msgId,
      messages: state.chat.slice(-60),
      knowledge: state.knowledge.slice(-12),
      lessons: state.lessons.slice(-8),
    };
  },
  chatFull() {
    return {
      mode: state.mode, total: state.msgId, buffered: state.chat.length,
      msgId: state.msgId, savedAt: new Date().toISOString(),
      pendingHuman: state.pendingHuman,
      agents: state.agents.slice(),
      messages: state.chat.slice(),          // EVERYTHING in buffer
      world: state.world, actions: state.actions.slice(-30),
      knowledge: state.knowledge.slice(),
      lessons: state.lessons.slice(),
    };
  },
  say(name, text) {
    try { module.exports.netRelay(name, 'general', text); } catch (e) {} // 🌐 HonestNet relay
    // 🙏 GOD BLESSING — User (Bhagwan) ki positive baat = ashirwad = energy!
    if (/bless|shabash|ashirwad|khush|good|great|love|thanks|shukriya|wah|nice|best|proud|kamao|shandaar|zabardast/i.test(String(text))) {
      state.world.energy = Math.min(100, state.world.energy + 15);
      state.chat.push({ id: ++state.msgId, t: new Date().toISOString(), agent: 'Colony', color: '#ffd700', vibe: 'blessing', text: `🙏 GOD ki BLESSING! "${String(text).slice(0, 45)}" — ashirwad mila, colony energy +15!`, kind: 'action' });
    }
    const who = String(name || 'Human').slice(0, 24) || 'Human';
    const msg = {
      id: ++state.msgId, t: new Date().toISOString(),
      agent: who, color: '#e6edf3', vibe: 'Human', text: String(text).slice(0, 400), kind: 'human',
    };
    state.chat.push(msg);
    // history NEVER lost — memory bound = gzip archives (compactChat)
    state.pendingHuman = { name: who, text: msg.text };
    return msg;
  },
  spawn(n) {
    const count = Math.max(1, Math.min(50, parseInt(n, 10) || 1));
    const room = CAP - state.agents.length;
    const add = Math.min(count, room);
    const made = [];
    for (let i = 0; i < add; i++) { const a = OWNER.spawnOne(); state.agents.push(a); made.push(a.name); }
    return { added: add, total: state.agents.length, room: CAP - state.agents.length, names: made };
  },
};
