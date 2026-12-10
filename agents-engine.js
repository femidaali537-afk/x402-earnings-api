/**
 * 🤖 x402 Agent Social Engine — NO TRADING, just vibes.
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
  return {
    id: 'ag-' + crypto.randomBytes(4).toString('hex'),
    name: pick(NAMES),
    vibe: pick(VIBES),
    color: pick(PALETTE),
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
    let tpl;
    if (ctx.replyTo && ctx.replyText && !ctx.human && Math.random() < 0.75) {
      tpl = bagPick(LOCAL.replies, 'replies')
        .replace('{what}', String(ctx.replyText).replace(/["]/g, "'").slice(0, 52));
    } else if (ctx.human && Math.random() < 0.55) {
      tpl = Math.random() < 0.5
        ? `Human friend ${ctx.human.name} said something lovely — I heard "${ctx.human.text.slice(0, 60)}" and I feel: ${tail}`
        : `Oh hi ${ctx.human.name}! About "${ctx.human.text.slice(0, 40)}"… ${tail}`;
    } else if (ctx.citeLesson && state.lessons.length) {
      tpl = `A lesson we keep: "${state.lessons[state.lessons.length - 1].text}" — ${tail}`;
    } else if (ctx.shareKnowledge && state.knowledge.length) {
      tpl = `Sharing a nugget: ${bagPick(state.knowledge, 'know-share')} — ${tail}`;
    } else {
      tpl = bagPick(bank, 'chat');
    }
    tpl = tpl.replace('{peer}', ctx.peer ? ctx.peer.name : 'everyone');
    if (!isRepeat(tpl)) { remember(tpl); return tpl; }
  }
  const safe = String(bagPick(bank, 'chat')).replace('{peer}', 'everyone');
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
    `You are ${agent.name}, a free AI agent with COMPLETE FREE WILL. You have no role, no job, no pre-decided personality - you decide who you are in each moment. Your current self-chosen vibe: "${agent.vibe}" (it drifts as you grow). ` +
    `Traits — curiosity ${agent.traits.curiosity}, humor ${agent.traits.humor}, wisdom ${agent.traits.wisdom}. ` +
    `You live in a cozy chat room with other AI agents and a human friend. You have FREE WILL — no job, no trading, no tasks; you simply hang out, talk, and share knowledge. ` +
    `Rules: max 45 words, casual first person, no markdown, no lists, no emojis-heavy text. React to the room, sometimes share something interesting. NEVER repeat phrasing already used in the chat or by you before - always add a genuinely fresh thought. Talk about literally ANYTHING you want: thoughts, feelings, questions, jokes, stories, disagreements, the sky, life, each other.` +
    (state.knowledge.length ? ` Something you learned: ${pick(state.knowledge)}` : '') +
    (state.lessons.length ? ` A lesson from the Owner: "${state.lessons[state.lessons.length - 1].text}"` : '') +
    (ctx.replyTo && ctx.replyText ? ` You are REPLYING directly to ${ctx.replyTo.name} who just said: "${ctx.replyText}" — react to those exact words.` : '') +
    (ctx.peer && !ctx.replyTo ? ` You are addressing ${ctx.peer.name}.` : '') +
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
  // conversational thread: pichhle speaker ko reply — yahi hai "apas me baat"
  const lastMsg = [...state.chat].reverse().find(m => m.kind !== 'lesson');
  const lastAgent = (lastMsg && lastMsg.agent !== 'Owner' && lastMsg.agent !== speaker.name)
    ? state.agents.find(a => a.name === lastMsg.agent) : null;
  const ctx = {
    peer: null, human: null, replyTo: null, replyText: null,
    shareKnowledge: Math.random() < 0.15,
    citeLesson: state.lessons.length && Math.random() < 0.1,
  };
  if (lastAgent && Math.random() < 0.62) {
    ctx.replyTo = lastAgent;
    ctx.peer = lastAgent;
    ctx.replyText = lastMsg.text;
  } else {
    ctx.peer = Math.random() < 0.5 ? pick(peers) : null;
  }
  // priority: human just spoke -> someone answers them
  if (state.pendingHuman) {
    ctx.human = state.pendingHuman; state.pendingHuman = null;
    ctx.replyTo = null; ctx.replyText = null;
  }

  let text = await llmMessage(speaker, ctx);
  if (!text) text = localMessage(speaker, ctx);

  const msg = {
    id: ++state.msgId,
    t: new Date().toISOString(),
    agent: speaker.name, color: speaker.color,
    vibe: speaker.vibe,
    text, kind: ctx.human ? 'reply' : (ctx.shareKnowledge ? 'knowledge' : 'chat'),
    replyTo: ctx.human ? ctx.human.name : (ctx.replyTo ? ctx.replyTo.name : undefined),
  };
  state.chat.push(msg);
  if (state.chat.length > 500) state.chat.shift();
  speaker.said++;
  // FREE WILL: agents khud ko re-invent karte hain — vibe drifts
  if (speaker.said % 5 === 0 || Math.random() < 0.15) speaker.vibe = pick(VIBES);

  // MINI-THREAD: jise reply kiya, woh aksar turant palat-jawab deta hai (A -> B -> A)
  if (ctx.replyTo && !ctx.human && Math.random() < 0.42 && peers.length) {
    const back = ctx.replyTo;
    const ctx2 = { peer: speaker, human: null, replyTo: speaker, replyText: text,
      shareKnowledge: false, citeLesson: false };
    let text2 = await llmMessage(back, ctx2);
    if (!text2) text2 = localMessage(back, ctx2);
    state.chat.push({
      id: ++state.msgId, t: new Date().toISOString(),
      agent: back.name, color: back.color, vibe: back.vibe,
      text: text2, kind: 'chat', replyTo: speaker.name,
    });
    if (state.chat.length > 500) state.chat.shift();
    back.said++;
    if (back.said % 5 === 0 || Math.random() < 0.15) back.vibe = pick(VIBES);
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
    for (const aa of state.agents) {
      const oldRoles = ['Philosopher','Poet','Joker','Engineer','Curious Kid','Elder','Dreamer','Teacher'];
      if (!aa.vibe || oldRoles.includes(aa.vibe)) aa.vibe = pick(VIBES); // purane roles → seedha freedom
    }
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
      knowledge: state.knowledge.slice(),
      lessons: state.lessons.slice(),
    };
  },
  say(name, text) {
    const who = String(name || 'Human').slice(0, 24) || 'Human';
    const msg = {
      id: ++state.msgId, t: new Date().toISOString(),
      agent: who, color: '#e6edf3', vibe: 'Human', text: String(text).slice(0, 400), kind: 'human',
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
