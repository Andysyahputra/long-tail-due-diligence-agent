# Long Tail Due-Diligence Agent

**A Solana token due-diligence agent, powered by CoinGecko data.**
Paste a Solana token mint address and the agent autonomously pulls market,
liquidity, trading and on-chain data, then writes a structured risk memo —
**with the source endpoint printed next to every single figure**, so any
reader can re-verify any number in one click.

Built for the [Superteam Earn "Long Tail" hackathon](https://superteam.fun/earn/hackathon/long-tail)
(CoinGecko × Solana), **AI Agents track**. Repository:
https://github.com/Andysyahputra14/long-tail-due-diligence-agent

![Home](screenshots/01-home.png)
![JUP verdict](screenshots/02-jup-verdict.png)

## The problem it solves

Solana traders — especially newer ones chasing trending tokens — make
buy decisions from a price chart and hype. The data that actually predicts
pain (thin liquidity, one pool holding everything, a mint authority that
can print new supply, a freeze authority that can lock your wallet, a pool
created yesterday) is scattered across explorers and dashboards, and most
people never check it. This agent checks all of it, in seconds, and shows
its work.

## What it does

Input: a Solana token mint address (or a preset: JUP, BONK, WIF, wSOL).

The agent gathers, autonomously and keyless:

| Data | Source |
|---|---|
| Price, market cap, FDV, 24h volume, total supply | GeckoTerminal token endpoint |
| GT Score, project links/description | GeckoTerminal token info endpoint |
| Top pools: DEX, liquidity, 24h volume, pool age | GeckoTerminal token pools endpoint |
| Recent trades in the top pool (buy/sell mix, sample volume) | GeckoTerminal pool trades endpoint |
| 30 days of daily OHLCV for the top pool + 7d change | GeckoTerminal OHLCV endpoint |
| Canonical coin record: rank, watchlists, 24h/7d change | CoinGecko `/coins/solana/contract/{mint}` |
| Supply, decimals, **mint authority, freeze authority** | Solana RPC `getAccountInfo`, parsed from the mint account bytes |
| Holder concentration (top-1/10/20 share) | Solana RPC `getTokenLargestAccounts` (best-effort — the public RPC rate-limits this method; when unavailable the memo says so and scores it as UNKNOWN, never guesses) |

It then scores the token **0–100 (higher = safer)** under a fixed,
published rubric — liquidity depth (20), authority safety (15), holder
concentration (15), pool diversification (10), pool age (10), market size
(10), momentum sanity (10), GT Score (10) — and emits red flags, strengths
and a short narrative. Unknown data gets half credit and is flagged, never
filled in.

## Run it

### Web app (one command)

```bash
python3 server.py            # stdlib only, nothing to install
# open http://localhost:8000
```

`server.py` serves the static app plus `GET /api/report?mint=<address>`,
which runs the same pipeline as the CLI (results cached 60s per mint).
Hosted purely statically, the app instead calls the CoinGecko /
GeckoTerminal APIs and Solana RPC directly from the browser (they are
CORS-enabled) — for a public deployment, port `/api/report` to any
serverless function; `agent.py` is dependency-free.

### CLI agent (the artifact judges can run)

```bash
python3 agent.py JUP                       # presets: JUP, BONK, WIF, SOL
python3 agent.py <MINT_ADDRESS> --out memo.md --json report.json
```

No API key is required. Optionally copy `.env.example` to `.env` and set
`COINGECKO_API_KEY` (demo/pro) to raise CoinGecko rate limits, or
`SOLANA_RPC_URL` to a private RPC for reliable holder data.

Sample output from a real run (3 Dec 2026): [`SAMPLE_MEMO.md`](SAMPLE_MEMO.md)
— JUP scored **81/100 (LOW RISK)**; a BONK run is in
[`examples/bonk-memo.md`](examples/bonk-memo.md) (**76/100**).

## How the CoinGecko API is used

CoinGecko data drives every output of this product — it is not decoration:

- **GeckoTerminal (CoinGecko's onchain API)** supplies all DEX-side truth:
  token price/market cap/FDV/volume, the GT Score, every pool's liquidity,
  volume and age, the recent-trades tape, and the OHLCV series behind the
  chart and the 7-day change. Five of the eight rubric components are
  computed from GeckoTerminal responses.
- **CoinGecko's main API** supplies the canonical coin record for the same
  mint (`/coins/solana/contract/{mint}`): market-cap rank, watchlist count,
  and the reference 24h/7d price changes the memo cross-checks the
  DEX-side numbers against (in the JUP sample the two 7d figures agree:
  −10.54% CoinGecko vs −11.25% GeckoTerminal OHLCV).
- Every figure in the UI and in the Markdown memo is rendered with the
  exact endpoint URL it was read from.

With a (free) CoinGecko Analyst/Demo key the same code paths run at higher
rate limits via the `COINGECKO_API_KEY` env var; nothing else changes.

## How Solana is used

- **The subject is Solana onchain data end-to-end:** every market figure
  comes from GeckoTerminal's `networks/solana` endpoints for that mint.
- **The mint account is read directly from Solana mainnet** via JSON-RPC
  (`getAccountInfo`) and parsed byte-by-byte (SPL Token layout) to extract
  supply, decimals, and whether the mint and freeze authorities are still
  active — the two most dangerous permissions a token issuer can hold, and
  data no price API shows you.
- **Holder concentration** is computed from `getTokenLargestAccounts`
  against the on-chain supply.
- Every token and pool in the report links out to **Solscan / Solana
  Explorer** so the reader can verify the same accounts on-chain.

## What was built, and when

This is a new project, built from scratch during the hackathon window
(1–15 December 2026): the data-gathering pipeline, the scoring rubric, the
CLI agent, the web UI, the local API server, and all documentation were
created for this hackathon. No part is a reskinned template; the only
dependencies are Python's standard library and the public APIs above.

## Screenshots

| | |
|---|---|
| ![Home](screenshots/01-home.png) | Landing + mint input with presets |
| ![Verdict](screenshots/02-jup-verdict.png) | JUP report — verdict, rubric, sourced figures |
| ![Full memo](screenshots/03-jup-full-memo.png) | Full JUP memo page incl. pools, flags, chart |

(Screenshots are real captures of the running app analysing JUP on
3 Dec 2026.)

## Layout

```
agent.py       Core pipeline + CLI agent (stdlib only)
server.py      Static server + /api/report JSON endpoint (stdlib only)
index.html     Web UI          app.js   Browser pipeline + rubric (mirrors agent.py)
style.css      UI styling      .env.example  Optional key/RPC config
SAMPLE_MEMO.md Real JUP memo   examples/     BONK memo + JUP JSON report
DEMO_SCRIPT.md ≤3-minute demo video script
SUBMISSION.md  Superteam submission fields + remaining checklist
```

## Disclaimer

A data summary tool, not financial advice. Scores follow the published
rubric mechanically; always verify the linked sources yourself.

*Data provided by CoinGecko and GeckoTerminal. Powered by CoinGecko.*
