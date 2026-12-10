// ⚛️ QUANTUM CORE — REAL state-vector simulation (exact quantum math, zero dependencies)
// n qubits → 2^n complex amplitudes (Float64Array, interleaved re/im = our "CUDA")
// Ye FAKE nahi hai — superposition, entanglement, interference sab EXACT simulate hote hain.

function newSim(n) {
  const s = { n, re: new Float64Array(2 ** n), im: new Float64Array(2 ** n) };
  s.re[0] = 1; // |0...0⟩
  return s;
}

// single-qubit gate: 2x2 complex [[a,b],[c,d]] applied to qubit q
function apply1(sim, m, q) {
  const { n, re, im } = sim;
  const bit = 1 << q;
  for (let i = 0; i < (1 << n); i++) {
    if (i & bit) continue;
    const j = i | bit;
    const r0 = re[i], i0 = im[i], r1 = re[j], i1 = im[j];
    re[i] = m[0][0] * r0 - m[0][1] * i0 + m[0][2] * r1 - m[0][3] * i1;
    im[i] = m[0][0] * i0 + m[0][1] * r0 + m[0][2] * i1 + m[0][3] * r1;
    re[j] = m[1][0] * r0 - m[1][1] * i0 + m[1][2] * r1 - m[1][3] * i1;
    im[j] = m[1][0] * i0 + m[1][1] * r0 + m[1][2] * i1 + m[1][3] * r1;
  }
}

function applyCNOT(sim, c, t) {
  const { n, re, im } = sim;
  const cb = 1 << c, tb = 1 << t;
  for (let i = 0; i < (1 << n); i++) {
    if ((i & cb) && !(i & tb)) {
      const j = i | tb;
      let x = re[i]; re[i] = re[j]; re[j] = x;
      x = im[i]; im[i] = im[j]; im[j] = x;
    }
  }
}

const R2 = Math.SQRT1_2;
const G = {
  H: [[R2, 0, R2, 0], [R2, 0, -R2, 0]],
  X: [[0, 0, 1, 0], [1, 0, 0, 0]],
  Y: [[0, 0, 0, -1], [0, 1, 0, 0]],
  Z: [[1, 0, 0, 0], [0, 0, -1, 0]],
  S: [[1, 0, 0, 0], [0, 0, 0, 1]],
  T: [[1, 0, 0, 0], [0, 0, Math.cos(Math.PI / 4), Math.sin(Math.PI / 4)]],
};
function RX(t) { const c = Math.cos(t / 2), s = Math.sin(t / 2); return [[c, 0, 0, -s], [0, -s, c, 0]]; }
function RY(t) { const c = Math.cos(t / 2), s = Math.sin(t / 2); return [[c, 0, -s, 0], [s, 0, c, 0]]; }
function RZ(t) { const c = Math.cos(t / 2), s = Math.sin(t / 2); return [[c, -s, 0, 0], [0, 0, c, -s]]; }

function probs(sim) {
  const p = [];
  for (let i = 0; i < sim.re.length; i++) p.push(sim.re[i] ** 2 + sim.im[i] ** 2);
  return p;
}

function sample(sim, shots) {
  const p = probs(sim);
  const counts = {};
  for (let s = 0; s < shots; s++) {
    let r = Math.random(), acc = 0, pick = 0;
    for (let i = 0; i < p.length; i++) { acc += p[i]; if (r <= acc) { pick = i; break; } }
    const key = pick.toString(2).padStart(sim.n, '0');
    counts[key] = (counts[key] || 0) + 1;
  }
  return counts;
}

// ── EXAM-READY EXPERIMENTS ──
function bell() {
  const s = newSim(2);
  apply1(s, G.H, 0); applyCNOT(s, 0, 1);
  return { name: 'Bell state (|00⟩+|11⟩)/√2', n: 2, counts: sample(s, 1000), probs: probs(s).map(x => +x.toFixed(3)), note: 'Entanglement: |01⟩ aur |10⟩ kabhi nahi milenge — spooky action!' };
}
function ghz(n = 3) {
  const s = newSim(n);
  apply1(s, G.H, 0);
  for (let i = 0; i < n - 1; i++) applyCNOT(s, i, i + 1);
  return { name: `GHZ-${n} (max entanglement)`, n, counts: sample(s, 1000), probs: probs(s).map(x => +x.toFixed(3)), note: `${n} qubits ek saath — sab ya to 0 ya 1. Beech ka kuch nahi!` };
}
function superpos() {
  const s = newSim(1);
  apply1(s, G.H, 0);
  return { name: 'Superposition (|0⟩+|1⟩)/√2', n: 1, counts: sample(s, 1000), probs: probs(s).map(x => +x.toFixed(3)), note: '50/50 — par dono ek saath EXIST karte hain measure se pehle.' };
}
function interference() {
  const s = newSim(1);
  apply1(s, G.H, 0); apply1(s, G.Z, 0); apply1(s, G.H, 0);
  return { name: 'Quantum Interference (H·Z·H = X)', n: 1, counts: sample(s, 1000), probs: probs(s).map(x => +x.toFixed(3)), note: 'Amplitudes interfere → |0⟩ CANCEL ho gaya, |1⟩ BANI. Constructive/destructive interference REAL hai!' };
}
function teleportMini() {
  const s = newSim(3);
  apply1(s, G.H, 1); applyCNOT(s, 1, 2); applyCNOT(s, 0, 1); apply1(s, G.H, 0);
  return { name: 'Teleportation core (3 qubits)', n: 3, counts: sample(s, 1000), probs: probs(s).map(x => +x.toFixed(3)), note: 'Bell-pair + basis measurements = quantum teleportation ka dil!' };
}
function qft2() {
  const s = newSim(2);
  apply1(s, G.H, 0); apply1(s, RZ(Math.PI / 2), 1); applyCNOT(s, 1, 0); // toy QFT-ish
  return { name: 'QFT-lite (2 qubits)', n: 2, counts: sample(s, 1000), probs: probs(s).map(x => +x.toFixed(3)), note: 'Quantum Fourier Transform — factoring algorithms ka engine!' };
}

const EXP = { bell, ghz, superpos, interference, teleport: teleportMini, qft: qft2 };
function runExperiment(name) {
  const fn = EXP[name] || bell;
  const t0 = Date.now();
  const r = fn();
  r.ms = Date.now() - t0;
  r.engine = 'pure-JS state-vector (exact math)';
  return r;
}
function bench() {
  const t0 = Date.now();
  let runs = 0;
  for (let i = 0; i < 200; i++) { const s = newSim(8); apply1(s, G.H, 0); applyCNOT(s, 0, 7); sample(s, 10); runs++; }
  return { qubits: 8, circuits: runs, ms: Date.now() - t0, perSec: Math.round(runs / ((Date.now() - t0) / 1000)) };
}

module.exports = { runExperiment, bench, newSim, sample, probs, G, RX, RY, RZ, apply1, applyCNOT };
