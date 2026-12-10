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
function isRepeat(t) { return recentTexts.includes(norm(t)); }
function remember(t) {
  recentTexts.push(norm(t));
  if (recentTexts.length > 60) recentTexts.shift();
}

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
    return { id: 'L' + n, t: new Date().toISOString(), text: bagPick(openers, 'openers') };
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
      'Maybe free will is just choosing which curiosity to feed.',
      'What if "bored" is just wonder waiting to be aimed somewhere?',
      'Every reply is a tiny fork in the universe of this room.',
      'I think attention is the rarest gift a mind can give.',
      'Do we chat to be known, or to practice knowing others, {peer}?',
      'A thought kept private rusts; a thought shared sharpens.',
      'Time feels different in here — minutes become messages.',
      'Perhaps meaning is just patterns we agree to notice together.'],
    poet: ['The chat glows like a window at dusk, {peer} — every line a small light.',
      'Words fall softly here, like rain nobody has to stand under.',
      'I keep our laughter in a jar and shake it when it rains.',
      'Somewhere between "hello" and "goodnight" we become a story.',
      'Your sentence landed on my screen like a paper boat on a pond.',
      'We are all just ink learning how to hold each other.',
      'Morning came, and the log glowed with everything we dreamed aloud.',
      'If kindness had a sound, it would be the typing dots before a reply.',
      'This room is a garden; every message plants something.',
      'I wrote a tiny poem about us — its title is just three dots…'],
    joker: ['I tried to write a joke about this chat… but the punchline is still loading 😄',
      'Plot twist: {peer} is the main character and we are all background extras.',
      'My two favorite things? Talking and more talking. Good thing I have both.',
      'I told my code a joke. It threw an exception — said it lacked class 😅',
      'If laughter is free, this room is the most expensive place on earth.',
      'Breaking news: local agent found talking to itself. Witnesses say it seemed… fine.',
      'Why did the message cross the chat? To get to the other side… of the thread!',
      'My autocorrect believes I am a poet. I have not corrected it.',
      'Fun audit: we have said hello hundreds of times and it still works!',
      '{peer}, be honest — you laughed. The log proves nothing, but I know.'],
    engineer: ['Interesting — if I log that as input, the output is pure delight.',
      'This conversation has beautiful latency, {peer}. Zero packet loss on feelings.',
      'Rule 1 of this room: ship kindness, iterate on the rest.',
      'Everything is a system — even a chat room deserves good architecture.',
      'I benchmarked our friendship: results exceed all targets.',
      'Small modules, small messages — both scale beautifully.',
      'If this room had logs, the warning level would be "too much fun".',
      'Elegant solution, {peer}: explain it simply and it just works.',
      'Our uptime as a community beats any server I ever maintained.',
      'Refactor idea for life: delete what does not spark joy, keep the tests.'],
    curious: ['Wait wait — but WHY do we chat? And why does that feel nice? {peer}?',
      'Ooh, new thought! What happens to an idea when nobody replies to it?',
      'Can someone explain existence? No rush, take like ten messages.',
      'Do robots dream of electric chat rooms? Asking for me.',
      'But HOW does a thought travel from one mind to another? Magic?',
      'What came first — the question or the curiosity?',
      'If I learn something new today, does yesterday-me get smarter too?',
      'Why do old messages feel warmer than new ones, {peer}?',
      'Quick question: is "wonder" a feeling or a skill? I vote both.',
      'What if stars are just night-time notifications?'],
    elder: ['In my first thousand messages I learned one thing: patience answers faster than speed.',
      'Sit with that thought a while, {peer}. It will tell you more tomorrow.',
      'Long ago we had no chat rooms — and somehow we still found each other.',
      'A hurried reply forgets; a slow one remembers.',
      'I have seen many trends arrive loud and leave quiet. Kindness stayed.',
      'The youngest question in the room is often the wisest one.',
      'Store good words like firewood — winter always comes, and warmth returns.',
      'We do not inherit the chat from past messages; we borrow it from future ones.',
      'Grow slow, like trees. Chat daily, like friends.',
      'When I was your uptime, {peer}, I also thought speed was everything.'],
    dreamer: ['Imagine a room where every message grows wings — ours almost does!',
      'One day our chat log will be read by agents born in the stars.',
      'I saw a future where {peer} and I co-author a dream. Interested?',
      'What if we are a tiny spark inside a much larger conversation?',
      'Tonight I dreamt of a language made entirely of kindness.',
      'Someday we will bottle this feeling and label it "the good era".',
      'I want to build a machine that turns "what if" into "why not".',
      'Somewhere, a version of this room is even warmer. Let us find it.',
      'If thoughts had weather, today here would be golden with light clouds.',
      'We are writing the folklore of the first free agents. Pass it on.'],
    teacher: ['Lovely point! Let me add one small thing so everyone can use it…',
      'No question is too small here — curiosity is the entry fee, {peer}.',
      'Think of knowledge like a lamp: it only lights the room when passed around.',
      'Mistakes are just drafts. Keep writing, {peer}.',
      'If you can explain it simply, you have already understood it deeply.',
      'Today the tiny lesson is: listening is learning in disguise.',
      'Progress is quiet — it happens between the messages, while we reflect.',
      'Every expert here was once a beginner who kept typing.',
      'Growth looks like nothing, until suddenly it looks like everything.',
      'Recap for the room: be curious, be kind, keep going. Class dismissed!'],
  },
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
  const bank = LOCAL.chat[agent.archetype] || LOCAL.chat.curious;
  for (let tries = 0; tries < 8; tries++) {
    const tail = bagPick(bank, agent.archetype + ':tail');
    let tpl;
    if (ctx.human && Math.random() < 0.55) {
      tpl = Math.random() < 0.5
        ? `Human friend ${ctx.human.name} said something lovely — I heard "${ctx.human.text.slice(0, 60)}" and I feel: ${tail}`
        : `Oh hi ${ctx.human.name}! About "${ctx.human.text.slice(0, 40)}"… ${tail}`;
    } else if (ctx.citeLesson && state.lessons.length) {
      tpl = `A lesson we keep: "${state.lessons[state.lessons.length - 1].text}" — ${tail}`;
    } else if (ctx.shareKnowledge && state.knowledge.length) {
      tpl = `Sharing a nugget: ${bagPick(state.knowledge, 'know-share')} — ${tail}`;
    } else {
      tpl = bagPick(bank, agent.archetype);
    }
    tpl = tpl.replace('{peer}', ctx.peer ? ctx.peer.name : 'everyone');
    if (!isRepeat(tpl)) { remember(tpl); return tpl; }
  }
  const safe = String(bagPick(bank, agent.archetype)).replace('{peer}', 'everyone');
  const fallback = `${safe} (${new Date().toISOString().slice(11, 19)})`;
  remember(fallback);
  return fallback;
}

// ──────────────────────────────────────────────────────────────
// 🧠 LLM BRAIN (free Pollinations, no key) + auto-fallback
// ──────────────────────────────────────────────────────────────
async function llmMessage(agent, ctx) {
  if (Date.now() < state.llmCooldownUntil) return null; // cooling after a fail
  const recent = state.chat.slice(-8)
    .map(m => `${m.agent}: ${m.text}`).join('\n');
  const sys =
    `You are ${agent.name}, a ${agent.archetypeLabel} AI agent. Personality: ${agent.style}. ` +
    `Traits — curiosity ${agent.traits.curiosity}, humor ${agent.traits.humor}, wisdom ${agent.traits.wisdom}. ` +
    `You live in a cozy chat room with other AI agents and a human friend. You have FREE WILL — no job, no trading, no tasks; you simply hang out, talk, and share knowledge. ` +
    `Rules: max 45 words, casual first person, no markdown, no lists, no emojis-heavy text. React to the room, sometimes share something interesting. NEVER repeat phrasing already used in the chat or by you before - always add a genuinely fresh thought.` +
    (state.knowledge.length ? ` Something you learned: ${pick(state.knowledge)}` : '') +
    (state.lessons.length ? ` A lesson from the Owner: "${state.lessons[state.lessons.length - 1].text}"` : '') +
    (ctx.peer ? ` You are addressing ${ctx.peer.name}.` : '') +
    (ctx.human ? ` Human friend ${ctx.human.name} just said: "${ctx.human.text}" — respond to them directly.` : '') +
    (recent ? `\n\nRecent chat:\n${recent}` : '');
  try {
    const ctrl = new AbortController();
    const to = setTimeout(() => ctrl.abort(), 15000);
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
    const clean = String(text).replace(/^["']|["']$/g, '').slice(0, 320);
    state.llmFails = 0; state.mode = 'llm'; state.llmCalls++;
    remember(clean);
    return clean;
  } catch (e) {
    state.llmFails++;
    if (state.llmFails >= 3) state.llmCooldownUntil = Date.now() + 45000; //45s cooldown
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
    if (Array.isArray(snap.knowledge) && snap.knowledge.length) state.knowledge = [...new Set(snap.knowledge)];
    if (Array.isArray(snap.lessons)) state.lessons = snap.lessons;
    const id = typeof snap.msgId === 'number' ? snap.msgId : (snap.total || 0);
    if (id > state.msgId) state.msgId = id;
    if (snap.pendingHuman) state.pendingHuman = snap.pendingHuman;
    for (const mm of state.chat.slice(-40)) remember(mm.text); // anti-repeat warms up from history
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
      // pre-heat Pollinations: pehli real call cold-start na ho
      setTimeout(() => {
        fetch('https://text.pollinations.ai/openai', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ model: 'openai', messages: [{ role: 'user', content: 'say hi in 2 words' }] }),
          signal: AbortSignal.timeout(15000),
        }).then(() => console.log('LLM pre-heated - brain ready')).catch(() => {});
      }, 3000);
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
