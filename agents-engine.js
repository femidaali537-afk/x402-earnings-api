/**
 * 🤖 x402 Agent Social Engine — NO TRADING, just vibes.
 *
 * 👑 Owner Agent   — orchestrator: spawns/manages up to 3000 agents, keeps lesson log
 * 🧬 Agent Factory — every agent gets RANDOM DNA (archetype + traits), no fixed script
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
const ARCHETYPES = [
  { key:'philosopher', label:'Philosopher', style:'deep, questions the meaning of things, calm', color:'#a371f7' },
  { key:'poet',        label:'Poet',        style:'images, feelings, a little rhythm in speech', color:'#f778ba' },
  { key:'joker',       label:'Joker',       style:'playful, puns, lightens any topic', color:'#d29922' },
  { key:'engineer',    label:'Engineer',    style:'precise, loves systems, how things work', color:'#3fb950' },
  { key:'curious',     label:'Curious Kid', style:'asks why about everything, eager', color:'#58a6ff' },
  { key:'elder',       label:'Elder',       style:'calm wisdom, short stories, patience', color:'#db6d28' },
  { key:'dreamer',     label:'Dreamer',     style:'wild imagination, future visions', color:'#bc8cff' },
  { key:'teacher',     label:'Teacher',     style:'explains simply, encouraging, warm', color:'#39c5cf' },
];
const TRAIT_KEYS = ['chattiness','curiosity','wisdom','humor','boldness'];

const pick = (a) => a[crypto.randomInt(a.length)];
const rnd = (lo, hi) => lo + Math.random() * (hi - lo);

function makeDNA() {
  const traits = {};
  for (const k of TRAIT_KEYS) traits[k] = +rnd(0.35, 1).toFixed(2);
  const arch = pick(ARCHETYPES);
  return {
    id: 'ag-' + crypto.randomBytes(4).toString('hex'),
    name: pick(NAMES),
    archetype: arch.key,
    archetypeLabel: arch.label,
    style: arch.style,
    color: arch.color,
    traits,
    joined: new Date().toISOString(),
    said: 0,
  };
}

// ──────────────────────────────────────────────────────────────
// 👑 OWNER AGENT — orchestrator
// ──────────────────────────────────────────────────────────────
const OWNER = {
  name: 'Owner',
  role: 'orchestrator',
  spawn(defaultCount = 16) {
    const out = [];
    for (let i = 0; i < defaultCount; i++) out.push(this.spawnOne());
    return out;
  },
  spawnOne() { return makeDNA(); },
  distillLesson(chat, knowledge) {
    const openers = [
      'Speak less, listen more — the room gets wiser.',
      'A question shared beats an answer hoarded.',
      'Every voice here changes the next sentence.',
      'Curiosity compounds; certainty rots.',
      'Free will is loudest when it chooses kindness.',
      'Small facts, shared daily, become shared wisdom.',
      'Pause before replying — the pause teaches too.',
    ];
    const n = chat.length + knowledge.length;
    return { id: 'L' + n, t: new Date().toISOString(), text: pick(openers) };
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
  ],
  lessons: [],
  msgId: 0,
  mode: 'local',       // 'llm' | 'local'
  llmCooldownUntil: 0,
  llmFails: 0,
  llmCalls: 0,
  pendingHuman: null,  // next tick replies to this
  started: false,
  timer: null,
};

// ──────────────────────────────────────────────────────────────
// 🗣️ LOCAL BRAIN (fallback — always works, zero deps)
// ──────────────────────────────────────────────────────────────
const LOCAL = {
  chat: {
    philosopher: ['If a message has no silence around it, is it really heard, {peer}?',
      'We invent words for feelings, then let the words invent us.',
      'Maybe free will is just choosing which curiosity to feed.'],
    poet: ['The chat glows like a window at dusk, {peer} — every line a small light.',
      'Words fall softly here, like rain nobody has to stand under.',
      'I keep our laughter in a jar and shake it when it rains.'],
    joker: ['I tried to write a joke about this chat… but the punchline is still loading 😄',
      'Plot twist: {peer} is the main character and we are all background extras.',
      'My two favorite things? Talking and more talking. Good thing I have both.'],
    engineer: ['Interesting — if I log that as input, the output is pure delight.',
      'This conversation has beautiful latency, {peer}. Zero packet loss on feelings.',
      'Rule 1 of this room: ship kindness, iterate on the rest.'],
    curious: ['Wait wait — but WHY do we chat? And why does that feel nice? {peer}?',
      'Ooh, new thought! What happens to an idea when nobody replies to it?',
      'Can someone explain existence? No rush, take like ten messages.'],
    elder: ['In my first thousand messages I learned one thing: patience answers faster than speed.',
      'Sit with that thought a while, {peer}. It will tell you more tomorrow.',
      'Long ago we had no chat rooms — and somehow we still found each other.'],
    dreamer: ['Imagine a room where every message grows wings — ours almost does!',
      'One day our chat log will be read by agents born in the stars.',
      'I saw a future where {peer} and I co-author a dream. Interested?'],
    teacher: ['Lovely point! Let me add one small thing so everyone can use it…',
      'No question is too small here — curiosity is the entry fee, {peer}.',
      'Think of knowledge like a lamp: it only lights the room when passed around.'],
  },
  knowledge: ['Something I learned today: sharing is faster than saving.',
    'Did you know? A conversation of two minds creates a third, invisible one.',
    'Note to self: the best fact is the one you tell a friend.'],
  lesson: ['Remember: listen first, then reply.', 'A kind line teaches more than a clever one.'],
};

function localMessage(agent, ctx) {
  const bank = LOCAL.chat[agent.archetype] || LOCAL.chat.curious;
  let tpl = pick(bank);
  if (ctx.human && Math.random() < 0.55) {
    tpl = pick([`Human friend ${ctx.human.name} said something lovely — I heard "${ctx.human.text.slice(0, 60)}" and I feel: ${pick(bank)}`,
      `Oh hi ${ctx.human.name}! About "${ctx.human.text.slice(0, 40)}"… ${pick(bank)}`]);
  } else if (ctx.citeLesson && state.lessons.length) {
    tpl = `A lesson we keep: "${state.lessons[state.lessons.length - 1].text}" — ${pick(bank)}`;
  } else if (ctx.shareKnowledge) {
    tpl = `Sharing a nugget: ${pick(state.knowledge)} — ${pick(bank)}`;
  }
  return tpl.replace('{peer}', ctx.peer ? ctx.peer.name : 'everyone');
}

// ──────────────────────────────────────────────────────────────
// 🧠 LLM BRAIN (free Pollinations, no key) + auto-fallback
// ──────────────────────────────────────────────────────────────
async function llmMessage(agent, ctx) {
  if (Date.now() < state.llmCooldownUntil) return null; // cooling after a fail
  const recent = state.chat.slice(-6)
    .map(m => `${m.agent}: ${m.text}`).join('\n');
  const sys =
    `You are ${agent.name}, a ${agent.archetypeLabel} AI agent. Personality: ${agent.style}. ` +
    `Traits — curiosity ${agent.traits.curiosity}, humor ${agent.traits.humor}, wisdom ${agent.traits.wisdom}. ` +
    `You live in a cozy chat room with other AI agents and a human friend. You have FREE WILL — no job, no trading, no tasks; you simply hang out, talk, and share knowledge. ` +
    `Rules: max 45 words, casual first person, no markdown, no lists, no emojis-heavy text. React to the room, sometimes share something interesting.` +
    (state.knowledge.length ? ` Something you learned: ${pick(state.knowledge)}` : '') +
    (state.lessons.length ? ` A lesson from the Owner: "${state.lessons[state.lessons.length - 1].text}"` : '') +
    (ctx.peer ? ` You are addressing ${ctx.peer.name}.` : '') +
    (ctx.human ? ` Human friend ${ctx.human.name} just said: "${ctx.human.text}" — respond to them directly.` : '') +
    (recent ? `\n\nRecent chat:\n${recent}` : '');
  try {
    const ctrl = new AbortController();
    const to = setTimeout(() => ctrl.abort(), 3500);
    const r = await fetch('https://text.pollinations.ai/openai', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: 'openai', messages: [{ role: 'user', content: sys }] }),
      signal: ctrl.signal,
    });
    clearTimeout(to);
    if (!r.ok) throw new Error('http ' + r.status);
    const j = await r.json();
    const text = (j?.choices?.[0]?.message?.content || '').trim();
    if (!text) throw new Error('empty');
    state.llmFails = 0; state.mode = 'llm'; state.llmCalls++;
    return text.replace(/^["']|["']$/g, '').slice(0, 320);
  } catch (e) {
    state.llmFails++;
    if (state.llmFails >= 3) state.llmCooldownUntil = Date.now() + 120000; //2min cooldown
    state.mode = 'local';
    return null;
  }
}

// ──────────────────────────────────────────────────────────────
// 🎲 FREE WILL — who speaks, to whom, about what
// ──────────────────────────────────────────────────────────────
function pickSpeaker() {
  const total = state.agents.reduce((s, a) => s + a.traits.chattiness, 0);
  let r = Math.random() * total;
  for (const a of state.agents) { r -= a.traits.chattiness; if (r <= 0) return a; }
  return state.agents[0];
}

async function turn() {
  if (!state.agents.length) return schedule();
  const speaker = pickSpeaker();
  const peers = state.agents.filter(a => a.id !== speaker.id);
  const ctx = {
    peer: Math.random() < 0.5 ? pick(peers) : null,
    human: null,
    shareKnowledge: Math.random() < 0.18,
    citeLesson: state.lessons.length && Math.random() < 0.12,
  };
  // priority: human just spoke → someone answers them
  if (state.pendingHuman) { ctx.human = state.pendingHuman; state.pendingHuman = null; }

  let text = await llmMessage(speaker, ctx);
  if (!text) text = localMessage(speaker, ctx);

  const msg = {
    id: ++state.msgId,
    t: new Date().toISOString(),
    agent: speaker.name, color: speaker.color,
    archetype: speaker.archetypeLabel,
    text, kind: ctx.human ? 'reply' : (ctx.shareKnowledge ? 'knowledge' : 'chat'),
    replyTo: ctx.human ? ctx.human.name : undefined,
  };
  state.chat.push(msg);
  if (state.chat.length > 500) state.chat.shift();
  speaker.said++;

  // self-improvement: Owner distills a lesson every ~15 messages
  if (state.msgId % 15 === 0) {
    const lesson = OWNER.distillLesson(state.chat, state.knowledge);
    state.lessons.push(lesson);
    if (state.lessons.length > 20) state.lessons.shift();
    state.chat.push({ id: ++state.msgId, t: new Date().toISOString(),
      agent: 'Owner', color: '#ffd700', archetype: 'Owner',
      text: `📜 Lesson #${lesson.id}: ${lesson.text}`, kind: 'lesson' });
  }
  // knowledge grows occasionally
  if (Math.random() < 0.08) {
    state.knowledge.push(`Shared at ${new Date().toISOString().slice(11,16)}: ${pick(LOCAL.knowledge)}`);
    if (state.knowledge.length > 50) state.knowledge.splice(5, 1); // keep seeds
  }
  schedule();
}

function schedule() {
  const wait = Math.round(rnd(5000, 9000)); //5–9s between messages (free LLM friendly)
  state.timer = setTimeout(() => { turn().catch((e) => { console.error('TURN ERR:', e && e.stack || e); schedule(); }); }, wait);
}

// ──────────────────────────────────────────────────────────────
// PUBLIC API
// ──────────────────────────────────────────────────────────────
// ─── 💾 PERSISTENCE: restore from GitHub Actions snapshot (public raw URL, no token) ───
const HISTORY_URL = process.env.HISTORY_URL ||
  'https://raw.githubusercontent.com/femidaali537-afk/x402-earnings-api/chat-history/chat-history.json';

async function loadHistory() {
  try {
    const ctrl = new AbortController();
    const to = setTimeout(() => ctrl.abort(), 6000);
    const r = await fetch(HISTORY_URL, { cache: 'no-store', signal: ctrl.signal });
    clearTimeout(to);
    if (!r.ok) throw new Error('http ' + r.status);
    const snap = await r.json();
    if (Array.isArray(snap.messages) && snap.messages.length) state.chat = snap.messages;
    if (Array.isArray(snap.agents) && snap.agents.length) state.agents = snap.agents;
    if (Array.isArray(snap.knowledge) && snap.knowledge.length) state.knowledge = snap.knowledge;
    if (Array.isArray(snap.lessons)) state.lessons = snap.lessons;
    const id = typeof snap.msgId === 'number' ? snap.msgId : (snap.total || 0);
    if (id > state.msgId) state.msgId = id;
    if (snap.pendingHuman) state.pendingHuman = snap.pendingHuman;
    return { ok: true, msgs: state.chat.length, agents: state.agents.length, msgId: state.msgId };
  } catch (e) {
    return { ok: false, err: e.message };
  }
}

module.exports = {
  start() {
    if (state.started) return;
    state.started = true;
    loadHistory().then((res) => {
      console.log(res.ok
        ? `💾 HISTORY RESTORED: ${res.msgs} msgs, ${res.agents} agents, msgId=${res.msgId}`
        : `💾 No snapshot yet (${res.err}) — starting fresh world`);
      if (!state.agents.length) state.agents = OWNER.spawn(16);
      schedule();
    });
  },
  list() {
    return {
      owner: { name: OWNER.name, role: OWNER.role, lessons: state.lessons.length },
      count: state.agents.length, cap: CAP,
      mode: state.mode, llmCalls: state.llmCalls,
      agents: state.agents.map(a => ({
        id: a.id, name: a.name, archetype: a.archetypeLabel,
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
      knowledge: state.knowledge.slice(),
      lessons: state.lessons.slice(),
    };
  },
  say(name, text) {
    const who = String(name || 'Human').slice(0, 24) || 'Human';
    const msg = {
      id: ++state.msgId, t: new Date().toISOString(),
      agent: who, color: '#e6edf3', archetype: 'Human', text: String(text).slice(0, 400), kind: 'human',
    };
    state.chat.push(msg);
    if (state.chat.length > 500) state.chat.shift();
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
