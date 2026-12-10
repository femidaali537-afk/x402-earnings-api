# 👑 AI Trading Empire

> Self-improving multi-agent AI civilization for Forex + BTCUSD trading.
> Owner creates 3000 AI agents that decide their own strategies and self-improve from mistakes.

## 🎯 What This Is

- 👑 Owner Agent orchestrates 3000 DynamicAgents
- 🧬 Agent Factory spawns agents with RANDOM DNA (no pre-defined strategies)
- 🎯 Each Agent decides its OWN strategy based on its DNA
- 📊 Multi-Timeframe: 1m, 3m, 5m, 15m confluence
- 🛡️ 10 Sacred Guardrails — never overridden
- 🧬 Self-Improvement — agents learn from mistakes

## 🚀 Quick Start

```bash
pip install -r requirements.txt
python main.py                # Paper trading
python main.py --backtest    # Backtest
```

## 🛡️ 10 Sacred Guardrails

1. Max position: 2% per trade
2. Daily loss limit: 3% → stop trading
3. Max drawdown: 15% → KILL SWITCH
4. Total exposure: 30% max
5. Max correlation: 0.7
6. Max open positions: 5
7. Black swan: >5% hourly → reduce size
8. Data staleness: 5 min → kill switch
9. Human approval: >$5000 trades
10. Walk-forward: monthly re-validation

## 🎯 Core Philosophy

```
✅ Owner creates agents dynamically
✅ Each agent decides its OWN strategy
✅ Agents self-improve from mistakes
✅ NO pre-defined strategies
✅ Multi-timeframe confluence for high WR
✅ Asymmetric R:R for profitability
✅ Risk management > Strategy
✅ Diversity in population is REQUIRED
```

## ⚠️ Disclaimer

Research/educational project. Trading involves significant risk.

## 📜 License

MIT

## ☁️ Live Deployments (synced)

| Platform | URL / Button |
|---|---|
| **Hugging Face Space** | https://huggingface.co/spaces/Sahil87777/x402-earnings-api |
| **Render (one-click)** | [![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/femidaali537-afk/x402-earnings-api) |

- Source of truth: this GitHub repo → push se Render **auto re-deploys**
- HF space: same code (Docker, port 7860) — `PORT` env dono platforms pe kaam karta hai
- Health check: `GET /health` · API proxy: `GET /api/empire/*` (FastAPI engine localhost:8000 pe)
