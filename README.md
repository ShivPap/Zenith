# Zenith

**Every market. One command center.**

Zenith is an AI-powered portfolio dashboard. It brings your holdings into one live view, puts a technical signal and a written AI take on every position, tags each headline with its macro impact and turns it into advice for your holdings, and lets you ask an AI analyst about your portfolio, which answers in text and draws charts when they help.

<!-- DEMO VIDEO: drag zenith-promo.mp4 onto the line below in GitHub's editor -->


![Dashboard](docs/screenshots/dashboard.png)

## What it does

| | |
|---|---|
| **Dashboard** | Net worth with a real trend chart (1D to 1Y), AI insight cards, and every holding with its signal (strong buy to sell). |
| **Stock deep dive** | Click any ticker for its price chart, period stats, a streaming "Zenith's take" and the news that mentions it. |
| **Markets** | Trending stocks with sparklines, search, a watchlist, and a compare chart for any mix of tickers. |
| **News** | Headlines ranked by relevance to your positions and watchlist. Each one is tagged with its macro impact (risk-on, risk-off, hawkish, dovish) and comes with a streaming take on what it means for your portfolio. |
| **AI analyst desk** | Four agents (Analyst, Research, Valuation, Models) grounded in your live portfolio, market regime and news. A morning briefing writes itself when you open it. |
| **Broker linking** | Read-only brokerage connections through Plaid (runs against Plaid's sandbox in this repo). |
| **Alerts** | Price, signal-flip and news rules, evaluated in the background. |

![AI analyst drawing a chart](docs/screenshots/ai-analyst.png)

<table>
  <tr>
    <td><img src="docs/screenshots/stock-panel.png" alt="Stock panel with AI take"></td>
    <td><img src="docs/screenshots/compare.png" alt="Watchlist compare chart"></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/news-analysis.png" alt="News with portfolio take"></td>
    <td></td>
  </tr>
</table>

## How it is built

**Frontend:** Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS 4, Recharts, Framer Motion.

**Backend:** FastAPI on Python 3.9, async SQLAlchemy (SQLite locally, PostgreSQL in production), APScheduler for background jobs, slowapi rate limiting.

**Data and services:** Anthropic API for the AI features, Yahoo Finance for prices and charts, Finnhub for news, Plaid for brokerage linking, Stripe for billing (scaffolded).

Some details worth a look:

- **Streaming AI with charts.** Agents stream plain text. When a chart helps, they emit a fenced `chart` block that the frontend parses mid-stream and renders as an animated bar or donut chart (`components/AgentChart.tsx`).
- **Auth and data scoping.** Short-lived JWT access tokens with rotating, revocable refresh tokens in an httpOnly cookie. Portfolio, watchlist and alert queries are scoped to the signed-in user, with a regression test for cross-account broker linking (`backend/tests/test_plaid.py`) and input-validation edge cases (`test_edge_cases.py`).
- **Encrypted broker tokens.** Plaid access tokens are encrypted at rest.
- **Plan gating on the server.** Free, Operator and Quant tiers are enforced by the API, not just hidden in the UI.
- **Honest signal evaluation.** `backend/scripts/eval_signal_accuracy.py` backtests the buy and sell signals against SPY over two years of data. The [result](backend/scripts/eval_results/2026-07-28-signal-accuracy.md) is that the technical signals show no predictive edge in that sample, and the write-up says so. The AI stock take now weighs the macro regime alongside the technical signal instead of leaning on it alone.

## Run it yourself

Optional: the video and screenshots above show everything working. To try it on your own machine, you need Node 20+ and Python 3.9+, and the app runs entirely on your computer.

**1. Backend** (port 8000)

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill in the keys you have
python seed.py              # creates the demo account
uvicorn main:app --reload --port 8000
```

For local use, set `DATABASE_URL=sqlite+aiosqlite:///./zenith.db` in `backend/.env`. The AI features need `ANTHROPIC_API_KEY`; news needs `FINNHUB_API_KEY`; broker linking needs Plaid sandbox keys. Everything else runs without keys.

**2. Frontend** (port 3000)

```bash
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev
```

**Tests**

```bash
cd backend && pytest          # 45 tests, in-memory SQLite
npx tsc --noEmit              # type check the frontend
```

## Status

Zenith is a working demo that runs locally; there is no hosted version yet. Broker linking uses Plaid's sandbox; moving to production needs Plaid production access, a hosted PostgreSQL database and fresh secrets, which are listed in `backend/.env.example`.

Built by Shivam Papneja.

## License

© 2026 Shivam Papneja. All rights reserved. The code is public so it can be read and reviewed; it may not be copied, modified or redistributed without permission.
