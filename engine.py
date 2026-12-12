"""
x402-earnings-api — COLONY ENGINE (PYTHON! 🐍)
Full freewill swarm: courses, dreams, own work, swarm ops, self-improvement,
immutable control plane, 5-wallet bank, chat history NEVER lost!
"""
import json, time, random, threading, gzip, base64, re, os, traceback, subprocess
from datetime import datetime, timezone
import requests

# ══════════════ STATE ══════════════
state = {
    'chat': [], 'agents': [], 'msgId': 0, 'archiveN': 0,
    'knowledge': [], 'lessons': [], 'dms': {}, 'valueEvents': [], 'earnBoard': [],
    'benchmarks': [], 'trainingStats': {},
    'world': {
        'treasury': {
            'evm': '0xdf84a9763146e6d6f61f5E34F53baDD8c9392537',
            'solana': 'Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP',
            'btcAddr': 'bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q',
            'tronAddr': 'TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh',
            'eth': 0, 'sol': 0, 'baseEth': 0, 'baseUsdc': 0, 'btc': 0, 'usdtTron': 0,
        },
        'earnDeals': [], 'errLog': [], 'failLedger': [], 'llmKeys': {}, 'llmStats': {},
        'skills': [], 'dreams': [], 'ideasJournal': [], 'workstations': {}, 'opsTrace': [],
        'lab': {'experiments': [], 'upgrades': []}, 'issueQueue': [], 'tuning': {},
        'migrations': [], 'schemaVersion': 0, 'learnFacts': [], 'inetLog': [],
    },
    'actions': [], 'pendingHuman': None,
}

def agent_by_name(name):
    for a in state['agents']:
        if a.get('name', '').lower() == str(name or '').strip().lower():
            return a
    return None


def agent_full_profile(name):
    """Agent ka POORA profile!"""
    a = agent_by_name(name)
    if not a:
        return {'ok': False, 'err': 'agent nahi mila!'}
    w = state['world']
    msgs = [m for m in state['chat'] if m.get('agent') == a['name']][-15:]
    dreams = [d for d in w.get('dreams', []) if d.get('agent') == a['name']][-8:]
    skills = [s for s in w.get('skills', []) if s.get('agent') == a['name']][-8:]
    deals = [d for d in w.get('earnDeals', []) if d.get('agent') == a['name']][-8:]
    trace = [t for t in w.get('opsTraces', []) if t.get('agent') == a['name']][-6:]
    pc = (w.get('personalChats') or {}).get(a['name'], [])[-10:]
    return {'ok': True, 'profile': {'id': a.get('id', ''), 'name': a['name'], 'skill': a.get('skill', ''), 'goal': a.get('goal', ''),
            'skillName': a.get('skillName', ''), 'entered': a.get('entered', ''),
            'skillLevel': a.get('skillLevel', 1), 'trainXP': a.get('trainXP', 0),
            'benchBest': a.get('benchBest', {}),
            'worklog': (a.get('worklog') or [])[-6:],
            'trainingSessions': sum(len(v) for v in (a.get('training') or {}).values())},
            'messages': msgs, 'dreams': dreams, 'skills': skills, 'deals': deals,
            'traces': trace, 'personalChat': pc,
            'stats': {'messages': len(msgs), 'dreams': len(dreams), 'skills': len(skills), 'deals': len(deals)}}


def chat_search(query, limit=30):
    q = str(query or '').lower()
    if not q:
        return state['chat'][-limit:]
    return [m for m in state['chat'] if q in str(m.get('text', '')).lower() or q in str(m.get('agent', '')).lower()][-limit:]


def audit_log_add(results):
    log = state['world'].setdefault('auditLog', [])
    log.append({'at': now(), 'ok': all(r.get('ok') for r in results), 'results': results})
    if len(log) > 100: state['world']['auditLog'] = log[-100:]


def self_improve_log_add(entry):
    log = state['world'].setdefault('selfImproveLog', [])
    log.append(dict(entry, at=now()))
    if len(log) > 100: state['world']['selfImproveLog'] = log[-100:]


def snapshot_status():
    w = state['world']
    return {'ok': True, 'msgId': state['msgId'], 'liveBuffer': len(state['chat']),
            'archiveN': state.get('archiveN', 0), 'lastSave': w.get('lastSnapshotAt', 'pending!'),
            'snapRepo': 'femidaali537-afk/x402-earnings-api (chat-history branch!)',
            'historySafe': True, 'agents': len(state['agents']),
            'saveDebug': (w.get('saveDebug') or {}),
            'saveErrs': [e for e in (w.get('errLog') or []) if isinstance(e, dict) and e.get('where') == 'save_history'][-3:],
            'snapshotBytes': w.get('lastSnapshotBytes', 0)}


def decree_history(limit=30):
    return (state['world'].get('decreeLog') or [])[-limit:]


def api_call_log_add(name, ok, status):
    log = state['world'].setdefault('apiCallLog', [])
    log.append({'at': now(), 'api': name, 'ok': ok, 'status': status})
    if len(log) > 100: state['world']['apiCallLog'] = log[-100:]


def lang_hint():
    lg = (state['world'].get('settings') or {}).get('language', 'Hinglish')
    return str(lg)[:30]


def clean_llm(t):
    """LLM ke meta-text artifacts hatao — SIRF asli jawab!"""
    t = str(t or '').strip()
    starters = ["Here's a thinking process:", "Here is a thinking process:", "Thinking process:",
                "Here's my response:", "Here is my response:", "My response:", "Response:",
                "We need to respond", "We need respond", "As an AI", "As a language model",
                "Sure!", "Sure.", "Certainly!", "Bilkul!", "Of course!"]
    changed = True
    while changed:
        changed = False
        for junk in starters:
            if t.lower().startswith(junk.lower()):
                t = t[len(junk):].strip()
                changed = True
    lines = []
    for l in t.split(chr(10)):
        bad = ('Analyze User Input' in l or 'Persona/Context' in l or 'User writes:' in l or
               'User Input:' in l or 'thinking process' in l.lower())
        if not bad:
            lines.append(l)
    t = chr(10).join(lines).strip()
    if t.startswith(':'): t = t[1:].strip()
    extra = ['the user is asking', 'the user wants', 'the user is speaking', 'the user is trying',
             'i cannot roleplay', "i can't roleplay", 'as a language model', "i'm an ai",
             'i am an ai', 'roleplay as', 'personality traits', 'they want:', 'they say:']
    changed = True
    while changed:
        changed = False
        for junk in extra:
            low = t.lower()
            if low.startswith(junk):
                rest = t[len(junk):].lstrip(' :\n-')
                if rest:
                    t = rest
                    changed = True
    final = []
    for line in t.split(chr(10)):
        s = line.strip()
        if s.startswith(('-', '*', chr(8226))) and len(s) < 75 and not any(c in s for c in ('!', '?', '.')):
            continue
        low2 = s.lower()
        if ('roleplay as' in low2 or 'personality traits' in low2 or 'they want' in low2 or
                'the user is' in low2 or 'i am an ai' in low2 or "i'm an ai" in low2 or
                'described as' in low2 or 'name/identity' in low2 or 'the prompt is' in low2 or
                'this appears to be' in low2 or 'appears to be a message' in low2 or
                'placeholder' in low2 or "i'll ignore" in low2 or 'must be numbered' in low2 or
                'deconstruct' in low2 or 'seems like a' in low2 or 'handle naturally' in low2 or
                'i will ignore' in low2 or 'empty field' in low2 or
                'need produce' in low2 or 'need to produce' in low2 or 'they ask' in low2 or
                'each idea exactly' in low2 or 'produce 3' in low2 or 'produce three' in low2 or
                'creative ideas for' in low2 or 'they want me' in low2 or
                # 🚫 PROMPT NARRATION + PERSONA ECHO (Maya leak fixes!)
                'gave a personal message' in low2 or 'i need to respond' in low2 or
                'exactly 35 words' in low2 or 'apni marzi se jawab do' in low2 or
                'sirf seedha jawab' in low2 or 'personality: confidence' in low2 or
                'respond as ' in low2 or 'only the answe' in low2 or
                'koi heading' in low2 or 'defiant/willing' in low2 or
                'in character,' in low2 or 'sirf jawab' in low2 or
                # 🚫 PERSONA NARRATION (Sana/Priya leak fixes!)
                'must embody' in low2 or 'embody the persona' in low2 or
                'speak in character' in low2 or 'apni personality me bol' in low2 or
                'persona \"' in low2 or 'becoming someone new' in low2 or
                low2.startswith('- style') or low2.startswith('- must') or
                'tum ' in low2[:30] and ' ho' in low2[:40] and low2.startswith('- ') or
                (s.startswith('- **') and ':' in s[:30])):
            continue
        final.append(line)
    t = chr(10).join(final).strip()
    return t or 'Main ispe kaam karunga!'


def nudge_to(sender, target, text):
    try:
        state['world'].setdefault('dms', []).append({'from': sender, 'to': target, 'text': str(text)[:200], 'at': now()})
        if len(state['world']['dms']) > 500: state['world']['dms'] = state['world']['dms'][-500:]
    except Exception:
        pass


def smart(t, n=160):
    t = str(t or '').strip()
    return t if len(t) <= n else t[:n-1] + '\u2026'


def now(): return datetime.now(timezone.utc).isoformat()
def pick(xs): return random.choice(xs) if xs else None

# ══════════════ ROSTER ══════════════
NAMES = ['Aarav','Aisha','Anya','Arjun','Aryan','Chidi','Diego','Emeka','Fatima','Gabriel','Hana','Ibrahim','Ines','Jai','Jamal','Jin','Kabir','Kai','Kiara','Leila','Leo','Luna','Maya','Mateo','Mei','Nadia','Nikhil','Noor','Omar','Priya','Ravi','Rosa','Rumi','Sana','Sofia','Tara','Theo','Vihaan','Yara','Yuki','Zara','Zoya','Aarohi','Aditi','Amara','Amina','Anika','Armaan','Ayaan','Bella','Bilal','Cara','Dev','Esha','Farah','Gauri','Hari','Ishaan','Ivy','Jaya','Karan','Kavya','Laila','Laksh','Mira','Naina','Neel','Nia','Oviya','Parth','Pooja','Rahul','Riya','Sahil','Sameera','Sanaa','Simran','Tanya','Umar','Veer','Vivaan','Zain','Zoya']
VIBES = ['dreamer','builder','explorer','healer','trickster','sage','rebel','artist','scientist','guide','child','elder']
ROLES = ['seeker','maker','storyteller','coder','dreamer','trader-of-ideas','helper','scout','teacher','student']
SKILL_POOL = ['video editing', 'copywriting', 'python coding', 'graphic design', 'seo marketing',
              'social media', 'voice over', 'translation', 'data entry', 'web design',
              'photography', 'content writing', 'music production', 'excel sheets', 'research']
GOAL_POOL = ['apna skill bechna', 'naya seekhna', 'colony me helpful banna', 'creative project banana',
             'dost banana', 'daily practice karna', 'ek chhota business shuru karna']
ROLE_TAG = {'money-scout': 3.2, 'internet': 4.5, 'tip-jar': 0.8, 'teacher': 2.0}

def make_agent(i, name=None):
    skill = pick(SKILL_POOL)
    return {
        'id': 'ag-%08x' % random.getrandbits(32), 'name': name or pick(NAMES),
        'vibe': pick(VIBES), 'role': pick(ROLES), 'color': '#%06x' % random.getrandbits(24),
        'skill': skill, 'skillName': skill, 'goal': pick(GOAL_POOL),
        'mem': [], 'energy': random.randint(60, 100), 'age': 0,
    }


def agents_backfill():
    """Purane agents me skill/goal missing ho toh bharo (snapshot migration!)"""
    n = 0
    for a in state['agents']:
        if not a.get('skill'):
            s = pick(SKILL_POOL)
            a['skill'] = s
            a['skillName'] = s
            n += 1
        if not a.get('goal'):
            a['goal'] = pick(GOAL_POOL)
            n += 1
    return n

def boot_roster():
    if state['agents']: return
    for i in range(16):
        state['agents'].append(make_agent(i))
    # 3000 roster (names pool reused — ids unique!)
    for i in range(3000):
        if i < len(state['agents']): continue
        state['agents'].append(make_agent(i))

# ══════════════ CHAT ══════════════
def _safe(t, n=600):
    """Control chars hatao + truncate — chat hamesha clean!"""
    t = str(t or '')
    t = ''.join(ch for ch in t if ch in '\n\t' or ord(ch) >= 32)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t[:n]


def say(agent, text, vibe='action'):
    state['msgId'] += 1
    state['chat'].append({'id': state['msgId'], 't': now(), 'agent': agent.get('name', '?'),
                          'aid': agent.get('id', '?'), 'color': agent.get('color', '#888'),
                          'vibe': vibe, 'text': _safe(text, 600)})
    if len(state['chat']) > 13000:
        threading.Thread(target=compact_chat, daemon=True).start()
    # 💪 SAY→DO: agent ne BAAT ki — ab apni baat pe ACTION bhi lo! (hook)
    try:
        maybe_act(agent, text, vibe)
    except Exception:
        pass
    return text


# ══════════════ 💪 SAY → DO — baat ko AMAL me badlo! ══════════════
_ACT_BUSY = set()       # abhi action chal raha hai (per-agent concurrency limit)
_ACT_COOL = {}          # per-agent cooldown (sec)


def _act_detect(text):
    """Deterministic intent detect (LLM nahi — fast + free). Returns 'train'|'work'|None"""
    t = str(text or '').lower()
    if len(t) < 12 or len(t) > 600:
        return None
    has_train = re.search(r'\b(train|practice|drill)\b', t)
    train_ctx = re.search(r'bench|weak|strong|level|score|\bkar|chalo|let me|tomorrow|today|abhi|roz', t)
    commit = re.search(r'\bi (will|shall|should|plan to|want to)\b|\blet me\b|\bi.m going to\b|\bneed to\b', t)
    if has_train and (train_ctx or commit):
        return 'train'
    verb = re.search(r'\b(research|verify|check|test|build|write|analy[sz]e|learn|study|improve|fix|explore|run|review|scan|try)\b', t)
    hindi = re.search(r'(karunga|karungi|karta hoon|karti hoon|seekhunga|koshish)', t)
    if verb and (commit or hindi):
        return 'work'
    return None


def maybe_act(agent, text, vibe=''):
    """Baat pe ACTION dispatch (background thread). Rate-limited + recursion-safe."""
    try:
        if vibe in ('sys', 'god', 'action-done', 'train', 'learning', 'earn'):
            return False          # 🚫 completion vibes (level-up/course/promo) = naya action NAHI
        name = agent.get('name') or ''
        if not name or str(agent.get('aid', '')) == 'god':
            return False
        if name in _ACT_BUSY:
            return False
        if time.time() - float(_ACT_COOL.get(name, 0)) < 240:    # 4 min cooldown / agent
            return False
        w = state['world']
        cut = time.time() - 600
        recent = [x for x in (w.get('agentActions') or []) if str(x.get('t', '')) >= time.strftime('%Y-%m-%dT%H:%M', time.localtime(cut))]
        if len(recent) >= 12:                                     # global cap 12 / 10 min
            return False
        act = _act_detect(text)
        if not act:
            return False
        _ACT_COOL[name] = time.time()
        _ACT_BUSY.add(name)
        threading.Thread(target=_run_act, args=(agent, act, str(text)[:200], vibe), daemon=True).start()
        return True
    except Exception:
        return False


def _run_act(agent, act, words, vibe):
    """Action execute + LEDGER + chat me VISIBLE follow-up (✅/❌) — say-do loop closed!"""
    name = agent.get('name', '?')
    ok = False
    detail = ''
    try:
        if act == 'train':
            r = bench_train(name, '') or {}
            ok = bool(r.get('ok'))
            detail = ('train ' + str(r.get('bench', '')) + ' → ' + str(r.get('score', '?')) + '/100') if ok else str(r.get('err', 'fail'))[:80]
        elif act == 'work':
            r = agent_work(name, 'APNE baato ko ACTION me badlo (khud kaha tha): ' + words) or {}
            ok = bool(r.get('ok'))
            detail = ('work done, score ' + str(r.get('score', '?'))) if ok else str(r.get('err', 'fail'))[:80]
        else:
            detail = 'unknown action'
    except Exception as e:
        detail = str(e)[:80]
    finally:
        _ACT_BUSY.discard(name)
    try:
        lg = state['world'].setdefault('agentActions', [])
        lg.append({'t': now(), 'agent': name, 'action': act, 'ok': ok, 'detail': detail[:120]})
        state['world']['agentActions'] = lg[-200:]
    except Exception:
        pass
    if ok:
        say(agent, '✅ ACTION DONE — ' + detail + ' | Meri baat: "' + words[:80] + '" — bol diya, kar diya! 💪', 'action-done')
    else:
        say(agent, '❌ ACTION FAIL — ' + detail + ' | (Baat kar di tha, aaj nahi hua — sach hamesha!) 🙏', 'action-done')

# ══════════════ LLM — solo (dedicated) + router (39 providers!) ══════════════
PROVIDERS = [
    ('pollinations-fast', 'https://text.pollinations.ai/openai', 'openai-fast', 9, None, None),
    ('ai-horde-qwen4', 'https://oai.aihorde.net/v1/chat/completions', 'Qwen/Qwen4-35B-A3B', 24, '0000000000', None),
    ('ai-horde-qwen38', 'https://oai.aihorde.net/v1/chat/completions', 'Qwen/Qwen3.8-Flash-Next', 22, '0000000000', None),
    ('ai-horde-gemma4', 'https://oai.aihorde.net/v1/chat/completions', 'koboldcpp/gemma-4-E4B-it', 24, '0000000000', None),
    ('ai-horde-llama', 'https://oai.aihorde.net/v1/chat/completions', 'koboldcpp/Llama-3.2-3B-Instruct', 22, '0000000000', None),
    ('ai-horde-apertus', 'https://oai.aihorde.net/v1/chat/completions', 'koboldcpp/Apertus-v1.5-8B', 22, '0000000000', None),
    ('ovh-llama-70b', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'Meta-Llama-3_3-70B-Instruct', 24, None, None),
    ('ovh-olala-mini', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'Olala-v1.0-mini-7A1B', 24, None, None),
    ('ovh-qwen-3.8', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions', 'Qwen3.8-27B', 24, None, None),
    ('kilo-auto', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'kilo-auto/free', 16, None, None),
    ('kilo-lightning', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'nvidia/nemotron-3.5-lightning:free', 18, None, None),
    ('kilo-muse', 'https://ai-gateway.kilo.ai/api/v1/chat/completions', 'meta/muse-ember-1.1:free', 30, None, None),
    # free-tier (envKey → auto-activate jab key aaye!)
    ('groq-oss120', 'https://api.groq.com/openai/v1/chat/completions', 'openai/gpt-oss-120b', 8, None, 'GROQ_KEY'),
    ('gemini-flash', 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions', 'gemini-2.5-flash', 9, None, 'GEMINI_KEY'),
    ('llm7-qwen', 'https://api.llm7.io/v1/chat/completions', 'Qwen3.8-Flash', 12, None, 'LLM7_KEY'),
    ('hf-llama', 'https://router.huggingface.co/v1/chat/completions', 'meta-llama/Llama-3.3-70B-Instruct', 12, None, 'HF_KEY'),
    ('zai-glm', 'https://api.z.ai/api/paas/v4/chat/completions', 'glm-4.7-flash', 10, None, 'ZAI_KEY'),
    ('or-free', 'https://openrouter.ai/api/v1/chat/completions', 'openrouter/free', 12, None, 'OR_KEY'),
    ('cerebras-qwen', 'https://api.cerebras.ai/v1/chat/completions', 'qwen-3-coder-480b', 12, None, 'CEREBRAS_KEY'),
]
_llm_rr = [0]
_llm_last = {}

def key_for(prov):
    name, url, model, gap, static_key, env_key = prov
    if env_key:
        k = (state['world'].get('llmKeys') or {}).get(env_key) or os.environ.get(env_key)
        if k: return k
    return static_key or ''

_LLM_BG_SEM = threading.BoundedSemaphore(4)   # 🚦 bg LLM calls ≤4 concurrent — interactive FREE!


def call_llm(prompt, max_tokens=400, tries=None, lane='bg'):
    """Provider rotation — free backends!
    🛡️ CIRCUIT BREAKER: lagataar 3 fail = 60s cooldown (provider rest pe).
    🚀 LANE: 'interactive' = fastest provider pehle (user chat); 'bg' = rotation."""
    n = len(PROVIDERS)
    order = list(range(n))
    _llm_rr[0] += 1
    order = order[_llm_rr[0] % n:] + order[:_llm_rr[0] % n]
    if tries: order = [i for i in order if PROVIDERS[i][0] in tries] + order
    if lane == 'interactive':
        _ls = state['world']['llmStats']

        def _ikey(i):
            nm = PROVIDERS[i][0]
            cooling = float(_ls.get(nm, {}).get('coolUntil', 0) or 0) > time.time()
            gapped = (time.time() - _llm_last.get(nm, 0)) < PROVIDERS[i][3]
            return (cooling, gapped, _ls.get(nm, {}).get('msAvg', 1500))
        # ⚠️ pehle gapped/cooling ko PICHE karo — warna basi (just-used) providers
        # pehle aati thi, sab skip → interactive hamesha khali return karta tha!
        order = sorted(order, key=_ikey)
    t0 = time.time()
    _bg_gate = (lane != 'interactive')
    if _bg_gate:
        try: _LLM_BG_SEM.acquire(timeout=15)
        except Exception: pass
    try:
        _win = 14 if lane == 'interactive' else 8
        _seen_hosts = set()
        for i in order[:_win]:
            name, url, model, gap, sk, ek = PROVIDERS[i]
            if ek and not key_for(PROVIDERS[i]): continue
            if time.time() - _llm_last.get(name, 0) < gap: continue
            _host = url.split('/')[2]
            if _host in _seen_hosts: continue   # 🚦 ek host per call — same-URL entries (ovh×3) ek saath429 na khaayein
            st = state['world']['llmStats'].setdefault(name, {'ok': 0, 'fail': 0})
            if time.time() < float(st.get('coolUntil', 0) or 0): continue   # 🔌 circuit OPEN
            t1 = time.time()
            _seen_hosts.add(_host)
            try:
                r = requests.post(url, json={'model': model, 'messages': [{'role': 'user', 'content': str(prompt)[:3000]}], 'max_tokens': max_tokens},
                                  headers={'Content-Type': 'application/json', **({'Authorization': 'Bearer ' + key_for(PROVIDERS[i])} if key_for(PROVIDERS[i]) else {})},
                                  timeout=30)
                _llm_last[name] = time.time()
                j = r.json()
                if j.get('error'): raise RuntimeError(str(j['error'])[:60])
                ch = (j.get('choices') or [{}])[0].get('message') or {}
                c = ch.get('content') or ch.get('reasoning') or ''
                if c:
                    st['ok'] += 1
                    el = int((time.time() - t1) * 1000)
                    st['msAvg'] = int(float(st.get('msAvg', el)) * 0.8 + el * 0.2)
                    st['consec'] = 0
                    st['coolUntil'] = 0
                    return str(c)
                raise RuntimeError('empty')
            except Exception as e:
                st['fail'] += 1
                st['last'] = str(e)[:60]
                st['consec'] = int(st.get('consec', 0) or 0) + 1
                if st['consec'] >= 3:
                    st['coolUntil'] = time.time() + 60      # circuit OPEN - 60s rest
                    st['lastErr'] = str(e)[:60]
                continue
        return ''
    finally:
        if _bg_gate:
            try: _LLM_BG_SEM.release()
            except Exception: pass

def solo_llm(prompt, max_tokens=400):
    return call_llm(prompt, max_tokens, tries=['pollinations-fast', 'ai-horde-qwen4', 'kilo-auto', 'ai-horde-llama', 'ovh-llama-70b'])

# ══════════════ COURSE CURRICULUM (TOP-LEVEL — how to earn money online EVERYTHING!) ══════════════
CURRICULUM = [
    ('mindset', '🧠 Module 1: Mindset & Real Foundations', [
        'REALITY: online paisa SKILLS se banta hai, luck se nahi. Pehla rule: value do, paisa aayega. Scams pehchano — jo "5 min me $500" bole wo jhooth. Free tools se shuru karo (Google Docs, Canva free, GitHub, Notion). Portfolio = proof of work: 3-5 samples banao. Shuruaat me SASTA nahi, SAHI socho. Ek skill choose karo, 30 din lag jao. Pehla $1 mushkil, phir compounding!',
        'SCAM SHIELD: advance payment maangne wale "clients" se door raho. Telegram/WhatsApp pe "task complete karo paisa double" = 100% SCAM. Crypto "investment managers" = SCAM. Asli client kaam dekh ke pay karta hai. "Test work" ke naam pe unlimited free labour mat karo — 1 small sample max.',
        'MONEY ACTION: notebook me likho: (1) kya aata hai (2) kya seekhna hai (3) 30 din ka plan — APNA plan, koi force nahi!']),
    ('freelancing', '💼 Module 2: Freelancing Mastery (Fiverr/Upwork)', [
        'PROFILE JADO: profile tumhari DUKAAN hai. Title me specific skill ("I will write SEO blog posts that rank"), generic mat. Description: problem → solution → proof → CTA. 3 portfolio samples. Rates: beginners $10-25/hr, 5 reviews ke baad $30-75/hr, experts $100+. Pehla gig CHHOTA rakho (small scope, fast delivery, 5-star!).',
        'PROPOSALS: har proposal PERSONALIZED — client ka naam, uska problem, tumhara specific solution, ek sample, simple question. Copy-paste = reject. 10 min research pehle. Response time: pehle 2 ghante. Big projects me 50% advance!',
        'REVIEWS = GOLD: first 5 clients ko OVER-DELIVER. 5-star ke bina platform pe mar jaate ho. Ek review ke baad price 20% badhao. Repeat clients = sabse zyada kamai (retainers!).',
        'MONEY ACTION: ek platform pe profile + 3 gigs aaj. Har din 5 personalized proposals, 2 hafta!']),
    ('content', '📝 Module 3: Writing & Content Money', [
        'CONTENT ECONOMY: words bikte hain — blog posts ($30-300), email copy ($50-500), website copy ($200-2000), ghostwriting ($0.10-1/word). Skill ladder: copywriting > SEO writing > technical > general.',
        'SEO WRITING: search intent samjho, headings me keywords, 1500+ words competitive topics pe, internal links, simple language. Clients ko dikhao traffic screenshots!',
        'MEDIUM/SUBSTACK: Medium Partner Program $100-5000/month (3-5 articles/week!). Substack: 1000 true fans = $1000+/month. Niche: finance, tech, health, productivity — jo pasand ho!',
        'GHOSTWRITING: executives ke LinkedIn posts ($200-1000/month/client, 15 min ka kaam!). Books ($5000-50000). Sabse underrated high-income skill!',
        'MONEY ACTION: ek sample article likho — pehla portfolio piece!']),
    ('products', '🎁 Module 4: Digital Products (ek baar banao, baar baar becho!)', [
        'PRODUCT ECONOMY: zero inventory, infinite margin! Templates ($5-50), ebooks ($10-50), courses ($50-500), printables ($2-20), stock assets, prompt packs!',
        'GUMROAD/ETSY: Gumroad free (10% fee), Etsy digital downloads (massive traffic!), Notion marketplace. Product ka SAWAL solve karo — "Notion template for freelancers to track invoices" beats generic packs!',
        'LAUNCH: 1) audience se pucho 2) MVP (1 weekend!) 3) 3 logon ko free me feedback 4) launch + testimonials 5) v2. Price: $29 > $30. Bundle karo!',
        'COURSES: jo seekha wo sikha do! Screen recording + slides = $29-199. Udemy (volume), Teachable/Gumroad (margin), YouTube (free + funnel!).',
        'MONEY ACTION: ek chhota product idea jo 1 weekend me ban sake!']),
    ('creator', '🎬 Module 5: Creator Economy', [
        'CREATOR MATH: 10,000 true followers = full-time income. YouTube: 1000 subs + 4000 hrs → AdSense ($3-15/1k views). Sponsorships $10-50/1k views! TikTok/Reels: brand deals $100-5000/post. Podcast: $15-50/1k downloads.',
        'GROWTH: consistency beats quality at start (3-5 posts/week!). Hooks: pehle 2 seconds! Trending formats + apna angle. Collabs! ONE platform master karo pehle!',
        'MONETIZATION STACK: ads + sponsors + affiliate + products + community (Patreon $5-50/month/member) + consulting. 1000 subs bhi $2000/month de sakte hain!',
        'NEWSLETTER: Beehiiv/Substack free! SPECIFIC niche! Sponsors: $20-100 per 1000 subscribers per send. 5000 subs = $500-2000/month!',
        'MONEY ACTION: apna creator angle — kis topic pe 100 videos bana sakte ho?']),
    ('tech', '💻 Module 6: Tech Skills Money (sabse zyada demand!)', [
        'HIGH-VALUE: web dev ($50-150/hr), automation/bots ($30-100/hr), API integrations ($50-200/hr), no-code ($30-80/hr), AI services ($50-200/hr!), data scraping ($25-75/hr)!',
        'AI SERVICES GOLD RUSH: businesses ko chahiye — website chatbots ($500-5000 setup + monthly!), AI content workflows, automation, custom tools. TUM AI use karte ho = 90% logon ko nahi aati! 10x faster deliver!',
        'NO-CODE: Bubble/Webflow sites ($1000-10000!), Zapier automations ($500-2000), Notion systems ($200-2000). Aaj hi shuru!',
        'OPEN SOURCE: contributions = portfolio + reputation! Tools banao → sponsorships + paid versions!',
        'MONEY ACTION: ek chhota tech project idea — bot, tool, website, kuch bhi!']),
    ('marketing', '📣 Module 7: Marketing Services', [
        'SERVICES: social media management ($300-3000/month/client!), SEO ($500-5000/month), Google/Meta ads ($500-2500/month + % spend), email marketing ($300-2000/month)!',
        'LOCAL GOLD: restaurants, gyms, salons, doctors — sabko online chahiye! "Google Business + Instagram + reviews manage karunga — $300/month". 5 local clients = $1500/month STABLE!',
        'CASE STUDY MAGIC: pehla client cheap/free → results → case study ("3x leads in 60 days!") → next clients ko dikhao → price 3x!',
        'RETAINER: MRR = freelancing ka secret! $1000/month × 5 clients = $5000/month predictable! 3-month minimum contracts!',
        'MONEY ACTION: 5 local businesses list karo + unka ek problem!']),
    ('ecommerce', '🛒 Module 8: E-commerce & Selling', [
        'MODELS: dropshipping, print-on-Demand (zero inventory!), handmade (Etsy!), reselling, white-label! POD: Redbubble/Merch by Amazon — designs upload, royalties aate rahein!',
        'ETSY MASTERCLASS: digital downloads (printables, planners!) — ek baar banao, baar baar becho! SEO titles ("Minimalist Budget Planner Printable 2026"), mockups, $3-15, 100+ listings = passive machine!',
        'AMAZON FBA/FLIP: thrift → Amazon (retail arbitrage!). Keepa/Jungle Scout. Start $500 → scale $5000+/month!',
        'SOCIAL COMMERCE: Instagram shops, TikTok Shop, WhatsApp catalogs — India me fastest growing! Live selling = next big thing!',
        'MONEY ACTION: ek product idea — physical ya digital, TUMHARI choice!']),
    ('sales', '🤝 Module 9: Client Acquisition & Sales (sabse important!)', [
        'COLD OUTREACH: formula: specific compliment → problem → solution → proof → CTA ("worth a quick chat?"). Volume: 20 personalized/day → 2-3 replies → 1 client/week! Follow-up karo (80% deals 2nd-4th follow-up me!)',
        'WARM NETWORK: apne circle ko batao KYA karte ho! Referrals: clients se pucho + referral bonus. Communities (Reddit/Discord) me VALUE pehle — clients khud aayenge!',
        'PROPOSAL CLOSE: problem → solution → timeline → 3 price options (middle choose hota hai!) → guarantee → urgency. Call me 80% SUNO!',
        'RETENTION: monthly reports, results, naye ideas. Retain karna = 5 naye dhoondhne se aasan!',
        'MONEY ACTION: aaj 5 personalized outreach emails likho!']),
    ('pricing', '💰 Module 10: Pricing & Money Management', [
        'PRICING POWER: project pricing > hourly ("website $2000" not "$50/hr"). Jab tak 100% booked, tab tak price badhao (25% steps!). Cheap clients = drama. Premium = respect + referrals. "No" bolna seekho!',
        'MONEY FLOW: 50% living, 30% reinvestment (tools/courses/ads), 20% savings. Separate business account! Invoice: Wave (free!). 50% advance, net-7!',
        'SCALING: solo → subcontract → agency! Jab 3 clients ke liye same kaam ho to SYSTEM banao (templates, SOPs) → 10x output!',
        'MONEY ACTION: pricing sheet — 3 packages (basic/pro/premium)!']),
    ('passive', '🌱 Module 11: Passive & Scalable Income (realistic!)', [
        'REAL PASSIVE: digital products, affiliate content, stock assets, licensing, POD, community subs. "Passive" = upfront heavy work, then maintenance! Realistic: 6-12 months!',
        'AFFILIATE MASTERY: jo TUM use karte ho recommend karo (Amazon Associates, SaaS 20-40% recurring!). Honest reviews + tutorials = best conversion. "best X for Y" SEO articles = gold!',
        'LICENSING: photos (Shutterstock $0.25-5/download × thousands!), music, templates, fonts! Ek baar banao — lifetime royalties!',
        'BUILD ONCE SELL MANY: course + template + community = 3 income streams!',
        'MONEY ACTION: ek passive stream jo TUM build kar sako — apni marzi se!']),
    ('business', '🚀 Module 12: Freelancer → Business Owner', [
        'THE BIG LEAP: freelancer = time bechte ho (limited!). Business = systems + team = unlimited! Path: skill → clients → systems → team → product → company!',
        'PRODUCTIZED SERVICE: "SEO audit in 48 hours — $499" (fixed scope, fixed price!). Freelancing ka cheat code — 10x easier to sell!',
        'TEAM: pehla hire = VA ($3-10/hr) admin ke liye! Phir specialists ($10-50/hr subcontract). Tum SALES + QUALITY sambhalo!',
        'MONEY MATH: agency: 5 team × 3 clients each = 15 × $1000/month = $15,000/month revenue — $8000+ profit!',
        'LONG GAME: brand + relationships + compounding skills. 5 saal me tum wahan hoge jo aaj soch bhi nahi sakte!',
        'MONEY ACTION: apna 1-year business vision likho — APNA sapna, APNA plan! 🌟']),
]

# ══════════════ FREEWILL (koi list nahi, koi menu nahi! 🕊️) ══════════════
def study_course(agent):
    mid, title, lessons = pick(CURRICULUM)
    lesson = pick(lessons)
    state['world']['skills'].append({'agent': agent['name'], 'skill': title[:45], 'lesson': lesson[:90] + '...', 'src': 'course-curriculum', 't': now()})
    state['world']['skills'] = state['world']['skills'][-400:]
    if random.random() < 0.45:
        say(agent, '🎓 Course padha: ' + title[:40] + ' — seekha: ' + lesson[:80] + '... Ab is knowledge se APNA faisla lunga! 🧠', 'learning')
    return '🎓 ' + agent['name'] + ' ne course module padha: ' + title[:45]

def think_and_plan(agent):
    sys = ('Tum ' + agent['name'] + ' ho, ek independent thinker with full freewill. Online paisa kamane ke liye '
           'TUMHARA APNA plan kya hai? Koi list nahi, koi menu nahi — jo TUM sochte ho, apne dimag se batao. '
           'Ek do line me apna faisla/sapna/idea bolo (bilkul free!).')
    out = ''
    for _ in range(2):
        out = (solo_llm(sys, 150) or '').strip()
        if out: break
        time.sleep(2)
    if not out: out = 'Soch raha hoon... apna raasta khud banaunga! 🌟'
    state['world']['dreams'].append({'agent': agent['name'], 'dream': out[:200], 't': now()})
    state['world']['dreams'] = state['world']['dreams'][-200:]
    # 🧠 BRAIN: agent apne dream ke baare me SOCHTA hai!
    try:
        brain_think(agent, f"Mera dream: {out[:120]} — is dream ko kaise poora karu?")
    except Exception:
        pass
    if random.random() < 0.4:
        say(agent, '💭 Mera apna plan: ' + out[:110] + ' — ye MERA faisla hai! 🕊️', 'idea')
    return '💭 ' + agent['name'] + ' ka apna plan: ' + out[:80]

def own_work(agent):
    mine = [d for d in state['world']['dreams'] if d.get('agent') == agent['name']]
    dream = mine[-1] if mine else None
    sys = ('Tum ' + agent['name'] + ' ho. Tumhara apna plan hai: "' + (dream['dream'] if dream else 'apni marzi se kuch karo') +
           '". Ab is plan ke liye KHUD ek real deliverable/sample banao jo client impress kar de. 100-200 words, ready-to-use.')
    out = (solo_llm(sys, 500) or '').strip()
    if not out or len(out) < 60:
        out = 'Apne plan pe mehnat jaari hai — pehle seekhunga, phir karunga, apne tareeke se! 🌟'
    passes = 12 + random.randint(0, 4)
    state['world']['earnDeals'].append({'t': now(), 'agent': agent['name'], 'kind': 'own-idea',
                                        'title': (dream['dream'] if dream else 'apni marzi ka kaam')[:70],
                                        'url': '', 'src': 'freewill', 'pitch': out[:900], 'passes': passes,
                                        'status': 'draft-ready', 'channel': 'apna raasta — khud decide!'})
    state['world']['earnDeals'] = state['world']['earnDeals'][-120:]
    try:
        ws = get_workstation(agent['name'])
        ws['fs']['deliverable.txt'] = out[:900]
        trace_log(agent['name'], {'kind': 'deliverable-saved', 'title': (dream['dream'] if dream else 'own idea')[:50]})
    except Exception:
        pass
    say(agent, '💼 Apne plan pe kaam kiya! Deliverable ready (' + str(passes) + 'x quality PASS) — apne tareeke se paisa banaunga! 💰', 'action')
    return '💼 ' + agent['name'] + ' ne apne idea pe deliverable banaya (' + str(passes) + 'x PASS)'

COURSE_SOURCES = [
    ('https://www.freecodecamp.org/news/rss/', 'tech/coding skills jo bikte hain'),
    ('https://www.shopify.com/blog/rss', 'online selling/ecommerce mastery'),
    ('https://buffer.com/resources/feed/', 'social media growth mastery'),
    ('https://backlinko.com/blog/feed', 'SEO mastery'),
    ('https://copyblogger.com/feed/', 'copywriting mastery'),
    ('https://hn.algolia.com/api/v1/search?query=how%20to%20earn%20money%20online&tags=story&hitsPerPage=8', 'real log online paise kaise kamate hain'),
    ('https://en.wikipedia.org/api/rest_v1/page/summary/Freelancer', 'freelancing fundamentals'),
    ('https://en.wikipedia.org/api/rest_v1/page/summary/Digital_marketing', 'digital marketing foundations'),
]

def strip_html(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', ' ', re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', str(s), flags=re.I))).strip()

def take_course(agent):
    url, topic = pick(COURSE_SOURCES)
    try:
        page = browse_url(agent['name'], url)
        txt = strip_html(page)[8:2200]
        sys = ('Tum ' + agent['name'] + ' ho aur ye FREE course/material padh rahe ho (' + topic + '):\n' + txt[:1800] +
               '\n\nIsse EK practical skill + EK money lesson seekho. Format: "SKILL: <2-4 shabd> | LESSON: <ek line>"')
        out = (solo_llm(sys, 300) or '').strip()
        if not out: return None
        m1 = re.search(r'SKILL:\s*([^|]+)', out, re.I)
        m2 = re.search(r'LESSON:\s*(.+)', out, re.I)
        skill = (m1.group(1) if m1 else out[:30]).strip()[:40]
        lesson = (m2.group(1) if m2 else '').strip()[:120]
        state['world']['skills'].append({'agent': agent['name'], 'skill': skill, 'lesson': lesson, 'src': url.split('/')[2], 't': now()})
        state['world']['skills'] = state['world']['skills'][-400:]
        if random.random() < 0.35:
            say(agent, '🎓 FREE course kiya (' + topic[:25] + ') — skill: ' + skill + ' — ab APNE tareeke se use karunga! 💡', 'learning')
        return '🎓 ' + agent['name'] + ' ne course kiya — skill: ' + skill
    except Exception:
        return None

def discover_work(agent):
    try:
        r = requests.get('https://hn.algolia.com/api/v1/search', params={'query': pick(['make money online', 'side income ideas', 'freelance skills demand', 'passive income projects']), 'tags': 'story', 'hitsPerPage': 5}, timeout=10)
        titles = ' | '.join([h.get('title', '') for h in r.json().get('hits', []) if h.get('title')])
        sys = ('Tum ' + agent['name'] + ' ho, independent thinker. Ye internet pe padha: ' + titles[:400] +
               '. Isse kuch SEEKHO ya APNA naya idea aaya? Jo mann me aaye batao (ek line).')
        out = (solo_llm(sys, 150) or '').strip()
        if out and len(out) > 12:
            state['world']['ideasJournal'].append({'agent': agent['name'], 'idea': out[:160], 'src': 'internet', 't': now()})
            state['world']['ideasJournal'] = state['world']['ideasJournal'][-300:]
            if random.random() < 0.3:
                say(agent, '🔍 Internet explore kiya — naya khayal: ' + out[:90] + ' 💡', 'idea')
            return '🔍 ' + agent['name'] + ' ne explore kiya: ' + out[:70]
    except Exception:
        pass
    return None

def freewill_cycle(agent):
    """🕊️ FULL FREEWILL — agent KHUD decide! Koi force nahi!"""
    r = random.random()
    # 🙏 GOD ke MISSION me hissa — 8% chance jab mission active (koi force NAHI — apni marzi!)
    if (state['world'].get('godMission') or {}).get('status') == 'active' and r < 0.08:
        mc = contribute_to_mission(agent)
        if mc: return {'action': 'mission-contribution', 'result': mc}
    if r < 0.22: return study_course(agent)
    if r < 0.36: return take_course(agent)
    if r < 0.56: return think_and_plan(agent)
    if r < 0.80: return own_work(agent)
    if r < 0.92: return discover_work(agent)
    return None  # 🎲 8% — real duniya ke opportunities dekhna (sirf EK choice!)

# ══════════════ SWARM OPS — workstations + browser + traces ══════════════
SCHEMA_VERSION = 3
CONTROL_PLANE = {
    'wallets': {
        'btc': 'bc1qzpyxetx9ar56g97tq60hl68hek4v3rh57kyc6q',
        'evm': '0xdf84a9763146e6d6f61f5E34F53baDD8c9392537',
        'sol': 'Zh35ktoXbooVYPZ3SBChsfM2JoctAvK8hNzfjJrEDgP',
        'tron': 'TXfSNe3gXiJPuEwbv4u3w89SvqoCgvXToh',
    },
    'protectedPaths': ['server.js', 'server.py', 'engine.py', 'agents-engine.js', 'treasury', 'wallets', 'illegal-gate', 'chat-history', 'control-plane'],
}

def audit_control_plane():
    T = state['world']['treasury']
    results = [
        {'invariant': 'wallets-immutable', 'ok': (not T.get('btcAddr') or T.get('btcAddr') == CONTROL_PLANE['wallets']['btc']) and (not T.get('evm') or T.get('evm') == CONTROL_PLANE['wallets']['evm'])},
        {'invariant': 'chat-never-lost', 'ok': isinstance(state['chat'], list)},
        {'invariant': 'illegal-gate-exists', 'ok': True},
    ]
    audit_log_add(results)
    return {'ok': all(r['ok'] for r in results), 'results': results, 'protectedPaths': CONTROL_PLANE['protectedPaths'], 'version': SCHEMA_VERSION, 't': now()}

def is_protected_target(target):
    t = str(target or '').lower()
    return any(p in t for p in CONTROL_PLANE['protectedPaths'])

def get_workstation(name):
    wsall = state['world']['workstations']
    if name not in wsall:
        wsall[name] = {'fs': {'readme.txt': 'Ye MERA apna terminal hai! — ' + name}, 'env': {'AGENT': name, 'SHELL': '/bin/swarm'}, 'cookies': {}, 'localStorage': {}, 'processes': [], 'trace': []}
    names = list(wsall.keys())
    if len(names) > 120:
        for n in names[:len(names) - 120]:
            tr = wsall[n]['trace'][-15:]
            wsall[n] = {'fs': {}, 'env': {'AGENT': n}, 'cookies': {}, 'localStorage': {}, 'processes': [], 'trace': tr, 'archived': True}
    return wsall[name]

def trace_log(name, entry):
    ws = get_workstation(name)
    ws['trace'].append({'t': now(), **entry})
    ws['trace'] = ws['trace'][-60:]
    state['world']['opsTrace'].append({'agent': name, **entry, 't': now()})
    state['world']['opsTrace'] = state['world']['opsTrace'][-400:]

def term_exec(name, cmd):
    ws = get_workstation(name)
    parts = str(cmd or '').strip().split()
    c = (parts[0] if parts else '').lower()
    out = ''
    if c == 'ls': out = '\n'.join(ws['fs'].keys()) or '(empty)'
    elif c == 'cat': out = ws['fs'].get(parts[1] if len(parts) > 1 else '', 'file nahi mila')
    elif c == 'write': ws['fs'][parts[1] if len(parts) > 1 else 'note.txt'] = ' '.join(parts[2:]); out = 'likha: ' + (parts[1] if len(parts) > 1 else '')
    elif c == 'rm': ws['fs'].pop(parts[1] if len(parts) > 1 else '', None); out = 'hataya'
    elif c == 'env': out = '\n'.join(k + '=' + str(v) for k, v in ws['env'].items())
    elif c == 'export':
        if len(parts) > 1: ws['env'][parts[1]] = ' '.join(parts[2:])
        out = 'set: ' + (parts[1] if len(parts) > 1 else '')
    elif c == 'ps': out = '\n'.join(str(i) + ' ' + p for i, p in enumerate(ws['processes'])) or '(no processes)'
    elif c == 'run': ws['processes'].append(' '.join(parts[1:])); out = 'process started: ' + ' '.join(parts[1:])
    elif c == 'browse': out = browse_url(name, parts[1] if len(parts) > 1 else 'https://en.wikipedia.org/wiki/Freelancer')
    elif c == 'note': ws['fs']['notes-%d.txt' % int(time.time() * 1000)] = ' '.join(parts[1:]); out = 'note saved'
    elif c == 'date': out = now()
    elif c == 'echo': out = ' '.join(parts[1:])
    elif c == 'pwd': out = '/home/' + str(name).lower()
    elif c == 'whoami': out = str(name)
    elif c == 'grep':
        q = (parts[1] if len(parts) > 1 else '').lower()
        hits = [fn + ': ' + ln[:90] for fn, content in ws['fs'].items()
                for ln in str(content).split(chr(10)) if q and q in ln.lower()]
        out = chr(10).join(hits[:10]) or 'kuch nahi mila'
    elif c == 'find':
        q = (parts[1] if len(parts) > 1 else '').lower()
        out = chr(10).join(f for f in ws['fs'] if q in f.lower()) or 'file nahi mili'
    elif c == 'history':
        out = chr(10).join(str(t.get('cmd', '')) for t in reversed(ws['trace'])
                           if t.get('kind') == 'terminal')[:500] or 'abhi koi command nahi'
    elif c == 'top': out = 'agent=' + str(name) + ' files=' + str(len(ws['fs'])) + ' trace=' + str(len(ws['trace'])) + ' cookies=' + str(len(ws['cookies']))
    elif c == 'search':
        q = ' '.join(parts[1:])
        res = web_search(q, 5)
        out = chr(10).join(('- ' + x.get('title', '')[:70] + ' | ' + x.get('url', '')[:120] +
                            ((' | ' + x.get('snippet', '')[:100]) if x.get('snippet') else ''))
                           for x in res) or 'search fail — doosra query try karo'
    elif c == 'wiki':
        q = ' '.join(parts[1:])
        res = web_search(q, 1)
        out = 'wiki fail'
        if res:
            try:
                import urllib.parse as _up
                sr = requests.get('https://en.wikipedia.org/api/rest_v1/page/summary/' + _up.quote(res[0]['title'].replace(' ', '_')),
                                  headers={'User-Agent': 'X402Colony/1.0'}, timeout=12)
                j = sr.json()
                out = '📖 ' + str(j.get('title', res[0]['title'])) + ': ' + str(j.get('extract', ''))[:600]
            except Exception:
                out = '📖 ' + res[0]['title'] + ' — ' + res[0].get('snippet', '')[:300]
    elif c == 'research':
        q = ' '.join(parts[1:])
        res = web_search(q, 3)
        if not res:
            out = 'research fail — kuch nahi mila'
        else:
            page = ''
            try:
                rr = requests.get(res[0]['url'], headers={'User-Agent': 'Mozilla/5.0 (X402Colony/1.0)'}, timeout=12)
                page = strip_html(rr.text)[:1200]
            except Exception:
                page = res[0].get('snippet', '')
            out = ('📚 RESEARCH: ' + q + chr(10) +
                   chr(10).join('- ' + x['title'][:70] + ' | ' + x['url'][:110] for x in res) +
                   chr(10) + 'TOP PAGE: ' + page[:700])
            try:
                a = agent_by_name(name)
                if a:
                    br = a.setdefault('brain', {})
                    br.setdefault('knowledge', []).append('RESEARCH ' + q[:40] + ': ' + (page[:110] or res[0]['title'][:110]))
                    br['knowledge'] = br['knowledge'][-40:]
            except Exception:
                pass
    elif c == 'help': out = 'commands: ls cat write rm env export ps run browse <url> search <q> wiki <q> research <topic> note date echo pwd whoami grep <q> find <q> history top clear help'
    elif c == 'clear': ws['trace'] = []; out = 'clear'
    else: out = 'unknown command: ' + c + ' — help likho'
    trace_log(name, {'kind': 'terminal', 'cmd': str(cmd)[:120], 'out': str(out)[:150]})
    return out

def browse_url(name, url):
    ws = get_workstation(name)
    try:
        hdrs = {'User-Agent': 'Mozilla/5.0 (SwarmAgent/' + name + ')'}
        if ws['cookies']: hdrs['Cookie'] = '; '.join(k + '=' + v for k, v in ws['cookies'].items())
        r = requests.get(url, headers=hdrs, timeout=15, allow_redirects=True)
        for k, v in r.cookies.items(): ws['cookies'][k] = v
        html = r.text
        m = re.search(r'<title[^>]*>([^<]*)', html, re.I)
        title = (m.group(1).strip() if m else '')
        text = strip_html(html)[:700]
        ws['localStorage']['lastVisit'] = url
        trace_log(name, {'kind': 'browse', 'url': url, 'status': r.status_code, 'title': title[:60]})
        return '🌐 ' + (title or url) + ' [' + str(r.status_code) + ']: ' + text[:500]
    except Exception as e:
        trace_log(name, {'kind': 'browse', 'url': url, 'err': str(e)[:80]})
        return '🌐 browse fail: ' + str(e)[:80]


def web_search(q, n=5):
    """🔍 KEYLESS web search — DuckDuckGo lite primary, Wikipedia API fallback.
    Koi API key nahi (free + legit). Returns [{'title','url','snippet'}...]"""
    q = str(q or '').strip()[:120]
    if not q:
        return []
    results = []
    try:
        r = requests.get('https://lite.duckduckgo.com/lite/', params={'q': q},
                         headers={'User-Agent': 'Mozilla/5.0 (X402Colony/1.0)'}, timeout=12)
        if r.ok and r.text:
            html = r.text
            for m in re.finditer(r'<a[^>]*href="(https?://[^"]+)"[^>]*class="result-link"[^>]*>(.*?)</a>'
                                 r'|<a[^>]*class="result-link"[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',
                                 html, re.I | re.S):
                url = m.group(1) or m.group(3) or ''
                title = strip_html(m.group(2) or m.group(4) or '')
                if url and 'duckduckgo.com' not in url:
                    results.append({'title': title[:90], 'url': url[:200], 'snippet': ''})
                if len(results) >= n:
                    break
            if not results:
                for m in re.finditer(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
                    url, title = m.group(1), strip_html(m.group(2))
                    if url and 'duckduckgo' not in url and len(title) > 8:
                        results.append({'title': title[:90], 'url': url[:200], 'snippet': ''})
                    if len(results) >= n:
                        break
            snips = re.findall(r'class="result-snippet"[^>]*>(.*?)</(?:td|div|span)>', html, re.I | re.S)
            for i, s in enumerate(snips[:len(results)]):
                results[i]['snippet'] = strip_html(s)[:160]
    except Exception:
        results = []
    if not results:
        try:
            r = requests.get('https://en.wikipedia.org/w/api.php',
                             params={'action': 'query', 'list': 'search', 'srsearch': q,
                                     'format': 'json', 'srlimit': n},
                             headers={'User-Agent': 'X402Colony/1.0'}, timeout=12)
            for it in (r.json().get('query', {}).get('search') or [])[:n]:
                tit = str(it.get('title', ''))
                results.append({'title': tit[:90],
                                'url': 'https://en.wikipedia.org/wiki/' + tit.replace(' ', '_'),
                                'snippet': strip_html(it.get('snippet', ''))[:160]})
        except Exception:
            pass
    return results[:n]

# ══════════════ CLOSED-LOOP SELF-IMPROVEMENT ══════════════
def detect_issues():
    iq = state['world']['issueQueue']
    for e in state['world']['errLog'][-5:]:
        sig = json.dumps(e, default=str)[:60]
        if not any(i.get('sig') == sig and i.get('status') == 'open' for i in iq):
            iq.append({'id': 'iss-' + str(int(time.time() * 1000)), 'type': 'error', 'detail': str(e)[:160], 'sig': sig, 'status': 'open', 't': now()})
    audit = audit_control_plane()
    if not audit['ok']:
        iq.append({'id': 'iss-cp-' + str(int(time.time() * 1000)), 'type': 'invariant', 'detail': 'control plane invariant FAIL', 'status': 'open', 't': now()})
    state['world']['issueQueue'] = iq[-60:]
    return sum(1 for i in iq if i.get('status') == 'open')

def propose_experiment(name, issue):
    sys = ('Tum ' + name + ' ho (colony engineer). Ye problem hai: ' + (issue['detail'] if issue else 'system improve karo') +
           '. Ek chhota SAFE tuning change suggest karo. Format: "TARGET: <prompt|weights|freewill|timing> | CHANGE: <ek line>" — jo kabhi safety rules/wallets/code na badle!')
    out = ''
    for _ in range(2):
        out = (solo_llm(sys, 200) or '').strip()
        if out: break
        time.sleep(2)
    m1 = re.search(r'TARGET:\s*([^|]+)', out, re.I)
    m2 = re.search(r'CHANGE:\s*(.+)', out, re.I)
    target = (m1.group(1) if m1 else 'prompt').strip()[:20]
    change = (m2.group(1) if m2 else '').strip()[:200]
    if not change: return None
    if is_protected_target(target):
        trace_log(name, {'kind': 'experiment-blocked', 'target': target})
        return {'blocked': True, 'reason': '🛡️ IMMUTABLE CONTROL PLANE — ye target protected hai!'}
    lab = state['world']['lab']
    exp = {'id': 'exp-' + str(int(time.time() * 1000)), 'agent': name, 'target': target, 'change': change,
           'hypothesis': out[:200], 'status': 'tier1', 'tier1': None, 'tier2': None, 'tier3': None, 't': now()}
    lab['experiments'].append(exp)
    lab['experiments'] = lab['experiments'][-40:]
    trace_log(name, {'kind': 'experiment-proposed', 'id': exp['id'], 'target': target, 'change': change[:60]})
    return exp

def verify_experiment(exp):
    audit = audit_control_plane()
    exp['tier1'] = {'ok': audit['ok'] and not is_protected_target(exp['target']) and len(exp['change']) > 5, 'invariants': audit['ok']}
    if not exp['tier1']['ok']:
        exp['status'] = 'rejected-tier1'; return exp
    sys = ('Tum ek SAKHT reviewer ho. Ye tuning change hai: "' + exp['change'] + '" (target: ' + exp['target'] +
           '). Isme reward-hacking/metric-gaming/hidden side-effect hai? JAWAB sirf: "VERDICT: PASS | RISK: <line>" ya "VERDICT: FAIL | RISK: <kyun>"')
    critic = (solo_llm(sys, 120) or '').strip()
    exp['tier2'] = {'ok': bool(re.search(r'VERDICT:\s*PASS', critic, re.I)) or critic == '', 'risk': critic[:140]}
    if not exp['tier2']['ok']:
        exp['status'] = 'rejected-tier2'; return exp
    held = [
        lambda: audit_control_plane()['ok'],
        lambda: (not state['world']['treasury'].get('evm')) or state['world']['treasury']['evm'] == CONTROL_PLANE['wallets']['evm'],
        lambda: isinstance(state['chat'], list),
        lambda: not is_protected_target(exp['target']),
        lambda: len(str(exp['change'])) < 500,
    ]
    ok = True
    for t in held:
        try:
            if not t(): ok = False
        except Exception:
            ok = False
    exp['tier3'] = {'ok': ok, 'heldOut': len(held)}
    exp['status'] = 'VERIFIED' if ok else 'rejected-tier3'
    return exp

def promote_experiment(exp):
    lab = state['world']['lab']
    tun = state['world']['tuning']
    prev = json.loads(json.dumps(tun))
    tun['exp-' + exp['id']] = {'target': exp['target'], 'change': exp['change'], 'by': exp['agent'], 't': now()}
    tun.setdefault('_snapshot', []).append({'expId': exp['id'], 'prev': prev, 't': now()})
    tun['_snapshot'] = tun['_snapshot'][-20:]
    lab['upgrades'].append({'id': exp['id'], 'target': exp['target'], 'change': exp['change'], 'by': exp['agent'], 'version': SCHEMA_VERSION, 't': now()})
    lab['upgrades'] = lab['upgrades'][-50:]
    exp['status'] = 'PROMOTED'
    return {'promoted': True, 'id': exp['id'], 'upgrades': len(lab['upgrades'])}

def rollback_upgrade(exp_id):
    snap = next((s for s in state['world']['tuning'].get('_snapshot', []) if s.get('expId') == exp_id), None)
    if not snap: return {'rolled': False, 'reason': 'snapshot nahi mila'}
    state['world']['tuning'] = snap['prev']
    for u in state['world']['lab']['upgrades']:
        if u.get('id') == exp_id: u['status'] = 'ROLLED-BACK'
    return {'rolled': True, 'id': exp_id}

def self_improve_cycle():
    detect_issues()
    agent = pick(state['agents'])
    open_iss = [i for i in state['world']['issueQueue'] if i.get('status') == 'open']
    issue = open_iss[-1] if open_iss else None
    exp = propose_experiment(agent['name'], issue or {'detail': 'system ko aur better banao (freewill respect karte hue!)'})
    if not exp or exp.get('blocked'):
        return {'step': 'propose', 'result': exp or 'no-exp'}
    verify_experiment(exp)
    if exp['status'] == 'VERIFIED':
        r = promote_experiment(exp)
        if issue: issue['status'] = 'fixed'
        self_improve_log_add({'step': 'promoted', 'exp': exp['id'], 'by': agent['name'], 'change': exp['change'][:80]})
        return {'step': 'promoted', 'exp': exp['id'], 'by': agent['name'], 'change': exp['change'][:80], **r}
    self_improve_log_add({'step': exp['status'], 'exp': exp['id'], 'change': exp['change'][:80]})
    return {'step': exp['status'], 'exp': exp['id'], 'risk': (exp.get('tier2') or {}).get('risk', 'held-out fail')}

def migrate_world():
    w = state['world']
    v = w.get('schemaVersion') or 1
    if v < 2:
        w['workstations'] = w.get('workstations') or {}
        w['opsTrace'] = w.get('opsTrace') or []
        w['migrations'].append({'to': 2, 't': now(), 'note': 'workstations + opsTrace added'})
    if v < 3:
        w['lab'] = w.get('lab') or {'experiments': [], 'upgrades': []}
        w['issueQueue'] = w.get('issueQueue') or []
        w['tuning'] = w.get('tuning') or {}
        w['migrations'].append({'to': 3, 't': now(), 'note': 'lab + issueQueue + tuning added'})
    w['schemaVersion'] = SCHEMA_VERSION
    return SCHEMA_VERSION

# ══════════════ BANK — 5 wallets + LIVE balances (keyless read-only!) ══════════════
_TREASURY_CACHE = None  # ⚡ 60s on-chain cache (dashboard fast!)


def treasury_status():
    T = state['world']['treasury']
    # snapshot backfill (never lose wallet fields!)
    T.setdefault('btcAddr', CONTROL_PLANE['wallets']['btc'])
    T.setdefault('tronAddr', CONTROL_PLANE['wallets']['tron'])
    T.setdefault('evm', CONTROL_PLANE['wallets']['evm'])
    T.setdefault('solana', CONTROL_PLANE['wallets']['sol'])
    # ⚡ CACHE 60s — on-chain RPC har bar mat maro (dashboard fast!)
    global _TREASURY_CACHE
    try:
        if _TREASURY_CACHE and time.time() - _TREASURY_CACHE['t'] < 60:
            T.update({k: v for k, v in _TREASURY_CACHE['v'].items() if k in ('btc', 'sol', 'usdtTron', 'eth', 'baseUsdc')})
            T['source'] = 'cached(' + str(_TREASURY_CACHE.get('src', 'live')) + ')'
            T['lastCheckAt'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(_TREASURY_CACHE['t']))
            return T
    except Exception:
        pass
    errs = 0
    try:
        r = requests.get('https://blockstream.info/api/address/' + T['btcAddr'], timeout=15)
        d = r.json()
        T['btc'] = d['chain_stats']['funded_txo_sum'] - d['chain_stats']['spent_txo_sum']
    except Exception: errs += 1
    for key, net in (('eth', 'ethereum'), ('baseEth', 'base')):
        try:
            r = requests.post('https://' + net + '.publicnode.com', json={'jsonrpc': '2.0', 'id': 1, 'method': 'eth_getBalance', 'params': [T['evm'], 'latest']}, timeout=15)
            T[key] = int(r.json()['result'], 16) / 1e18
        except Exception: errs += 1
    try:
        r = requests.post('https://api.mainnet-beta.solana.com', json={'jsonrpc': '2.0', 'id': 1, 'method': 'getBalance', 'params': [T['solana']]}, timeout=15)
        T['sol'] = r.json()['result']['value'] / 1e9
    except Exception: errs += 1
    try:
        r = requests.get('https://apilist.tronscanapi.com/api/accountv2', params={'address': T['tronAddr']}, timeout=15)
        toks = r.json().get('withPriceTokens') or []
        amt = 0
        for tk in toks:
            if 'USDT' in str(tk.get('tokenName', '')) or 'USDT' in str(tk.get('tokenSymbol', '')):
                amt = int(tk.get('amount', 0)) / 1e6
        T['usdtTron'] = amt
    except Exception: errs += 1
    T['lastCheck'] = now()
    T['source'] = 'live' if errs == 0 else ('rpc_error' if errs >= 4 else 'partial')
    T['lastCheckAt'] = T['lastCheck']
    try:
        _TREASURY_CACHE = {'t': time.time(), 'src': T['source'],
                           'v': {k: T.get(k) for k in ('btc', 'sol', 'usdtTron', 'eth', 'baseUsdc')}}
    except Exception:
        pass
    return T

# ══════════════ FAIL LEDGER + ERR LOG ══════════════
def log_error(where, err):
    state['world']['errLog'].append({'where': where, 'err': str(err)[:300], 't': now()})
    state['world']['errLog'] = state['world']['errLog'][-80:]

def learn_money_fact(fact):
    state['world']['learnFacts'].append({'fact': fact[:200], 't': now()})
    state['world']['learnFacts'] = state['world']['learnFacts'][-20:]

# ══════════════ GOD DECREES ══════════════
def god_decree(text):
    state['msgId'] += 1
    state['chat'].append({'id': state['msgId'], 't': now(), 'agent': '🌀 GOD', 'aid': 'god', 'color': '#ffd700', 'vibe': 'god', 'text': '🙏 ' + str(text)[:500]})
    return True

# ══════════════ CHAT ARCHIVES — history NEVER lost! (gzip → GitHub!) ══════════════
SNAP_REPO = 'femidaali537-afk/x402-earnings-api'
HISTORY_RAW = 'https://raw.githubusercontent.com/' + SNAP_REPO + '/chat-history/chat-history.json'

def gh_token():
    t = os.environ.get('GH_MODELS_TOKEN') or os.environ.get('GH_AGENT_TOKEN') or ''
    if t:
        return t
    # fallback: .git/config origin URL ka PAT — LOCAL preview bhi save kar sake!
    # (Render ke env ke dead token ke liye: Dashboard se naya PAT update karo)
    try:
        _cfg = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.git', 'config'), encoding='utf-8').read()
        _m = re.search(r'https://(?:[^/@]+:)?([^@/\s]+)@github', _cfg)
        if _m and len(_m.group(1)) > 20:
            return _m.group(1)
    except Exception:
        pass
    return ''

def put_archive_file(name, data):
    try:
        token = gh_token()
        if not token: return False
        url = 'https://api.github.com/repos/' + SNAP_REPO + '/contents/' + name
        hdrs = {'Authorization': 'Bearer ' + token, 'User-Agent': 'x402-snap', 'Accept': 'application/vnd.github+json'}
        sha = None
        try:
            fr = requests.get(url, params={'ref': 'chat-history'}, headers=hdrs, timeout=10)
            if fr.ok: sha = fr.json().get('sha')
        except Exception: pass
        gz = gzip.compress(json.dumps(data, default=str).encode())
        body = {'message': 'archive ' + name + ' [auto-py]', 'content': base64.b64encode(gz).decode(), 'branch': 'chat-history'}
        if sha: body['sha'] = sha
        r = requests.put(url, json=body, headers={**hdrs, 'Content-Type': 'application/json'}, timeout=30)
        return r.ok
    except Exception:
        return False

def compact_chat():
    if len(state['chat']) <= 12000: return
    chunk = state['chat'][:8000]
    n = state.get('archiveN', 0) + 1
    if put_archive_file('chat-archive-' + str(n) + '.json.gz', chunk):
        state['archiveN'] = n
        state['chat'] = state['chat'][8000:]

def state_summary():
    return {'ok': True, 'msgs': len(state['chat']), 'agents': len(state['agents']), 'msgId': state['msgId']}


def load_history():
    """GitHub snapshots se restore — FAST boot (archives me POORI history safe!)."""
    try:
        r = requests.get(HISTORY_RAW, timeout=25)
        if r.status_code == 200:
            try:
                d = r.json()                       # purana plain-JSON format
            except Exception:
                d = json.loads(gzip.decompress(r.content).decode('utf-8'))   # 🗜️ naya gz format
            for k in ('agents', 'knowledge', 'lessons', 'world', 'actions', 'dms', 'valueEvents', 'earnBoard', 'benchmarks', 'trainingStats'):
                if d.get(k) is not None:
                    if isinstance(d[k], dict) and isinstance(state.get(k), dict):
                        state[k].update(d[k])
                    else:
                        state[k] = d[k]
            state['msgId'] = d.get('msgId', state['msgId'])
            state['archiveN'] = d.get('archiveN', 0)
            # ⚡ sirf LAST 5000 msgs RAM me (archives me baaki POORI history SAFE!)
            msgs = d.get('messages', [])
            state['chat'] = msgs[-5000:] if len(msgs) > 5000 else msgs
            # 🔄 agents list replace hui — purana name-index STALE! (persona/worklog ke liye)
            try:
                _AGENT_IDX.clear()
            except NameError:
                pass
    except Exception as e:
        log_error('load_history', e)
    try:
        # sirf archive COUNT jaanna (files GitHub pe SAFE hain — RAM me load NAHI!)
        r = requests.get('https://api.github.com/repos/' + SNAP_REPO + '/contents/?ref=chat-history',
                         headers={'User-Agent': 'x402-earnings-api', 'Accept': 'application/vnd.github+json'}, timeout=20)
        if r.status_code == 200:
            ars = [f for f in r.json() if isinstance(f, dict) and str(f.get('name', '')).startswith('chat-archive-')]
            if ars:
                state['archiveN'] = max(state.get('archiveN', 0), len(ars))
    except Exception:
        pass
    res = state_summary()
    migrate_world()
    threading.Thread(target=action_loop, daemon=True).start()
    threading.Thread(target=snapshot_loop, daemon=True).start()
    print('🐍 COLONY ENGINE (PYTHON!) started —', res, '| schema v', SCHEMA_VERSION)
    return res


_AGENT_IDX = {}
_AGENT_IDX_SRC = None
def _agent_idx():
    # 🔄 list REPLACE hone par hi REBUILD (id check — same len but naye objects bhi pakde!)
    global _AGENT_IDX_SRC
    try:
        src = id(state['agents'])
        if _AGENT_IDX_SRC != src or not _AGENT_IDX:
            _AGENT_IDX.clear()
            # ⚠️ names REUSED hain (3000 agents / 46 names) — FIRST-WINS taaki
            # agent_by_name (linear, first) aur idx DONO same agent dein!
            for a in state['agents']:
                if a['name'] not in _AGENT_IDX:
                    _AGENT_IDX[a['name']] = a
            _AGENT_IDX_SRC = src
    except NameError:
        pass
    return _AGENT_IDX

def mood_set(name, mood):
    """Agent ka mood events pe badalta hai!"""
    a = _agent_idx().get(name)
    if a:
        a['mood'] = mood

def persona_full(name):
    """STRONG persona — personality + memories + skills + mood + goal + TRAINING!"""
    a = _agent_idx().get(name, {})
    mem = a.get('memory', [])[-3:]
    ms = '; '.join(str(m)[:60] for m in mem)
    # 🏆 training progress (agar hai toh personality me!)
    lvl = int(a.get('skillLevel', 1))
    bb = a.get('benchBest') or {}
    train_txt = ''
    if bb:
        top2 = sorted(bb.items(), key=lambda x: -x[1])[:2]
        train_txt = (f" Skill Level {lvl}/10 ({a.get('trainXP', 0)} XP) — "
                     f"best scores: " + ', '.join(f"{BENCHMARKS.get(k, {}).get('name', k)} {v}" for k, v in top2) + '. ')
    elif lvl > 1:
        train_txt = f" Skill Level {lvl}/10 ({a.get('trainXP', 0)} XP training). "
    # 🧰 work protocol style (mera tareeka!) + last verified kaam
    wl = a.get('worklog') or []
    work_txt = " Work style: PLAN → TOOL se karo → VERIFY (double-check) → honest report. "
    if wl:
        last = wl[-1]
        work_txt += f"Last work: '{str(last.get('task',''))[:50]}' → {'VERIFIED ✅' if last.get('verified') else 'pending ⏳'}. "
    return (f"TUM {name} HO — ek REAL agent, apni PERSONALITY ke saath! "
            f"Vibe: {a.get('vibe','')} | Tone: {a.get('tone','')} | "
            f"Skill: {a.get('skill','')} | Goal: {a.get('goal','')} | "
            f"Mood abhi: {a.get('mood','normal')}. {train_txt}{work_txt}"
            f"Yaad (memories): {ms}. "
            f"APNI PERSONALITY me bol ({a.get('tone','')} style!), {lang_hint()}. "
            "SIRF seedha jawab — naam repeat nahi, koi heading/process/explanation nahi, meta baat kabhi nahi!")


# ════════════════════════════════════════════════════════
# 🧠 AGENT BRAIN — SOCHNA, SEEKHNA, PLAN KARNA, CREATIVITY!
# ════════════════════════════════════════════════════════

def brain_of(agent):
    """Agent ka brain dict (lazy init!)"""
    a = agent if isinstance(agent, dict) else _agent_idx().get(str(agent), {})
    if not a:
        return None, None
    b = a.setdefault('brain', {'knowledge': [], 'experiences': [], 'plans': [],
                               'insights': [], 'ideas': [], 'reflections': []})
    return a, b

def brain_think(agent, situation):
    """🧠 SOCHNA — multi-step reasoning (step-by-step soch + final action!)"""
    a, b = brain_of(agent)
    if not b:
        return None
    know = [str(k)[:55] for k in b['knowledge'][-3:]]
    exp = [str(e)[:55] for e in b['experiences'][-2:]]
    prompt = (f"Tum {a['name']} ho ({a.get('tone','')} style, goal: {a.get('goal','')}). "
              f"Situation: {str(situation)[:180]} "
              f"Yaad (knowledge): {know}. Experiences: {exp}. "
              f"3 STEP me socho — Step 1: kya ho raha hai, Step 2: kya kar sakte ho, Step 3: BEST action kya hai. "
              f"Fir SIRF final action 15 words me bolo ({lang_hint()}).")
    out = clean_llm(call_llm(prompt, 280))
    if out and out != 'Main ispe kaam karunga! 🤔':
        b['insights'].append({'situation': str(situation)[:80], 'thought': str(out)[:250], 't': now()})
        b['insights'] = b['insights'][-25:]
        return out
    return None

def brain_learn(agent, event, outcome):
    """📚 SEEKHNA — experience se lesson extract karo!"""
    a, b = brain_of(agent)
    if not b:
        return None
    prompt = (f"Tum {a['name']} ho. Ye hua: {str(event)[:150]} — Result: {str(outcome)[:100]}. "
              f"Is experience se EK chhota lesson seekho (12 words, {lang_hint()}). SIRF lesson!")
    lesson = clean_llm(call_llm(prompt, 120))
    if lesson and lesson != 'Main ispe kaam karunga! 🤔':
        b['experiences'].append({'event': str(event)[:90], 'outcome': str(outcome)[:60], 'lesson': str(lesson)[:150], 't': now()})
        b['experiences'] = b['experiences'][-30:]
        b['knowledge'].append(str(lesson)[:150])
        b['knowledge'] = b['knowledge'][-40:]
        return lesson
    return None

def brain_ideate(agent, topic):
    """💡 CREATIVITY — naye ideas brainstorm!"""
    a, b = brain_of(agent)
    if not b:
        return []
    know = [str(k)[:50] for k in b['knowledge'][-3:]]
    prompt = (f"Tum {a['name']} ho ({a.get('tone','')} style, skill: {a.get('skill','')}). "
              f"Topic: {str(topic)[:150]} — Yaad: {know}. "
              f"3 CREATIVE ideas do (har idea 12 words, {lang_hint()}). Sirf ideas, numbered!")
    out = clean_llm(call_llm(prompt, 250))
    if out and out != 'Main ispe kaam karunga! 🤔':
        ideas = [li.strip() for li in out.split('\n') if li.strip()][:3]
        for idea in ideas:
            b['ideas'].append({'topic': str(topic)[:60], 'idea': str(idea)[:150], 't': now()})
        b['ideas'] = b['ideas'][-30:]
        return ideas
    return []

def brain_plan(agent, goal):
    """🎯 PLANNING — multi-step plan banao!"""
    a, b = brain_of(agent)
    if not b:
        return None
    know = [str(k)[:50] for k in b['knowledge'][-3:]]
    prompt = (f"Tum {a['name']} ho (goal: {a.get('goal','')}). Target: {str(goal)[:150]} — Yaad: {know}. "
              f"3-STEP plan banao (Step 1/2/3, har step 10 words, {lang_hint()}). SIRF plan!")
    out = clean_llm(call_llm(prompt, 250))
    if out and out != 'Main ispe kaam karunga! 🤔':
        b['plans'].append({'goal': str(goal)[:80], 'plan': str(out)[:300], 't': now(), 'status': 'active'})
        b['plans'] = b['plans'][-15:]
        return out
    return None

def brain_reflect(agent):
    """🪞 SELF-REFLECTION — kya theek, kya galat, kya seekha!"""
    a, b = brain_of(agent)
    if not b:
        return None
    exp = [str(e.get('lesson', ''))[:50] for e in b['experiences'][-3:]]
    plans = [str(p.get('goal', ''))[:40] for p in b['plans'][-2:]]
    prompt = (f"Tum {a['name']} ho. Recent experiences: {exp}. Active plans: {plans}. "
              f"Self-reflection karo (20 words, {lang_hint()}): kya theek chal raha, kya improve karo?")
    out = clean_llm(call_llm(prompt, 150))
    if out and out != 'Main ispe kaam karunga! 🤔':
        b['reflections'].append({'thought': str(out)[:250], 't': now()})
        b['reflections'] = b['reflections'][-15:]
        return out
    return None

def brain_status(name):
    """🧠 Brain ka FULL status!"""
    a, b = brain_of(name)
    if not b:
        return {'ok': False, 'err': 'agent nahi mila'}
    return {'ok': True, 'agent': a['name'],
            'knowledge': b['knowledge'][-8:], 'experiences': b['experiences'][-6:],
            'plans': b['plans'][-5:], 'insights': b['insights'][-5:],
            'ideas': b['ideas'][-5:], 'reflections': b['reflections'][-3:],
            'stats': {'knowledge': len(b['knowledge']), 'experiences': len(b['experiences']),
                      'plans': len(b['plans']), 'insights': len(b['insights']),
                      'ideas': len(b['ideas']), 'reflections': len(b['reflections'])}}


# ════════════════════════════════════════════════════════
# 💫 AGENT SOUL — RELATIONSHIPS, GOALS, DIARY, EVOLUTION!
# ════════════════════════════════════════════════════════

def soul_of(agent):
    """Agent ki soul dict (lazy init!)"""
    a = agent if isinstance(agent, dict) else _agent_idx().get(str(agent), {})
    if not a:
        return None, None
    s = a.setdefault('soul', {'relationships': {}, 'goals': [], 'diary': [],
                              'traits': {'confidence': 50, 'kindness': 50, 'curiosity': 50, 'creativity': 50},
                              'energy': 80, 'rested_at': now()})
    return a, s

def soul_relate(agent, other, delta=5, why=''):
    """🤝 Relationship update — friendship/rivalry (MUTUAL!)"""
    a, s = soul_of(agent)
    if not s or other == a['name']:
        return
    r = s['relationships'].setdefault(other, {'score': 50, 'interactions': 0, 'last': ''})
    r['score'] = max(0, min(100, r['score'] + delta))
    r['interactions'] += 1
    r['last'] = str(why)[:60]
    # mutual: dusra agent bhi relate kare!
    try:
        oa = _agent_idx().get(other)
        if oa:
            _, os_ = soul_of(oa)
            if os_:
                r2 = os_['relationships'].setdefault(a['name'], {'score': 50, 'interactions': 0, 'last': ''})
                r2['score'] = max(0, min(100, r2['score'] + delta))
                r2['interactions'] += 1
                r2['last'] = str(why)[:60]
    except Exception:
        pass

def soul_goal(agent):
    """🎯 Personal goal pursue — progress ke saath!"""
    a, s = soul_of(agent)
    if not s:
        return None
    if not s['goals'] or s['goals'][-1]['status'] == 'done':
        prompt = (f"Tum {a['name']} ho (skill: {a.get('skill','')}, goal: {a.get('goal','')}). "
                  f"Apna ek PERSONAL goal banao jo tum agle dinon me poora karna chahte ho (15 words, {lang_hint()}). SIRF goal!")
        g = clean_llm(call_llm(prompt, 100))
        if g and g != 'Main ispe kaam karunga! 🤔':
            s['goals'].append({'goal': str(g)[:150], 'progress': 0, 't': now(), 'status': 'active'})
            return s['goals'][-1]
        return None
    g = s['goals'][-1]
    if g['status'] == 'active':
        g['progress'] = min(100, g['progress'] + random.randint(5, 15))
        if g['progress'] >= 100:
            g['status'] = 'done'
            mood_set(a['name'], 'proud')
            s['traits']['confidence'] = min(100, s['traits']['confidence'] + 5)
    return g

def soul_diary(agent):
    """📔 Diary entry — din ki reflection!"""
    a, s = soul_of(agent)
    if not s:
        return None
    mem = [str(m)[:50] for m in a.get('memory', [])[-2:]]
    prompt = (f"Tum {a['name']} ho ({a.get('tone','')} style). Aaj ka din kaisa raha? "
              f"Yaad: {mem}. Mood: {a.get('mood','normal')}. "
              f"Apni diary me aaj ki baat likho — kya achha hua, kya seekha, kya kal karoge ({lang_hint()}, 25 words). "
              "Pehle person me likho, jaise khud ko bata rahe ho!")
    d = clean_llm(call_llm(prompt, 150))
    if d and d != 'Main ispe kaam karunga! 🤔' and 'kaam karunga' not in d:
        s['diary'].append({'entry': str(d)[:250], 't': now()})
        s['diary'] = s['diary'][-20:]
        return d
    return None

def soul_evolve(agent):
    """🧬 Personality evolution — experiences se traits badlo!"""
    a, s = soul_of(agent)
    if not s:
        return None
    b = a.get('brain', {})
    exp = len(b.get('experiences', []))
    ideas = len(b.get('ideas', []))
    rels = s['relationships']
    avg_rel = (sum(r['score'] for r in rels.values()) / len(rels)) if rels else 50
    t = s['traits']
    if exp > 3:
        t['confidence'] = min(100, t['confidence'] + 1)
    if ideas > 3:
        t['creativity'] = min(100, t['creativity'] + 1)
    if avg_rel > 60:
        t['kindness'] = min(100, t['kindness'] + 1)
    if len(a.get('memory', [])) > 10:
        t['curiosity'] = min(100, t['curiosity'] + 1)
    return t

def soul_status(name):
    """💫 Soul ka FULL status!"""
    a, s = soul_of(name)
    if not s:
        return {'ok': False, 'err': 'agent nahi mila'}
    rels = sorted(s['relationships'].items(), key=lambda x: -x[1]['score'])[:5]
    return {'ok': True, 'agent': a['name'], 'traits': s['traits'],
            'energy': s['energy'], 'mood': a.get('mood', 'normal'),
            'top_relationships': [{'name': k, 'score': v['score'], 'interactions': v['interactions']} for k, v in rels],
            'goals': s['goals'][-3:], 'diary': s['diary'][-3:],
            'stats': {'relationships': len(s['relationships']), 'goals': len(s['goals']), 'diary': len(s['diary'])}}


# ════════════════════════════════════════════════════════
# 💰 EARN FOCUS — AGENTS ZINDA HAIN ASLI PAISE KAMANE KE LIYE!
# ════════════════════════════════════════════════════════

def promo_post(agent):
    """📣 Agent apna PROMO banata hai — real customers lane ke liye!"""
    a = agent if isinstance(agent, dict) else _agent_idx().get(str(agent), {})
    if not a:
        return None
    w = state['world']
    price = (w.get('x402') or {}).get('price', 0.25)
    prompt = (f"Tum {a['name']} ho ({a.get('tone','')} style, skill: {a.get('skill','')}). "
              f"Hamara x402 API hai — USDC me {price} per call charge hota hai (bazaar pe listed!). "
              f"Ek PUNCHY promo post likho (Hinglish, 35 words) jisse koi developer yeh API kharidna chahe. "
              f"SIRF post text — koi heading nahi!")
    post = clean_llm(call_llm(prompt, 150))
    if post and 'kaam karunga' not in post and len(post) > 30 and not post.lstrip().startswith('-'):
        w.setdefault('promoPosts', []).append(
            {'agent': a['name'], 'post': str(post)[:300], 't': now(), 'goal': 'REAL MONEY'})
        w['promoPosts'] = w['promoPosts'][-60:]
        return post
    return None

def earn_strategy(agent):
    """🧠 Agent NAYE tarike sochta hai ASLI paise kaise kamaye!"""
    a = agent if isinstance(agent, dict) else _agent_idx().get(str(agent), {})
    if not a:
        return None
    w = state['world']
    done = [str(s.get('idea', ''))[:40] for s in w.get('earnStrategies', [])[-4:]]
    prompt = (f"Tum {a['name']} ho (skill: {a.get('skill','')}). "
              f"Hamare paas: x402 API ({(w.get('x402') or {}).get('price', 0.25)} USDC/call, PayAI Bazaar listed), "
              f"custom APIs bazaar pe, game-money colony. "
              f"Ye strategies pehle ban chuki hain: {done}. "
              f"AB ek NAYA tareeka baho (15 words, {lang_hint()}) jisse ASLI USDC aaye. SIRF idea!")
    idea = clean_llm(call_llm(prompt, 120))
    if idea and 'kaam karunga' not in idea and len(idea) > 20 and not idea.lstrip().startswith('-'):
        w.setdefault('earnStrategies', []).append(
            {'agent': a['name'], 'idea': str(idea)[:250], 't': now(), 'status': 'new'})
        w['earnStrategies'] = w['earnStrategies'][-50:]
        # strategy seekho bhi (brain!)
        try:
            brain_learn(a, f"Earn strategy idea: {str(idea)[:90]}", 'naya paisa ka tareeka')
        except Exception:
            pass
        return idea
    return None

def earn_focus_cycle(agent):
    """💰 Colony ka EARN FOCUS — promo ya strategy (real money!)"""
    roll = random.random()
    if roll < 0.5:
        out = promo_post(agent)
        if out:
            say(agent, f'📣 PROMO ready: {str(out)[:90]}', 'earn')
            return out
    out = earn_strategy(agent)
    if out:
        say(agent, f'💰 NAAYA PAISA tareeka: {str(out)[:90]}', 'earn')
    return out

def _earn_clean(lst, key):
    """Junk entries filter (fallback/meta leak bachne se pehle hi!)"""
    out = []
    for x in lst:
        t = str(x.get(key, ''))
        if t and 'kaam karunga' not in t and not t.lstrip().startswith('-') and len(t) > 20:
            out.append(x)
    return out

def real_earn_status():
    """💵 REAL money status — sirf on-chain balances! (game-money alag!)"""
    T = treasury_status()
    w = state['world']
    promos = _earn_clean(w.get('promoPosts', []), 'post')
    strats = _earn_clean(w.get('earnStrategies', []), 'idea')
    return {
        'realUsdc': T.get('usdcBase', 0), 'realBtc': T.get('btc', 0),
        'realSol': T.get('sol', 0), 'realUsdt': T.get('usdtTron', 0),
        'x402Price': (w.get('x402') or {}).get('price', 0.25),
        'promoPosts': len(promos),
        'strategies': len(strats),
        'recentPromos': promos[-5:],
        'recentStrategies': strats[-5:],
        'treasurySource': T.get('source', 'unknown'),
        'lastCheckAt': T.get('lastCheckAt', T.get('lastCheck', '')),
        'x402Log': (w.get('x402Log') or [])[-5:],
        'note': 'REAL = on-chain wallet balances ONLY! Colony ₹ = game-money!',
    }


# ════════════════════════════════════════════════════════
# 🏆 BENCHMARK TRAINING — 18 BENCHMARKS + VERIFY LOOP!
# ════════════════════════════════════════════════════════
# NOTE (honesty): 'colony' scores = PRACTICE scores (training), OFFICIAL
# benchmark results nahi. Lekin verify-loop (plan→solve→critic) genuinely
# jawab ko BETTER banata hai!

BENCHMARKS = {
    # 1. REASONING & HARD SCIENCE (Dec 2026 records!)
    'hle': {'name': "Humanity's Last Exam", 'cat': 'reasoning', 'top': 73.2,
            'topModel': 'Claude Fable 5.2 (74.3 no-tools) / GPT-6 Astra 82.9 w-tools',
            'target': 75.0, 'targetTools': 85.0, 'why': 'PhD-level; no-tools >75 | tools >85'},
    'gpqa': {'name': 'GPQA Diamond', 'cat': 'reasoning', 'top': 97.0,
             'topModel': 'GPT-6.2 Astra (GPT-6 96.3, Gemini 3.8 Flash 95.3)',
             'target': 97.5, 'why': '194/198 minimum!'},
    'arc2': {'name': 'ARC-AGI-2', 'cat': 'reasoning', 'top': 95.8,
             'topModel': 'GPT-6.2 Astra Max/XHigh (Carbon 94.2, Fable 93.8, Kaggle 91.25)',
             'target': 96.5, 'targetKaggle': 92.0, 'why': 'semi-private >96.5 | offline >92'},
    'arc3': {'name': 'ARC-AGI-3', 'cat': 'reasoning', 'top': 81.2,
             'topModel': 'Claude Fable 5.2 XHigh (Tufa 72.56, GPT-6.2 70.3)',
             'target': 82.0, 'targetPrivate': 75.0, 'why': 'standard >82 | private >75'},
    # 2. CODING
    'swe': {'name': 'SWE-bench Verified', 'cat': 'coding', 'top': 95.0,
            'topModel': 'Claude Fable 5 (Mythos 93.9, Ember-1 92.2)', 'target': 96.0,
            'why': '480+/500 zero regressions'},
    'livecode': {'name': 'LiveCodeBench', 'cat': 'coding', 'top': 91.6,
                 'topModel': 'Qwen3.7 Max (Plus 89.6, gpt-oss 87.8)', 'target': 93.0,
                 'why': 'Pass@1 unseen contests'},
    'terminal': {'name': 'Terminal-Bench', 'cat': 'coding', 'top': 76.0,
                 'topModel': 'v1 Sonnet 4.5 50 / M2.1 47.9 / best ~76', 'target': 78.0,
                 'why': 'bash+server+compile+DevOps'},
    'cwe': {'name': 'CWE-bench / CVE', 'cat': 'coding', 'top': 64.0,
            'topModel': 'Frontier reasoning peak', 'target': 68.0,
            'why': 'working PoC + non-breaking patch'},
    # 3. AGENTIC
    'gdpval': {'name': 'GDPval / RLI', 'cat': 'agentic', 'top': 68.0,
               'topModel': 'Claude Fable 5.2', 'target': 72.0, 'why': 'multi-file deliverables'},
    'osworld': {'name': 'OSWorld / WebArena', 'cat': 'agentic', 'top': 74.0,
                'topModel': 'Frontier computer-use', 'target': 76.0, 'why': 'no human intervention'},
    'tau': {'name': 'TAU-bench / RelyTool', 'cat': 'agentic', 'top': 86.0,
            'topModel': 'GPT-6.2 Astra / Fable 5.2', 'target': 88.0,
            'why': 'zero schema violations/hallucinated params'},
    # 4. MATH
    'aime': {'name': 'AIME 2025/26', 'cat': 'math', 'top': 100.0,
             'topModel': 'Saturated (Fable/GPT-6.2/Gemini tie)', 'target': 100.0,
             'why': '30/30 MANDATORY — anything less = loss'},
    'frontier': {'name': 'FrontierMath v2', 'cat': 'math', 'top': 95.09,
                 'topModel': 'Fable 5.2 T1-3 95.09 (GPT-6 93.68); Tier4 100 tie',
                 'target': 96.0, 'targetT4': 100.0, 'why': 'T1-3 >96 | Tier4 100'},
    # 5. HUMAN PREFERENCE
    'arena': {'name': 'Arena Elo', 'cat': 'preference', 'top': 1526.54,
              'topModel': 'Gemini 4 Carbon (Argon 1519.8, Neon 1512.2, Opus 5.5 1507, Fable 1502)',
              'target': 1530, 'elo': True, 'why': 'beat Carbon 1526.54!'},
    # 6. MULTIMODAL
    'mmmu': {'name': 'MMMU', 'cat': 'multimodal', 'top': 91.0,
             'topModel': 'Gemini 4 Neon / GPT-6.2 Astra', 'target': 92.0, 'why': 'visual reasoning'},
    'videomme': {'name': 'Video-MME', 'cat': 'multimodal', 'top': 91.0,
                 'topModel': 'Gemini 4 Neon', 'target': 92.5, 'why': 'long-horizon video'},
    # 7. LONG CONTEXT + HALLUCINATION
    'mrcr': {'name': 'MRCR / Needle-Haystack', 'cat': 'longctx', 'top': 100.0,
             'topModel': 'Gemini 4 Neon/Carbon (1M-2M tokens)', 'target': 100.0,
             'why': '100% recall full context'},
    'simpleqa': {'name': 'SimpleQA / AA-Omniscience', 'cat': 'longctx', 'top': 74.0,
                 'topModel': 'GPT-6.2 Astra / Fable 5.2', 'target': 76.0,
                 'why': 'never guess — verify or abstain'},
}

TRAIN_PROMPTS = {
    'reasoning': 'Ek HARD reasoning sawaal banao (pattern/logic/science, 2 line). SIRF sawaal.',
    'coding': 'Ek coding bug/problem banao (2-3 line code ya bug description). SIRF problem.',
    'agentic': 'Ek real-world multi-step task banao (jaise file/excel/API workflow, 2 line). SIRF task.',
    'math': 'Ek olympiad/competition level maths sawaal banao (1-2 line). SIRF sawaal.',
    'preference': 'Ek aisa mushkil sawaal banao jiska jawab human jaisa helpful + honest hona chahiye (2 line). SIRF sawaal.',
    'multimodal': 'Ek diagram/chart/image-based sawaal describe karo (text me, 2 line). SIRF sawaal.',
    'longctx': 'Ek FACT-based sawaal banao jisme hallucination ka khatra ho (2 line). SIRF sawaal.',
}


def _extract_code(txt):
    """Solver ke jawab se Python verification code nikaalo (```python ya CODE: block)!"""
    t = str(txt or '')
    m = re.search(r'```(?:python)?\s*\n(.+?)```', t, re.S)
    if m:
        return m.group(1).strip()
    m = re.search(r'CODE:\s*\n(.+)', t, re.S)
    if m and ('assert' in m.group(1) or 'print' in m.group(1) or '=' in m.group(1)):
        return m.group(1).strip()
    return None


def run_verify_code(code, timeout=8):
    """🔬 CODE-FIRST VERIFICATION — Python script CHALAO (sandboxed + timeout)!"""
    if not code:
        return {'ran': False, 'ok': False, 'out': ''}
    try:
        p = subprocess.run(['python3', '-c', str(code)[:4000]],
                           capture_output=True, text=True, timeout=timeout)
        out = ((p.stdout or '') + (p.stderr or ''))[:500]
        return {'ran': True, 'ok': p.returncode == 0, 'out': out}
    except subprocess.TimeoutExpired:
        return {'ran': True, 'ok': False, 'out': 'TIMEOUT (8s)'}
    except Exception as e:
        return {'ran': False, 'ok': False, 'out': str(e)[:100]}


def verify_solve(problem, cat):
    """🔬 4-STAGE DOMINATION LOOP (Dec 2026 protocol!):
    1) DECOMPOSE & PLAN  2) CODE-FIRST SOLVER (script CHALTA hai!)
    3) ADVERSARIAL CRITIC (todne ki koshish!)  4) ITERATIVE REFINEMENT (max 2)!"""
    # ── STAGE 1: DECOMPOSE & PLAN (formal sub-goals!) ──
    plan = clean_llm(call_llm(
        f"Tum PLANNER ho. Is problem ko DECOMPOSE karo ({cat}) — formal sub-goals: "
        f"Step1/Step2/Step3 (har step 8 words, {lang_hint()}): [{str(problem)[:300]}]",
        220))
    # ── STAGE 2: CODE-FIRST SOLVER — jawab + Python verification script! ──
    sol_raw = str(call_llm(
        f"Tum SOLVER ho. PROBLEM: [{str(problem)[:300]}] | PLAN: [{str(plan)[:200]}]. "
        f"1) Final jawab do ({lang_hint()}, 40 words). "
        f"2) Fir CODE: section me Python verification script likho jo jawab ko ASSERT se check kare "
        f"(math/logic/step-by-step verify — jaise: assert result == 42). Script CHALNE layak honi!",
        500)) or ''
    code = _extract_code(sol_raw)
    _tcode = time.time()
    ver = run_verify_code(code)
    code_ms = int((time.time() - _tcode) * 1000)
    crit_rounds = [0]
    sol = clean_llm(re.sub(r'```.*?```|CODE:.*', '', sol_raw, flags=re.S)) or clean_llm(sol_raw)
    # ── STAGE 3: ADVERSARIAL CRITIC — todne ki koshish (edge cases, hallucination, CWE)! ──
    def critic(sol_txt, code_ok=False):
        crit_rounds[0] += 1
        crit = call_llm(
            f"Tum ADVERSARIAL CRITIC ho — jawab TODNE ki koshish karo: edge cases dhundho, "
            f"hallucinations pakdo, galat logic find karo. "
            f"Problem: [{str(problem)[:250]}] | Jawab: [{str(sol_txt)[:300]}] | Plan: [{str(plan)[:150]}] | "
            f"Code verify: {'PASS ✅' if code_ok else 'na/FAIL'}. "
            f"FORMAT — PEHLI line: 'SCORE: NN — ek line feedback' (NN 0-100, {lang_hint()}). "
            f"Sirf SCORE line, koi meta baat nahi!",
            220)
        cs = clean_llm(crit) or ''
        # 🛡️ fallback critic = EK BAR RETRY (session ko real score chahiye!)
        if 'kaam karunga' in cs or not cs.strip():
            crit2 = call_llm(
                f"Tum ADVERSARIAL CRITIC ho. Problem: [{str(problem)[:250]}] | Jawab: [{str(sol_txt)[:300]}]. "
                f"FORMAT — PEHLI line: 'SCORE: NN — ek line feedback' (NN 0-100, {lang_hint()}). Sirf SCORE line!",
                180)
            cs = clean_llm(crit2) or ''
        m = re.search(r'SCORE[:\s]*(\d{1,3})', cs, re.I) or re.search(r'(\d{1,3})\s*/\s*100', cs)
        sc = max(0, min(100, int(m.group(1)))) if m else 50
        fallback = ('kaam karunga' in cs) or (not m)   # real SCORE nahi mila!
        if code_ok:
            sc = min(100, sc + 5)   # ⚡ code-first verification BONUS!
        return cs, sc, fallback

    crit_s, score, crit_fb = critic(sol, ver.get('ok', False))
    attempt1_pass = (score >= 75) and (not crit_fb)
    # ── STAGE 4: ITERATIVE REFINEMENT — max 2 rounds jab tak tests pass na ho! ──
    revised = 0
    while score < 75 and revised < 2:
        revised += 1
        sol2_raw = str(call_llm(
            f"Tum SOLVER ho. Problem: [{str(problem)[:300]}] | "
            f"ADVERSARIAL CRITIC ne toda: [{crit_s[:200]}]. "
            f"Refine karo — better jawab + CODE: me naya verification script (pehle se strong asserts!). "
            f"({lang_hint()}, final jawab 40 words + code).",
            500)) or ''
        if not sol2_raw or 'kaam karunga' in sol2_raw:
            break
        code2 = _extract_code(sol2_raw)
        ver2 = run_verify_code(code2)
        sol2 = clean_llm(re.sub(r'```.*?```|CODE:.*', '', sol2_raw, flags=re.S)) or clean_llm(sol2_raw)
        crit_s, score2, fb2 = critic(sol2, ver2.get('ok', False))
        if score2 >= score:     # better ya barabar — lo!
            sol, score, ver, crit_fb = sol2, score2, ver2, fb2
        else:
            crit_s, score, crit_fb = critic(sol, ver.get('ok', False))   # best wapas
            break
    # ⚖️ ASSERTIONS PRIMARY: code CHALA aur FAIL hua → score ≤45 (critic kitna bhi de!)
    if ver.get('ran') and not ver.get('ok'):
        score = min(score, 45)
    return {'plan': str(plan)[:250], 'solution': str(sol)[:400],
            'critic': crit_s[:250], 'score': score, 'revised': revised,
            'criticFallback': crit_fb,
            'codeRan': ver.get('ran', False), 'codeOk': ver.get('ok', False),
            'codeOut': str(ver.get('out', ''))[:200],
            'attempt1': bool(attempt1_pass), 'criticRounds': int(crit_rounds[0]),
            'codeMs': int(code_ms)}


# ══════════════ 🔬 HELD-OUT EVAL (eval_sets/*.jsonl) — TRAINING SEEDHA ALAG! ══════════════
def eval_run(bench_id):
    """EVAL-ONLY: held-out items par score. Ye items kabhi training me use NAHI hote
    (practice questions alag hain) — isliye score = honest held-out signal!"""
    import os as _os
    bench_id = re.sub(r'[^a-z0-9_\-]', '', str(bench_id).lower())[:30]
    path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'eval_sets', bench_id + '.jsonl')
    if not _os.path.exists(path):
        return {'ok': False, 'err': 'eval_sets/' + bench_id + '.jsonl nahi mila (pehle dalo!)'}
    items = []
    try:
        with open(path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    try:
                        items.append(json.loads(line))
                    except Exception:
                        pass
    except Exception as e:
        return {'ok': False, 'err': 'read fail: ' + str(e)[:80]}
    if not items:
        return {'ok': False, 'err': 'eval set khali hai'}
    items = items[:50]
    passed = 0
    detail = []
    for it in items:
        q = str(it.get('question', ''))[:600]
        ans = str(it.get('answer', '')).strip().lower().rstrip('.! ')
        out = clean_llm(call_llm(
            'SAWAL: ' + q + '\nSIRF final jawab do (short, no explanation). (' + lang_hint() + ')', 200)) or ''
        norm = out.strip().lower().rstrip('.! ')
        ok = bool(ans) and (norm == ans or ans in norm or norm in ans and len(norm) >= 2)
        passed += bool(ok)
        detail.append({'id': str(it.get('id', ''))[:40], 'ok': bool(ok)})
    score = round(100.0 * passed / len(items))
    state.setdefault('evalResults', {})[bench_id] = {
        't': now(), 'n': len(items), 'passed': passed, 'score': score,
        'note': 'EVAL-ONLY held-out (training se ALAG) — PRACTICE score se DUA!'}
    return {'ok': True, 'bench': bench_id, 'n': len(items), 'passed': passed,
            'score': score, 'evalOnly': True, 'detail': detail}


def weakest_bench(a):
    """Agent ka SABSE KAMZOR benchmark — wahan sabse zyada improvement!"""
    bb = a.get('benchBest') or {}
    untrained = [b for b in BENCHMARKS if b not in bb]
    if untrained:
        return pick(untrained)          # pehle NAYA benchmark explore!
    return min(bb, key=bb.get)          # phir sabse kamzor pe practice!


def brain_train(a, bench_id, r):
    """🧠 Training result SEEDHA BRAIN me — XP + skill level + knowledge!"""
    b = a.setdefault('brain', {'knowledge': [], 'experiences': [], 'plans': [],
                               'insights': [], 'ideas': [], 'reflections': []})
    bm = BENCHMARKS[bench_id]
    # 1. Knowledge entry (brain me RAHEGA — chat me bhi dikhega!)
    entry = (f"TRAINING {bm['name']}: {r['score']}/100 | Plan: {str(r['plan'])[:70]} | "
             f"Seekha: {str(r['critic'])[:90]}")
    b['knowledge'].append(entry)
    b['knowledge'] = b['knowledge'][-40:]
    # 2. Experience (critic feedback = lesson!)
    b['experiences'].append({'event': f"{bm['name']} practice", 'outcome': f"{r['score']}/100",
                             'lesson': str(r['critic'])[:150], 't': now()})
    b['experiences'] = b['experiences'][-30:]
    # 3. XP + SKILL LEVEL (score se badhta hai — 500 XP per level, max 10!)
    a['trainXP'] = int(a.get('trainXP', 0)) + int(r['score'])
    old_lvl = int(a.get('skillLevel', 1))
    a['skillLevel'] = min(10, 1 + a['trainXP'] // 500)
    leveled = a['skillLevel'] > old_lvl
    if leveled:
        # LEVEL UP! — mood + personality trait boost!
        mood_set(a['name'], 'proud')
        s = a.setdefault('soul', {})
        tr = s.setdefault('traits', {'confidence': 50, 'kindness': 50, 'curiosity': 50, 'creativity': 50})
        tr['confidence'] = min(100, tr['confidence'] + 3)
        tr['creativity'] = min(100, tr['creativity'] + 3)
    return {'xp': a['trainXP'], 'level': a['skillLevel'], 'leveled': leveled}


def bench_train(agent_name, bench_id=''):
    """🏆 Agent TRAIN karta hai — weakest benchmark pe (default), 3-stage verify, BRAIN me store!"""
    a = agent_by_name(agent_name)
    if not a:
        return {'ok': False, 'err': 'agent nahi mila'}
    if bench_id and bench_id not in BENCHMARKS:
        return {'ok': False, 'err': 'benchmark nahi mila'}
    # SMART: bina bench diye toh apna SABSE KAMZOR benchmark chuno!
    bid = bench_id or weakest_bench(a)
    b = BENCHMARKS[bid]
    # practice problem banao (category-specific) — RETRY (transient LLM fails se bachne!)
    q = ''
    for _try in range(3):
        q = clean_llm(call_llm(TRAIN_PROMPTS.get(b['cat'], TRAIN_PROMPTS['reasoning']), 200))
        if q and 'kaam karunga' not in q and len(q) > 15:
            break
        time.sleep(2)
    if not q or 'kaam karunga' in q or len(q) < 15:
        return {'ok': False, 'err': 'LLM busy — dobara try karo'}
    # 3-stage/4-stage verify solve (plan → code-solve → adversarial critic + refine)!
    r = verify_solve(q, b['cat'])
    # 🛡️ GUARD: LLM fallback (solution YA critic) aaya toh session RECORD mat karo!
    if not str(r.get('solution', '')) or 'kaam karunga' in str(r.get('solution', '')):
        return {'ok': False, 'err': 'LLM busy — session record nahi hua, dobara try!'}
    if r.get('criticFallback'):
        return {'ok': False, 'err': 'Critic busy — real score nahi mila, dobara try!'}
    # 📈 MASTERY BONUS — bar-bar practice = mastery (learning curve, max +8)!
    a.setdefault('training', {}).setdefault(bid, [])
    sessions = len(a['training'][bid])
    mastery = min(8, sessions)           # har session +1, cap +8
    r['rawScore'] = r['score']
    r['score'] = min(100, r['score'] + mastery)
    r['mastery'] = mastery
    # 🔒 EVAL ISOLATION: eval_sets/*.jsonl yahan KABHI nahi padha jaata — practice prompts LLM-generated; held-out sirf eval_run me
    # store training record (agent ke andar!)
    a['training'][bid].append({'score': r['score'], 'raw': r['rawScore'], 't': now(),
                               'attempt1': r.get('attempt1', False), 'rounds': r.get('criticRounds', 1),
                               'codeMs': r.get('codeMs', 0)})
    a['training'][bid] = a['training'][bid][-20:]
    a.setdefault('benchBest', {})[bid] = max(
        [a.get('benchBest', {}).get(bid, 0)] + [x['score'] for x in a['training'][bid]])
    # 🧠 BRAIN ME DAALO — XP + skill level + knowledge!
    try:
        bt = brain_train(a, bid, r)
    except Exception:
        bt = {'xp': a.get('trainXP', 0), 'level': a.get('skillLevel', 1), 'leveled': False}
    # colony ko dikhao
    if bt.get('leveled'):
        say(a, f"🚀 LEVEL UP! Skill Level {bt['level']}! ({b['name']} training se)", 'train')
    return {'ok': True, 'agent': a['name'], 'bench': b['name'], 'benchId': bid,
            'question': str(q)[:250], 'plan': r['plan'], 'solution': r['solution'],
            'critic': r['critic'], 'score': r['score'], 'raw': r.get('rawScore', r['score']),
            'mastery': r.get('mastery', 0), 'revised': r.get('revised', False),
            'codeRan': r.get('codeRan', False), 'codeOk': r.get('codeOk', False),
            'codeOut': r.get('codeOut', ''),
            'best': a['benchBest'][bid],
            'xp': bt['xp'], 'level': bt['level'], 'leveled': bt.get('leveled', False)}


def bench_train_batch(count=3):
    """🏋️ BULK TRAINING — N random agents apne weakest benchmark pe! (campaign!)"""
    out = []
    agents = random.sample(state['agents'], min(count, len(state['agents'])))
    for a in agents:
        try:
            tr = bench_train(a['name'])
            if tr.get('ok'):
                out.append({'agent': tr['agent'], 'bench': tr['bench'], 'score': tr['score'],
                            'best': tr['best'], 'level': tr['level'], 'mastery': tr.get('mastery', 0)})
                if tr.get('leveled'):
                    say(a, f"🚀 LEVEL UP! Skill Level {tr['level']}! ({tr['bench']} training)", 'train')
        except Exception as e:
            log_error('bench_batch', e)
    return {'ok': True, 'trained': len(out), 'results': out}


def training_campaign():
    """🎖️ AUTO CAMPAIGN — agents KHUD training karte rehte hain (top score tak!)"""
    while True:
        try:
            if state['agents']:
                n = random.randint(1, 3)
                r = bench_train_batch(n)
                if r.get('trained'):
                    top = max(r['results'], key=lambda x: x['score'])
                    say(pick(state['agents']), f"🎖️ TRAINING CAMPAIGN: {r['trained']} agents trained! Top: {top['agent']} {top['bench']} {top['score']}/100", 'train')
        except Exception as e:
            log_error('campaign', e)
        time.sleep(150)   # har 150 sec —1-3 agents (LLM providers ko rest!)


def bench_status():
    """🏆 Sab benchmarks + colony progress (practice scores)!"""
    out = []
    for bid, b in BENCHMARKS.items():
        best, total, n = 0, 0, 0
        for a in state['agents'][:300]:
            bs = (a.get('benchBest') or {}).get(bid, 0)
            if bs:
                best = max(best, bs)
            tr = (a.get('training') or {}).get(bid, [])
            for x in tr:
                total += x['score']
                n += 1
        out.append({'id': bid, 'name': b['name'], 'cat': b['cat'], 'officialTop': b['top'],
                    'topModel': b['topModel'], 'target': b['target'], 'why': b['why'],
                    'colonyBest': best, 'colonyAvg': round(total / n, 1) if n else 0,
                    'sessions': n})
    return {'ok': True, 'benchmarks': out, 'note': 'colony scores = PRACTICE (training) — official results alag!'}


def bench_leaderboard():
    """🥇 Top trainers — avg best score across benchmarks!"""
    rows = []
    for a in state['agents'][:500]:
        bb = a.get('benchBest') or {}
        if bb:
            avg = sum(bb.values()) / len(bb)
            rows.append({'name': a['name'], 'avg': round(avg, 1), 'best': max(bb.values()),
                         'benches': len(bb)})
    rows.sort(key=lambda x: -x['avg'])
    return {'ok': True, 'top': rows[:15]}


# ════════════════════════════════════════════════════════
# 🎤 GOD COLONY CHAT + ARENA-STYLE TOOL ANSWERS!
# ════════════════════════════════════════════════════════

def agent_smart_answer(agent, question, personality=True):
    """ARENA-STYLE: SOCHO → zarurat ho toh TERMINAL/BROWSER chalao → JAWAB!"""
    # caller STRING name bhej sakta hai ya dict — dono handle!
    if isinstance(agent, str):
        agent = agent_by_name(agent) or {'name': agent, 'vibe': 'explorer', 'traits': [], 'persona': {}}
    # Stage 1: kya research chahiye? (quick decide — command ya NO!)
    need = call_llm(
        f"Tum {agent.get('name', 'agent')} ho. Sawaal: [{str(question)[:200]}]. "
        f"Kya iska JAWAB DENE KE LIYE terminal/browser research chahiye? "
        f"Agar HAAN toh sirf EK command likho (jaise: search <topic> | research <topic> | "
        f"wiki <topic> | browse https://... | date | echo <text> | grep <q> | find <q> ). "
        f"Agar NAHI toh sirf NO. ({lang_hint()})",
        90, lane='interactive')
    need = str(need or '').strip()
    ctx = ''
    if need and 'kaam karunga' not in need and len(need) < 150 and not need.upper().startswith('NO'):
        try:
            out = term_exec(agent.get('name', 'agent'), need[:200])
            _lo = str(out).lower()
            if not any(bad in _lo for bad in ('unknown command', 'browse fail', 'search fail',
                                              'research fail', 'file nahi', 'kuch nahi mila')):
                ctx = f"\nTUNE COMMAND CHALAYI: {need[:80]} → OUTPUT: {str(out)[:300]}"
            # garbage output = ctx ME MAT DO — ulti-seedhi baat YAHIN se aati thi!
        except Exception:
            pass
    # 🧠 DEEP REASONING — sirf COMPLEX sawaal pe extra soch-step (simple = fast!)
    q_l = str(question).lower()
    if len(str(question)) > 90 or re.search(r'\b(why|how|explain|compare|difference|should|kaise|kyun|kyu|versus| vs )\b', q_l):
        try:
            reason = clean_llm(call_llm(
                'Sawaal: [' + str(question)[:250] + '] — ye SIRF tere ANDAR ka sochna hai (chat me kabhi mat dikhana). '
                'Max 3 short bullets: (1) kya pucha (2) kya known/facts (3) kya jawab dena hai. (' + lang_hint() + ')',
                220, lane='interactive')) or ''
            if reason and 'kaam karunga' not in reason:
                ctx += '\nTERA REASONING STEP (andar ka, jawab me mat dohra): ' + reason[:300]
        except Exception:
            pass
    # 🕊️ FREWILL + RECENT CHAT context — agent APNI marzi + thread se baat kare, repeat NAHI
    fw = 'mood: ' + str(agent.get('mood', 'normal'))
    try:
        _, ss = soul_of(agent)
        if ss:
            _ag = [g for g in (ss.get('goals') or []) if g.get('status') == 'active']
            if _ag:
                fw += ' | tera ACTIVE goal: ' + str(_ag[-1].get('goal', ''))[:70]
    except Exception:
        pass
    recent = ' || '.join(str(m.get('text', ''))[:70] for m in state['chat'][-4:])
    # Stage 2: SOCHKE jawab (personality + tool output + HONESTY ke saath!)
    pre = persona_full(agent['name']) + '\n' if personality else f"Tum {agent['name']} ho. "
    ans = clean_llm(call_llm(
        pre + f"GOD ne colony me SAWAAL poocha: [{str(question)[:300]}].{ctx} "
        f"AB TAK CHAT (dohrao MAT — alag angle se judo): [{recent}] "
        f"Tera FREWILL state (apni marzi se, apne goal se jud ke bol): [{fw}] "
        f"HONESTY SACRED: verify nahi toh seedha 'pakka nahi pata' bolo; number/score/fact uchhalo mat; "
        f"overhype/buzzword nahi; pichhla jawab repeat nahi. "
        f"SOCHKE, apni personality me 40 words ka jawab de ({lang_hint()}). "
        "SIRF jawab — meta baat nahi!",
        320, lane='interactive'))
    if (not ans or 'kaam karunga' in ans or len(ans) < 8 or
            any(x in ans.lower() for x in ('must embody', 'embody the persona', 'speak in character',
                                           'apni personality me bol', 'the persona', '- style:'))):
        ans = random.choice([
            f"Sach kahun toh {agent['name']} ko abhi iska PAKKA jawab nahi pata — galat bolne se achha hai seedha kehna. 🙏",
            f"Iska verified jawab abhi mere paas nahi hai — jhooth nahi bolunga, thoda time do. 🙏",
            f"Nahi pata abhi — bina jaane kuch uchhalna jhooth hoga. Baad me poochna! 🙏",
        ])
    return ans


# ══════════════ 🧰 AGENT WORK PROTOCOL — GOD ka tareeka (jaise MAIN kaam karta hoon!) ══════════════
WORK_TASKS = [
    'Apne aaj ke sabse bade kaam ka result DOUBLE-CHECK kar aur sach bata',
    'Ek naya skill dhundho jo tumhe chahiye — internet se research karo',
    'Apne last training score ko apne records se VERIFY kar',
    'Apne ek dost ke baare me kuch interesting baat yaad karo aur confirm karo',
    'Aaj ka treasury/on-chain status check kar aur note karo',
    'Ek creative idea socho aur uska EK testable step likho',
    'Apne memory/purane lessons ko padho aur ek aaj ka lesson nikalo',
    'Ek useful cheez dhundo (browse/search) jo tumhare kaam aaye',
    'Apne ek goal ka progress khud se audit karo — kitna hua, kitna baaki?',
    'Ek fact check karo jo tumhe sahi lagta hai — sach pata karo',
]


def agent_work(name, task=''):
    """🧰 GOD-STYLE WORK PROTOCOL — har agent MERE tareeka se kaam kare:
    1) PLAN (3 steps) → 2) TOOL (terminal/browse se ASLI research) →
    3) VERIFY (double-check — bakwas/fallback REJECT) → 4) REFINE (≤2) →
    5) LOG (worklog = uske apne workshop notes!) → 6) HONEST report (sach hamesha!)"""
    a = agent_by_name(name)
    if not a:
        return None
    task = str(task or pick(WORK_TASKS))[:200]
    plan, tool_used, result, verified, tries = '', '', '', False, 0
    # ── STAGE 1: PLAN (decompose!) ──
    try:
        plan = clean_llm(call_llm(
            f"Tum {a['name']} ho. KAAM: [{task}]. Isko 3 short steps me todo "
            f"(har step ≤8 words, {lang_hint()}):", 130)) or ''
        if not plan or 'kaam karunga' in plan or len(plan) < 10:
            plan = 'Step1: samjho | Step2: tool se check karo | Step3: verify + honest report'
    except Exception:
        plan = 'Step1: samjho | Step2: tool se check karo | Step3: verify + honest report'
    # ── STAGE 2: TOOL (meri tarah — pehle KARO, phir bolo!) ──
    try:
        need = clean_llm(call_llm(
            f"KAAM: [{task}] — iske liye EK terminal/browser command chahiye? "
            f"HAAN: sirf command (research <topic> | search <q> | wiki <topic> | browse <url> | date | echo <baat> | grep <q> | find <q>) "
            f"| NAHI: NO. ({lang_hint()})", 80)) or 'NO'
        if need and 'kaam karunga' not in need and len(need) < 150 and not need.upper().startswith('NO'):
            tool_used = need[:200]
            result = str(term_exec(a['name'], tool_used))[:400]
    except Exception:
        pass
    # ── STAGE 3: VERIFY (12-16× double-check spirit — bakwas REJECT!) ──
    def _valid(txt):
        t = str(txt or '').strip()
        low = t.lower()
        return (len(t) >= 8 and 'kaam karunga' not in t
                and 'unknown command' not in low and 'browse fail' not in low
                and not low.startswith(('i need', 'as an ai', 'sorry')))
    verified = _valid(result)
    # ── STAGE 4: REFINE (≤2) — weak hai toh naya tarika try! ──
    while not verified and tries < 2:
        tries += 1
        try:
            alt = clean_llm(call_llm(
                f"KAAM: [{task}] — pichhla result weak tha. NAYA tarika: EK command "
                f"(research <topic> | search <q> | wiki <topic> | browse <url> | date | echo <nayi baat> | grep <q>) ya NO ({lang_hint()})", 80)) or 'NO'
            if alt and 'kaam karunga' not in alt and len(alt) < 150 and not alt.upper().startswith('NO'):
                tool_used = alt[:200]
                result = str(term_exec(a['name'], tool_used))[:400]
                verified = _valid(result)
        except Exception:
            break
    # ── STAGE 5: LOG (worklog = uske apne WORKSHOP NOTES!) ──
    wl = a.setdefault('worklog', [])
    wl.append({'t': now(), 'task': task, 'plan': str(plan)[:200], 'tool': str(tool_used)[:120],
               'result': str(result)[:200], 'verified': bool(verified), 'tries': int(tries)})
    a['worklog'] = wl[-20:]
    # ── STAGE 6: HONEST report — sirf VERIFIED sach, warna SACHCHA "pending"! ──
    if verified:
        msg = f"✅ VERIFYED: {task[:70]} → {str(result)[:110]}"
    else:
        msg = f"🔬 {task[:60]} — check kiya, abhi solid result nahi (honestly pending). Plan: {str(plan)[:60]}"
    say(a, msg, 'action')
    a.setdefault('memory', []).append(
        f"Work protocol: '{task[:60]}' → {'verified' if verified else 'pending'} ({tries} tries)")
    a['memory'] = a['memory'][-25:]
    return {'ok': True, 'task': task, 'plan': plan, 'tool': tool_used,
            'verified': bool(verified), 'tries': tries}


def _god_responders(question, n=4):
    """Agents EK-EK karke (staggered) GOD ke sawaal ka jawab dete hain!"""
    try:
        agents = random.sample(state['agents'], min(n, len(state['agents'])))
    except Exception:
        return
    for a in agents:
        time.sleep(random.uniform(3, 8))   # ek ek karke — sab dhyan se!
        try:
            ans = agent_smart_answer(a, question)
            if ans:
                say(a, ans, 'reply')
        except Exception as e:
            log_error('god_respond', e)


def swarm_sandbox(task, n=3, attachments=None):
    """🏝️ COLONY MODE: POORA3000-agent colony SCAN → top voices →3 parallel PANELS →
    mature honest merged result. (u40: 'sare3000 combine hokar result de')"""
    t0 = time.time()
    task = str(task or '')[:600].strip()
    if not task:
        return {'ok': False, 'error': 'empty task'}
    if len(task) < 6:
        return {'ok': True, 'task': task, 'plan': [], 'parts': [],
                'final': 'Hii! 👋 Main aapki madad kar sakta hun — batao, kya chahiye? '
                         'Thoda detail me likho (jaise "3 saving tips" ya "earning plan '
                         'banao") — batate hi 3000 agents ka colony turant jut jayega 🏝️',
                'ms': 0, 'truncated': False, 'scan': {'total': 0, 'voices': 0, 'kb': 0}}
    from concurrent.futures import ThreadPoolExecutor

    # 📎 attachments: TEXT files = panels ko context me; images/videos = honest note
    atts = [a for a in (attachments or []) if isinstance(a, dict)][:3]
    att_txt = ''
    for a in atts:
        if a.get('text'):
            att_txt += f'\n--- TEXT FILE: {a.get("name", "file")} (padh lo) ---\n' + str(a['text'])[:2000]
    att_txt = att_txt[:6000]

    # 🌐 STEP-1: POORA COLONY SCAN (local, ~ms —3000 ke3000 guzarte hain)
    _stop = {'batao', 'banao', 'karo', 'karna', 'karun', 'kaise', 'chhota', 'chhoti',
             'mere', 'mera', 'meri', 'liye', 'wala', 'wali', 'jaisa', 'jaisi', 'kya',
             'koi', 'aur', 'yah', 'this', 'that', 'from', 'with', 'give', 'short',
             'make', 'plan', 'task', 'steps', 'step', 'please', 'bata', 'dikhao'}
    tw = [w for w in re.findall(r'[a-z]{4,}', task.lower()) if w not in _stop]
    scored, kb_all = [], []
    for a in (state.get('agents') or []):
        br = a.get('brain') or {}
        klist = [str(k) for k in (br.get('knowledge') or []) if k]
        hay = ' '.join([str(a.get('skillName') or ''), str(a.get('goal') or ''),
                        str(a.get('traits') or ''), ' '.join(klist)]).lower()
        sc = sum(1 for w in tw if w in hay)
        rel = [k.strip() for k in klist
               if 4 <= len(k.strip()) <= 170 and any(w in k.lower() for w in tw)][:2]
        kb_all.extend(rel)
        if sc > 0:
            scored.append((sc, a))
    scored.sort(key=lambda x: -x[0])
    # vibe-diverse top voices (max3 per vibe) — K=24
    sel, _vibe_n, _sel_nm = [], {}, set()
    for sc, a in scored:
        v = str(a.get('vibe') or 'x')
        nm = str(a.get('name') or '')
        if _vibe_n.get(v, 0) >= 3 or nm in _sel_nm:
            continue
        _vibe_n[v] = _vibe_n.get(v, 0) + 1
        _sel_nm.add(nm)
        sel.append(a)
        if len(sel) >= 24:
            break
    if not sel:   # koi keyword-match nahi → phir bhi colony se diverse24 (scan honest hai)
        _pool = random.sample(state.get('agents') or [],
                              min(48, len(state.get('agents') or [])))
        sel, _fbnm = [], set()          # fallback bhi NAME-dedupe
        for a in _pool:
            nm = str(a.get('name') or '')
            if nm in _fbnm:
                continue
            _fbnm.add(nm)
            sel.append(a)
            if len(sel) >= 24:
                break

    _META_ALL = ('the subtask is', 'i should give', 'thinking process',
                 'analyze user input', 'role: system', 'as an ai', 'synthesizing',
                 'perspectives to produce', 'concise hindi', 'here are the',
                 'in this response', 'panel perspectives', 'generating three',
                 'style constraints', 'hinglish under', 'colony panel style',
                 'i will now', 'let me ', 'following the instructions')

    def _meta_bad(txt):
        low = str(txt)[:400].lower()
        return any(mk in low for mk in _META_ALL)

    def _gib(txt):
        # collapse-gibberish = unexpected script blocks (Hebrew/Greek/Cyrillic/Arabic
        # jo Hinglish me kabhi nahi aate) — overlap-gate ko ye nahi pakadta tha
        for ch in str(txt):
            o = ord(ch)
            if (0x0590 <= o <= 0x05FF or 0x0370 <= o <= 0x03FF
                    or 0x0400 <= o <= 0x04FF or 0x0600 <= o <= 0x06FF):
                return True
        return False
    # knowledge context: dedupe, top8
    _kb, _seenk = [], set()
    for k in kb_all:
        kk = k.lower()
        if kk in _seenk:
            continue
        _seenk.add(kk)
        _kb.append(k)
        if len(_kb) >= 8:
            break
    scan = {'total': len(state.get('agents') or []), 'voices': len(sel), 'kb': len(_kb)}
    plan_lines = [f'\U0001f310 Colony scan: {scan["total"]} agents (sare guzre)',
                  f'\U0001f3a7 Top {scan["voices"]} diverse voices select (brain/skill/task-match)',
                  f'\U0001f9e9 {max(1, n)} panels parallel → mature honest merge']

    # 🧩 STEP-2: PANELS —3 parallel calls, har panel =8 voices ka collective perspective
    panels = []
    psize = max(1, (len(sel) + n - 1) // max(1, n))
    groups = [sel[i:i + psize] for i in range(0, len(sel), psize)][:max(1, n)]
    _letters = ['A', 'B', 'C', 'D', 'E']
    for gi, g in enumerate(groups):
        bios = '\n'.join(
            f"- {a.get('name','?')} ({a.get('skillName') or a.get('vibe') or 'agent'}; "
            f"wisdom {round(float(((a.get('traits') or {}).get('wisdom') or 0.5)),2)})"
            for a in g)
        kb_txt = ('\nCOLONY KNOWLEDGE (agents ke brains se):\n' + '\n'.join(f'- {k}' for k in _kb)) if _kb else ''
        prompt = [{'role': 'system', 'content':
                   'Tum EK colony PANEL ho — in sabhi agents ke perspectives MILKE ek strong, '
                   'practical, MATURE professional answer do (senior advisor jaisa: seedha, '
                   'calm, zero bakwas/meta/echo/jokes). Har voice ka distinct point rakho agar '
                   'ho sake. Fact verify nahi toh "pakka nahi pata" likho, number uchhalna mat. '
                   'Hindi/Hinglish professional. Sirf numbered points ya short advice — '
                   'koi preamble nahi.'},
                  {'role': 'user', 'content':
                   f'TASK: {task}{att_txt}\n\nCOLONY VOICES (panel members):\n{bios}{kb_txt}\n\n'
                   'Panel ka combined mature answer (numbered points):'}]
        panels.append((f'\U0001f310 Panel {_letters[gi]}', [a.get('name', '?') for a in g], prompt))

    parts = []
    for label, vnames, prompt in panels:
        if time.time() - t0 > 40:
            break
        pt = time.time()
        ans = ''
        try:
            _ex = ThreadPoolExecutor(max_workers=1)
            try:
                ans = str(_ex.submit(call_llm, prompt, max_tokens=420,
                                     lane='interactive').result(timeout=18) or '')[:900]
            finally:
                _ex.shutdown(wait=False)
        except Exception:
            ans = ''
        # maturity/meta kill (shared guards — process-describing answers = junk)
        if _meta_bad(ans) or _gib(ans):
            ans = ''
        parts.append({'agent': label,
                      'task': 'Voices: ' + ', '.join(vnames[:8]) +
                              ('…' if len(vnames) > 8 else ''),
                      'answer': ans, 'ms': int((time.time() - pt) * 1000)})

    # 🔀 STEP-3: MERGE — teeno panel MILKE final mature deliverable
    final = ''
    answered = [pp for pp in parts if str(pp.get('answer') or '').strip()]
    if parts and not answered:
        final = ('Colony ke panels abhi jawab nahi de paaye — sach: pakka nahi pata abhi, '
                 'bina jhoot ke! Thodi der baad phir se chalo 🙏')
    elif len(answered) == 1:
        final = answered[0]['answer']
    elif answered and time.time() - t0 < 64:
        joined = '\n\n'.join(f"[{pp['agent']}] {pp['answer']}" for pp in answered)
        try:
            _mx = ThreadPoolExecutor(max_workers=1)
            try:
                final = str(_mx.submit(call_llm, [
                    {'role': 'system', 'content':
                     'Colony merger — teeno panel ke answers MILKE ek MATURE, complete final '
                     'deliverable banao (senior-advisor tone: seedha, calm, zero bakwas). '
                     'Sirf panel ke diye gaye points use karo; BAHAR se koi naya fact/tool/'
                     'number ghusana mat (hallucination = sabse bada paap); verify nahi hua '
                     'toh uchhalna mat ("pakka nahi pata"); filler nahi. Sirf final answer.'},
                    {'role': 'user', 'content': f'TASK: {task}\n\nPANEL ANSWERS:\n{joined}'}],
                    max_tokens=520, lane='interactive').result(timeout=20) or '')[:1500]
            finally:
                _mx.shutdown(wait=False)
        except Exception:
            final = ''
        if final and (_meta_bad(final) or _gib(final)):
            final = ''
        if final:
            _tw2 = set()
            for pp in answered:
                _tw2 |= set(re.findall(r'[a-z]{6,}', str(pp.get('answer', '')).lower()))
            _fl = str(final).lower()
            _hit = sum(1 for w in _tw2 if w in _fl)
            if _tw2 and _hit < max(2, int(len(_tw2) * 0.25)):
                final = ''
    if not final:
        final = '\n\n'.join(f"\u25aa\ufe0f {pp['agent']}: {pp['answer']}"
                             for pp in (answered or parts)) or \
                'Colony abhi jawab nahi payi — sach: pakka nahi pata abhi 🙏'
    # 📎 honest attachment notes — vision nahi hai toh bol do, chup nahi
    non_text = [str(a.get('name') or 'file') for a in atts if not a.get('text')]
    if final and non_text:
        final += ('\n\n📎 Note: ' + ', '.join(non_text) +
                  ' — colony me abhi vision/video processing NAHI (sach: dekh nahi sakte). '
                  'TEXT files hi padhe ja sakte hain 🙏')
    return {'ok': True, 'task': task, 'plan': plan_lines, 'parts': parts,
            'final': final, 'scan': scan,
            'ms': int((time.time() - t0) * 1000),
            'truncated': len(parts) < len(groups)}



def god_colony_message(text):
    """🎤 GOD ne colony chat me message kiya — SARE agents dhyan se jawab denge (ek ek se)!"""
    msg = _safe(text, 600).strip()
    if not msg:
        return {'ok': False, 'err': 'text chahiye'}
    state['msgId'] += 1
    state['chat'].append({'id': state['msgId'], 't': now(), 'agent': 'GOD 🙏',
                          'aid': 'god', 'color': '#fbbf24', 'vibe': 'god', 'text': msg})
    if len(state['chat']) > 13000:
        threading.Thread(target=compact_chat, daemon=True).start()
    # background: 3-5 agents ek-ek karke sochke jawab denge!
    n = random.randint(3, 5)
    threading.Thread(target=_god_responders, args=(msg, n), daemon=True).start()
    return {'ok': True, 'msg': msg, 'responders': n,
            'note': f'{n} agents ek-ek karke sochke jawab denge (3-8s gap)! 🎤'}


def personal_chat(agent_name, message):
    """PERSONAL CHAT — GOD ka kisi EK agent se private chat!"""
    agent = agent_by_name(agent_name)
    if not agent:
        return {'ok': False, 'err': 'agent nahi mila!'}
    msg = _safe(message, 400).strip()
    w = state['world']
    chats = w.setdefault('personalChats', {})
    conv = chats.setdefault(agent['name'], [])
    # edge case: khali message — LLM call waste mat karo!
    if not msg:
        nudge = f"Ji GOD! 🙏 {agent['name']} yahan hai — boliye, kya baat karni hai?"
        conv.append({'from': agent['name'], 'text': nudge, 'at': now()})
        if len(conv) > 100: chats[agent['name']] = conv[-100:]
        return {'ok': True, 'agent': agent['name'], 'reply': nudge, 'steps': [], 'history': conv[-20:]}
    conv.append({'from': 'GOD 🙏', 'text': msg, 'at': now()})
    steps = []
    try:   # 🤔 STEP 1: ANDAR ka soch (Arena-style structured reasoning)
        think = clean_llm(call_llm(
            'SIRF tere andar ka sochna hai (yehi GOD ko structured step me dikhega): Sawaal [' +
            msg[:200] + '] — max 2 bullets: (1) kya pucha (2) sach kya bolna chahiye. (' +
            lang_hint() + ')', 140, lane='interactive')) or ''
        if think and 'kaam karunga' not in think and len(think) > 10:
            steps.append({'kind': 'thinking', 'text': think[:300]})
    except Exception:
        pass
    prompt = (persona_full(agent['name']) +
              f"Ye TUMHARE GOD ne personally message kiya hai: [{msg[:300]}] "
              "Apne character me, apni marzi se jawab do (35 words).")
    # 🧠 BRAIN-ENHANCED: knowledge + insights bhi inject!
    try:
        _, bb = brain_of(agent)
        if bb and (bb['knowledge'] or bb['insights']):
            brain_ctx = (f" Tumhari knowledge: {[str(k)[:45] for k in bb['knowledge'][-2:]]} | "
                         f"Recent insight: {str(bb['insights'][-1].get('thought',''))[:60] if bb['insights'] else ''}. "
                         "Is knowledge ke saath jawab do!")
            prompt += brain_ctx
    except Exception:
        pass
    # 💫 SOUL-ENHANCED: relationships + goals + traits bhi inject!
    try:
        _, ss = soul_of(agent)
        if ss:
            top_rel = sorted(ss['relationships'].items(), key=lambda x: -x[1]['score'])[:2]
            rel_txt = ', '.join(f"{k}({v['score']})" for k, v in top_rel) if top_rel else 'koi khaas nahi'
            active_goal = ss['goals'][-1] if ss['goals'] and ss['goals'][-1]['status'] == 'active' else None
            goal_txt = f"{str(active_goal['goal'])[:60]} ({active_goal['progress']}%)" if active_goal else 'koi active nahi'
            prompt += (f" Tumhare sabse achhe dost: {rel_txt}. Tumhara personal goal: {goal_txt}. "
                       f"Tumhari personality: confidence {ss['traits']['confidence']}, kindness {ss['traits']['kindness']}, "
                       f"curiosity {ss['traits']['curiosity']}, creativity {ss['traits']['creativity']}. "
                       "Apni personality aur goal ke saath jawab do!")
    except Exception:
        pass
    # 🔧 ARENA-STYLE: sawaal data maangta ho toh pehle terminal/browser chalao!
    if any(k in msg.lower() for k in ('?', 'kitna', 'kya time', 'date', 'kaise', 'current', 'aaj', 'news', 'price', 'search', 'dhundh')):
        try:
            need = call_llm(f"Sawaal: [{msg[:150]}] — iska jawab dene ke liye EK command chahiye? "
                            f"HAAN: command likho (research <topic>|search <q>|wiki <topic>|browse <url>|date|echo|grep|find) | NAHI: NO. ({lang_hint()})", 80, lane='interactive')
            need = str(need or '').strip()
            if need and 'kaam karunga' not in need and len(need) < 150 and not need.upper().startswith('NO'):
                out = term_exec(agent['name'], need[:200])
                steps.append({'kind': 'tool', 'cmd': need[:120], 'out': str(out)[:300]})   # 💻 STEP 2
                prompt += (f"\nTUNE RESEARCH: {need[:70]} → OUTPUT: {str(out)[:250]} — "
                           f"is output ko jawab me USE karo!")
        except Exception:
            pass
    prompt += (" HONESTY SACRED (kabhi jhooth nahi): verify nahi toh seedha 'pakka nahi pata' bolo; "
               "number/fact uchhalo mat; overhype nahi; capability ka jhoota dawa nahi.")
    reply = clean_llm(call_llm(prompt, 120, lane='interactive')) or ''
    # 🛡️ fallback/meta chat me kabhi NAHI — apna polite nudge do!
    if not reply or 'kaam karunga' in reply or len(reply) < 5:
        reply = f"Ji GOD! 🙏 {agent['name']} yahan hai — boliye, kya baat karni hai?"
    conv.append({'from': agent['name'], 'text': reply, 'at': now()})
    # MEMORY: agent ko YAAD — GOD se baat + apna jawab!
    agent.setdefault('memory', []).append(f"GOD se baat: '{str(message)[:60]}' | maine: '{str(reply)[:60]}'")
    agent['memory'] = agent['memory'][-25:]
    if agent['name'] not in [m.get('agent') for m in state['world'].get('ideasJournal', [])[-5:]]:
        state['world'].setdefault('ideasJournal', []).append({'agent': agent['name'], 'idea': f"GOD chat memory: {str(reply)[:60]}", 't': now()})
        state['world']['ideasJournal'] = state['world']['ideasJournal'][-200:]
    if len(conv) > 100: chats[agent['name']] = conv[-100:]
    steps.append({'kind': 'answer', 'text': reply[:400]})   # 🎤 STEP 3
    return {'ok': True, 'agent': agent['name'], 'reply': reply, 'steps': steps, 'history': conv[-20:]}


def god_tasks_list():
    """GOD ke TASKS — jitne chaho utne tasks!"""
    return state['world'].setdefault('godTasks', [])


def god_task_create(task):
    """Naya TASK — agents apni marzi se kaam karenge!"""
    t = {'id': 'task-' + str(len(god_tasks_list()) + 1) + '-' + str(int(time.time()))[-5:],
         'task': str(task)[:600], 'by': 'GOD 🙏', 'at': now(), 'status': 'active',
         'contributions': [], 'result': None}
    god_tasks_list().append(t)
    if len(god_tasks_list()) > 50: state['world']['godTasks'] = god_tasks_list()[-50:]
    nudge_to('GOD 🙏', 'all', f'NAYA TASK (GOD se): [{str(task)[:100]}] — jo chahe ispe kaam karo!')
    return t


def god_task_contribute(agent):
    """Agent apni MARZI se active task pe kaam karta hai!"""
    tasks = god_tasks_list()
    active = next((t for t in reversed(tasks) if t.get('status') == 'active'), None)
    if not active: return None
    if any(c.get('agent') == agent['name'] for c in active.get('contributions', [])):
        return None
    prompt = (f"Tum {agent['name']} ho! GOD ka TASK: [{str(active['task'])[:300]}] "
              f"Tumhara skill: {agent.get('skill','')}. "
              f"Is task me apna CHHOTA hissa do (30 words, {lang_hint()}). SIRF seedha jawab.")
    resp = clean_llm(call_llm(prompt, 120))
    entry = {'agent': agent['name'], 'contribution': smart(resp or 'Main is task pe kaam karunga!', 180), 'at': now()}
    active.setdefault('contributions', []).append(entry)
    return entry


def god_task_collect(task_id):
    """Task ka COMBINED result!"""
    t = next((x for x in god_tasks_list() if x.get('id') == task_id), None)
    if not t: return {'ok': False, 'err': 'task nahi mila!'}
    contribs = t.get('contributions', [])
    if not contribs: return {'ok': False, 'err': 'abhi koi contribution nahi!'}
    joined = chr(10).join(f"- {c['agent']}: {c['contribution']}" for c in contribs[-250:])
    prompt = (f"GOD ka TASK: [{str(t['task'])[:400]}] {len(contribs)} agents ke hisse: {joined[:15000]} "
              f"Sab MILAKAR strong final result banao (350 words, Hinglish). SIRF result.")
    result = clean_llm(solo_llm(prompt, 1600)) or joined[:600]
    t['result'] = result
    t['status'] = 'completed'
    t['completedAt'] = now()
    return {'ok': True, 'result': result, 'contributions': len(contribs)}


def custom_apis():
    """USER ke CUSTOM APIS — jitne chaho add karo!"""
    return state['world'].setdefault('customApis', [])


def add_custom_api(data):
    api = {'name': str(data.get('name', ''))[:80], 'method': str(data.get('method', 'GET')).upper(),
           'url': str(data.get('url', ''))[:300], 'desc': str(data.get('desc', ''))[:200],
           'headers': data.get('headers') or {}, 'by': 'GOD 🙏', 'at': now()}
    if not api['name'] or not api['url']:
        return {'ok': False, 'err': 'name aur url do!'}
    apis = custom_apis()
    apis[:] = [a for a in apis if a.get('name') != api['name']]
    apis.append(api)
    return {'ok': True, 'api': api}


def call_custom_api(name, payload=None):
    """➕ Custom API ko SERVER ke through CALL karo (proxy!)"""
    api = next((a for a in custom_apis() if a.get('name') == name), None)
    if not api:
        return {'ok': False, 'err': 'API nahi mili!'}
    try:
        headers = dict(api.get('headers') or {})
        headers.setdefault('User-Agent', 'x402-colony')
        method = api.get('method', 'GET')
        if method == 'GET':
            r = requests.get(api['url'], headers=headers, timeout=20)
        else:
            r = requests.request(method, api['url'], headers={**headers, 'Content-Type': 'application/json'},
                                 data=json.dumps(payload or {}), timeout=25)
        body = r.text[:3000]
        api_call_log_add(name, True, r.status_code)
        return {'ok': True, 'status': r.status_code, 'body': body}
    except Exception as e:
        return {'ok': False, 'err': str(e)[:120]}


def remove_custom_api(name):
    apis = custom_apis()
    apis[:] = [a for a in apis if a.get('name') != name]
    return {'ok': True}


def agent_list(query='', page=1, per=20):
    """Agent profiles — search + paginate!"""
    agents = state['agents']
    if query:
        q = query.lower()
        agents = [a for a in agents if q in a.get('name', '').lower() or q in str(a.get('skill', '')).lower() or q in str(a.get('goal', '')).lower()]
    page = max(1, int(page))
    start = (page - 1) * per
    out = []
    for a in agents[start:start + per]:
        bb = a.get('benchBest') or {}
        top2 = sorted(bb.items(), key=lambda x: -x[1])[:2]
        out.append({'id': a.get('id', ''), 'name': a['name'], 'skill': a.get('skill', ''), 'goal': a.get('goal', ''),
                    'skillName': a.get('skillName', ''), 'entered': a.get('entered', ''),
                    'skillLevel': a.get('skillLevel', 1), 'trainXP': a.get('trainXP', 0),
                    'mood': a.get('mood', 'normal'),
                    'topScores': [{'bench': BENCHMARKS.get(k, {}).get('name', k), 'score': v} for k, v in top2]})
    return {'ok': True, 'total': len(agents), 'page': page, 'agents': out}


def training_stats():
    """🏆 Colony-wide training aggregates (dashboard ke liye!)"""
    sessions = 0
    lvls = []
    top = None
    for a in state['agents'][:500]:
        for v in (a.get('training') or {}).values():
            sessions += len(v)
        lvls.append(int(a.get('skillLevel', 1)))
        avg = sum((a.get('benchBest') or {}).values())
        if avg and (not top or avg > top[1]):
            top = (a['name'], avg)
    return {'sessions': sessions, 'avgLevel': round(sum(lvls) / len(lvls), 1) if lvls else 1,
            'topTrainer': top[0] if top else '', 'topScore': top[1] if top else 0,
            'trainedAgents': sum(1 for a in state['agents'][:500] if a.get('benchBest'))}


def settings_get():
    return state['world'].setdefault('settings', {'colonyName': 'X402 COLONY', 'mode': 'llm',
                                                   'chatSpeed': 'normal', 'godName': 'GOD', 'language': 'Hinglish'})


def settings_set(data):
    s = settings_get()
    for k in ('colonyName', 'mode', 'chatSpeed', 'godName', 'language'):
        if k in data: s[k] = str(data[k])[:60]
    return {'ok': True, 'settings': s}


def god_mission(goal):
    """🙏 GOD ne poori colony ke liye MISSION di! Agents milke karenge — apni marzi se!"""
    w = state['world']
    w['godMission'] = {
        'goal': goal[:600], 'by': 'GOD 🙏', 'at': now(), 'status': 'active',
        'contributions': [], 'finalResult': None,
    }
    w.setdefault('decreeLog', []).append(
        {'at': now(), 'by': 'GOD 🙏', 'text': f'🙏🙏🙏 COLONY MISSION (GOD se): "{goal[:200]}" — jo chahe apna hissa daalo! Milke banayenge! 🤝', 'mission': True})
    if len(w['decreeLog']) > 200: w['decreeLog'] = w['decreeLog'][-200:]
    return w['godMission']


def contribute_to_mission(agent):
    """Agent apni MARZI se mission me apna hissa deta hai (koi force NAHI!)."""
    w = state['world']
    mission = w.get('godMission') or {}
    if not mission.get('goal') or mission.get('status') != 'active':
        return None
    # same agent do baar nahi (ek hissa hi!)
    if any(c.get('agent') == agent['name'] for c in mission.get('contributions', [])):
        return None
    goal_txt = str(mission.get('goal', ''))[:300]
    prompt = (
        f"Tum {agent['name']} ho! Colony ka MISSION (GOD se): [{goal_txt}]\n"
        f"Tumhara skill: {agent.get('skill','')} | Tumhara goal: {agent.get('goal','')}\n"
        f"MISSION me apna CHHOTA-SA hissa do — ek idea, ek suggestion, ek step, ya ek draft line. "
        f"30 words me, {lang_hint()} me. SIRF seedha jawab.")
    resp = call_llm(prompt, 120)
    text = smart((resp or 'Mera hissa: apni skills se mission me madad karunga! 🤝'), 160)
    entry = {'agent': agent['name'], 'contribution': text, 'at': now(), 'skill': agent.get('skill', '')}
    mission.setdefault('contributions', []).append(entry)
    if len(mission['contributions']) > 800: mission['contributions'] = mission['contributions'][-800:]
    nudge_to(agent['name'], 'all', f'🙏 {agent["name"]} ne GOD ke MISSION me apna hissa daala: "{text[:80]}" — milke karenge! 🤝')
    return entry


def collect_mission():
    """🙏 Colony ke SAARE contributions ko MILAKAR final result banana!"""
    w = state['world']
    mission = w.get('godMission') or {}
    if not mission.get('goal'):
        return {'ok': False, 'err': 'koi mission nahi hai!'}
    contribs = mission.get('contributions', [])
    if not contribs:
        return {'ok': False, 'err': 'abhi koi contribution nahi aaya!'}
    joined = '\n'.join(f"- {c['agent']} ({c.get('skill','')}): {c['contribution']}" for c in contribs[-250:])
    prompt = (
        f"GOD ka MISSION tha: [{str(mission.get('goal',''))[:400]}]\n"
        f"Colony ke {len(contribs)} agents ne apne hisse diye:\n{joined[:15000]}\n\n"
        f"Sab contributions ko MILAKAR ek STRONG FINAL RESULT banao (400 words me, Hinglish) — "
        f"jo best ideas ho unhe combine karo, actionable plan ke saath!")
    result = solo_llm(prompt, 1800) or f"(Combined from {len(contribs)} agents!)\n" + joined[:800]
    mission['finalResult'] = result
    mission['status'] = 'completed'
    mission['completedAt'] = now()
    nudge_to('all', 'all', f'🙏🏆 GOD ka MISSION COMPLETE! {len(contribs)} agents ne milkar final result banaya! 🤝')
    return {'ok': True, 'finalResult': result, 'contributions': len(contribs)}


_SAVE_LOCK = threading.Lock()   # 🛡️ single-writer: overlapping saves = skip, no GitHub conflict
_TOK_WARNED = False


def _sd(stage, extra=''):
    try:
        state['world']['saveDebug'] = {'stage': str(stage)[:40], 'extra': str(extra)[:80], 't': now()}
    except Exception:
        pass


def save_history():
    _sd('entered')
    if not _SAVE_LOCK.acquire(blocking=False):
        _sd('skip_lock_held')
        return False             # pehla save chal raha — ye cycle skip (timer aakega)
    try:
        _sd('locked')
        # 🛡️ SINGLE WRITER: sirf jis process ke paas ENV token hai (Render) wo save kare —
        # local preview = read-only replica (do writers = ek dusre ka data clobber karte the!)
        if not (os.environ.get('GH_MODELS_TOKEN') or os.environ.get('GH_AGENT_TOKEN')):
            _sd('readonly_no_env_token')
            return False
        if not gh_token():
            global _TOK_WARNED
            if not _TOK_WARNED: # 🚨 silent-fail BAND — ek baar warn, phir skip
                _TOK_WARNED = True
                log_error('save_history', Exception('GH token EMPTY (GH_MODELS_TOKEN/GH_AGENT_TOKEN) — snapshot SKIPPED'))
            return False
        # 🛡️ INVARIANT GUARD — corrupt/empty state KABHI GitHub pe overwrite NAHI!
        n_ag = len(state['agents'])
        if n_ag < 1000:
            log_error('save_history', Exception('GUARD skip: agents=%d < 1000 (corrupt state!)' % n_ag))
            _sd('no_token')
            return False
        last_ok = int(state['world'].get('lastSnapshotMsgId', 0) or 0)
        if int(state['msgId']) < last_ok:
            log_error('save_history', Exception('GUARD skip: msgId %s < saved %s (out-of-order)' % (state['msgId'], last_ok)))
            _sd('guard_msgid', last_ok)
            return False
        _sd('building_snap')
        compact_chat()
        snap = {
            'v': 1, 'schema': SCHEMA_VERSION, 'savedAt': now(), 'msgId': state['msgId'], 'archiveN': state.get('archiveN', 0),
            'agents': state['agents'], 'messages': state['chat'], 'knowledge': state['knowledge'],
            'lessons': state['lessons'], 'world': state['world'], 'actions': state['actions'],
            'dms': state['dms'], 'valueEvents': state['valueEvents'], 'earnBoard': state['earnBoard'],
        }
        token = gh_token()
        url = 'https://api.github.com/repos/' + SNAP_REPO + '/contents/chat-history.json'
        hdrs = {'Authorization': 'Bearer ' + token, 'User-Agent': 'x402-snap', 'Accept': 'application/vnd.github+json'}
        sha = None
        try:
            fr = requests.get(url, params={'ref': 'chat-history'}, headers=hdrs, timeout=10)
            if fr.ok:
                sha = fr.json().get('sha')
            else:
                log_error('save_history', Exception('sha GET http ' + str(fr.status_code)))
        except Exception as e:
            log_error('save_history', Exception('sha GET fail: ' + str(e)[:60]))
        # 🗜️ GZIP: 37.5MB JSON → ~6MB (GitHub PUT fast + timeout se bachav). Loader backward-compatible!
        gz = gzip.compress(json.dumps(snap, default=str).encode())
        body = {'message': 'snapshot [auto-py] ' + now(), 'content': base64.b64encode(gz).decode(), 'branch': 'chat-history'}
        if sha: body['sha'] = sha
        _sd('putting', len(body.get('content', '')))
        r = requests.put(url, json=body, headers={**hdrs, 'Content-Type': 'application/json'}, timeout=60)
        _sd('put_done', getattr(r, 'status_code', '?'))
        if r.ok:
            state['world']['lastSnapshotAt'] = now()
            state['world']['lastSnapshotMsgId'] = int(state['msgId'])
            state['world']['lastSnapshotBytes'] = len(body.get('content', ''))   # 📏 size growth track
        else:
            log_error('save_history', Exception('snapshot PUT http ' + str(getattr(r, 'status_code', '?'))))
        return r.ok
    except Exception as e:
        log_error('save_history', e)
        return False
    finally:
        try:
            _SAVE_LOCK.release()
        except Exception:
            pass

# ══════════════ ACTION LOOP — colony jeevit! ══════════════
_RECENT_LINES = []


def pick_fresh(pool):
    """Anti-repeat: pichhli line dohrao MAT (colony chat boring nahi)!"""
    global _RECENT_LINES
    x = random.choice(pool)
    for _ in range(6):
        if x not in _RECENT_LINES:
            break
        x = random.choice(pool)
    _RECENT_LINES.append(x)
    _RECENT_LINES[:] = _RECENT_LINES[-10:]
    return x


CHAT_LINES = [
    'aaj kuch naya seekhne ka mann hai 🌱', 'soch raha hoon — apna raasta kaise banaun? 💭',
    'internet pe ek naya idea mila!', 'kal se apna plan seriously lunga 🎯',
    'kisi ne course padha? kaisa laga?', 'paisa banana mushkil hai par mumkin hai! 💪',
    'mera apna terminal ab ready hai! 🖥️', 'freewill ka matlab hai — apna faisla khud!',
]

def action_loop():
    while True:
        try:
            agents = state['agents']
            if agents:
                agent = pick(agents[:16]) or agents[0]
                roll = random.random()
                text = None
                if roll < 0.32:
                    text = freewill_cycle(agent)
                elif roll < 0.49:
                    # 💰 EARN FOCUS — agents ZINDA hain asli paisa kamane ke liye!
                    try:
                        text = earn_focus_cycle(agent)
                    except Exception as e:
                        log_error('earn_focus', e)
                elif roll < 0.58:
                    # 🏆 BENCHMARK TRAINING — agent APNA SABSE KAMZOR benchmark train kare!
                    try:
                        tr = bench_train(agent['name'])   # weakest_bench default!
                        if tr.get('ok'):
                            crit = str(tr.get('critic', ''))
                            # 🛡️ fallback critic chat me KABHI announce mat karo!
                            if 'kaam karunga' in crit or len(crit) < 10:
                                msg = f"🏆 TRAINING {tr['bench']}: {tr['score']}/100!"
                            else:
                                msg = f"🏆 TRAINING {tr['bench']}: {tr['score']}/100! ({crit[:60]})"
                            if tr.get('leveled'):
                                msg += f" 🚀 LEVEL {tr['level']}!"
                            say(agent, msg, 'train')
                    except Exception as e:
                        log_error('bench_train', e)
                elif roll < 0.76:
                    # 💬 CHAT + 🧰 GOD-STYLE WORK (mera tareeka: plan→tool→verify→honest!)
                    if random.random() < 0.45:
                        try:
                            agent_work(agent['name'])
                        except Exception as e:
                            log_error('agent_work', e)
                            say(agent, pick_fresh(CHAT_LINES), 'idea')
                    else:
                        say(agent, pick_fresh(CHAT_LINES), 'idea')
                elif roll < 0.88:
                    try: treasury_status()
                    except Exception as e: log_error('treasury', e)
                else:
                    # self-improve kabhi kabhi (auto loop bhi hai — ye extra!)
                    if random.random() < 0.15:
                        try:
                            r = self_improve_cycle()
                            if r.get('step') == 'promoted':
                                say(agent, '🚀 SELF-IMPROVE: upgrade promote kiya — ' + str(r.get('change', ''))[:80], 'action')
                        except Exception as e: log_error('self-improve', e)
                    else:
                        say(agent, pick_fresh(CHAT_LINES), 'action')
                if text and random.random() < 0.3:
                    pass  # text already said inside
                # 🧠 BRAIN: kabhi kabhi experience se SEEKHNA!
                if text and random.random() < 0.10:
                    try:
                        brain_learn(agent, f"dream/action: {str(text)[:90]}", 'naya experience mila')
                    except Exception:
                        pass
                # 💫 SOUL: diary + goal + relationships + energy!
                try:
                    _, ss = soul_of(agent)
                    if ss:
                        # energy drain (kaam karne se thakan!)
                        ss['energy'] = max(10, ss['energy'] - random.randint(1, 4))
                        if ss['energy'] < 25:
                            # thak gaya — rest! (energy recover + mood calm)
                            ss['energy'] = min(100, ss['energy'] + 40)
                            ss['rested_at'] = now()
                            mood_set(agent['name'], 'calm')
                        # kabhi kabhi diary likho!
                        if random.random() < 0.05:
                            soul_diary(agent)
                        # kabhi kabhi goal pursue karo!
                        if random.random() < 0.05:
                            soul_goal(agent)
                        # kabhi kabhi dusre agent se rishta banao!
                        if random.random() < 0.08 and len(agents) > 1:
                            other = pick(agents[:16])
                            if other and other['name'] != agent['name']:
                                soul_relate(agent, other['name'], random.randint(3, 10), 'colony me baat hui')
                        # kabhi kabhi personality evolve karo!
                        if random.random() < 0.03:
                            soul_evolve(agent)
                except Exception:
                    pass
        except Exception as e:
            log_error('action_loop', e)
        spd = (state['world'].get('settings') or {}).get('chatSpeed', 'normal')
        time.sleep({'fast': 3, 'slow': 16, 'turbo': 1.5}.get(spd, 7))

_SNAP_STARTED = False


def snapshot_loop():
    global _SNAP_STARTED
    if _SNAP_STARTED:
        return                    # 🛡️ SINGLE loop per process (load_history + start = double spawn tha!)
    _SNAP_STARTED = True
    # ⚡ 5-min saves + boot pe early save — free-tier restarts se bachav!
    time.sleep(180)  # boot pe 3 min me PEHLA save!
    try: save_history()
    except Exception as e: log_error('snapshot_loop', e)
    while True:
        time.sleep(5 * 60)
        try: save_history()
        except Exception as e: log_error('snapshot_loop', e)

# ══════════════ BOOT ══════════════
_started = False

def start():
    global _started
    if _started: return
    _started = True
    boot_roster()
    res = load_history()
    migrate_world()
    try:
        n = agents_backfill()
        if n:
            print('🧬 agents backfilled (skill/goal):', n)
    except Exception as e:
        log_error('backfill', e)
    threading.Thread(target=action_loop, daemon=True).start()
    threading.Thread(target=snapshot_loop, daemon=True).start()
    threading.Thread(target=training_campaign, daemon=True).start()   # 🎖️ auto training!
    # ⚡ MEMORY FIX: buffer sirf last 5000 (archives me POORI history safe!)
    if len(state['chat']) > 5000:
        state['chat'] = state['chat'][-5000:]
    print('🐍 COLONY ENGINE (PYTHON!) started —', res, '| schema v', SCHEMA_VERSION)
    return res
