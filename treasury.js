'use strict';

const B = location.origin;
async function load(){
  try{
    const st = await (await fetch(B+'/api/earn/status')).json();
    document.getElementById('tot').textContent = '₿'+(st.btc||0)+' / $'+(st.usdt||0);
    document.getElementById('w').innerHTML = (st.wallets||[]).map(w=>
      `<div class="kv"><span class="k">${w.chain}</span><span class="v"><code>${w.address||''}</code><br><span class="pill">₿${w.btc||0}</span> <span class="pill">$${(w.usdt||0).toFixed(4)}</span></span></div>`).join('');
    document.getElementById('ev').innerHTML = (st.events||[]).slice(-12).reverse().map(e=>
      `<div class="kv"><span class="k">${e.note||e.kind||''}</span><span class="v">+${e.amount} <span class="pill">${(e.t||'').slice(0,16)}</span></span></div>`).join('') || 'abhi koi event nahi';
    const T = st.treasuryStatus || {};
    document.getElementById('ts').innerHTML = `
      <div class="kv"><span class="k">ETH (mainnet)</span><span class="v">${T.eth ?? '—'}</span></div>
      <div class="kv"><span class="k">ETH (Base)</span><span class="v">${T.baseEth ?? '—'}</span></div>
      <div class="kv"><span class="k">USDC (Base)</span><span class="v">${T.baseUsdc ?? '—'}</span></div>
      <div class="kv"><span class="k">SOL</span><span class="v">${T.sol ?? '—'}</span></div>
      <div class="kv"><span class="k">Last check</span><span class="v">${T.lastCheck || '—'}</span></div>`;
  }catch(e){ document.getElementById('w').textContent = 'load error'; }
}
load(); setInterval(load, 60000);
