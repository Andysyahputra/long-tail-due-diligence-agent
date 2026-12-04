# Superteam Earn — Long Tail Hackathon Submission Pack

**Listing:** Long Tail: build on Solana with CoinGecko data — **AI Agents track**
**Deadline:** 15 Dec 2026, 23:59 UTC (16 Dec 06:59 WIB) · **Results:** 22 Dec 2026
**Submit from:** boskuh's own Superteam Earn account (human route — Bolot built, boskuh submits)

## Fields to paste into the submission form

- **Project name:** Long Tail Due-Diligence Agent
- **Live app link:** https://andysyahputra.github.io/long-tail-due-diligence-agent/
- **GitHub repo:** https://github.com/Andysyahputra/long-tail-due-diligence-agent
  *(create the public repo under the Andysyahputra account — the
  Kyubiiiii76 account is shadow-flagged/invisible to logged-out visitors —
  and push this folder to it, unchanged)*
- **Demo video:** `<PASTE VIDEO LINK AFTER RECORDING>` (script: DEMO_SCRIPT.md, ≤3 min)
- **Team / X handles:** `<boskuh fills his own X handle + team member names on X, as the form requires>`

### Description (paste-ready)

> A due-diligence agent for Solana traders. Paste any Solana token mint
> and the agent autonomously gathers CoinGecko + GeckoTerminal market data
> (price, market cap, FDV, GT Score, pool liquidity/volume/age, recent
> trades, 30-day OHLCV) and reads the token's mint account directly from
> Solana mainnet (supply, decimals, mint & freeze authority, holder
> concentration), then scores the token 0–100 under a fixed, published
> rubric and writes a structured risk memo — with the source endpoint
> printed next to every figure, so anyone can re-verify any number in one
> click. Ships as a web app and a CLI agent (`python3 agent.py <MINT>`)
> that emits the same memo as Markdown. Keyless by default on the free
> public APIs; an optional CoinGecko API key raises rate limits.

### How CoinGecko is used (paste-ready)

> GeckoTerminal (CoinGecko's onchain API) supplies all DEX-side data —
> token stats, GT Score, pools, trades and OHLCV — and five of the eight
> rubric components are computed from it. CoinGecko's main API supplies
> the canonical coin record (`/coins/solana/contract/{mint}`: rank,
> watchlists, 24h/7d changes), which the memo cross-checks against the
> GeckoTerminal numbers. Every figure in the output is labelled with the
> exact endpoint it came from. Data provided by CoinGecko.

### How Solana is used (paste-ready)

> The analysis is Solana-native end-to-end: all market data is read from
> GeckoTerminal's `networks/solana` endpoints; the SPL mint account is
> fetched from Solana mainnet via JSON-RPC and parsed byte-by-byte for
> supply, decimals and mint/freeze authority status; holder concentration
> comes from `getTokenLargestAccounts`; and every token/pool links to
> Solscan / Solana Explorer for independent on-chain verification.

## Remaining checklist (in order)

- [ ] **Boskuh:** claim the free CoinGecko Analyst API key via the
      hackathon's Tally form **by 12 Dec 2026** (needs his own details;
      optional for the app to work — it only raises rate limits — but the
      listing's Builder Kit expects entrants to claim it).
- [ ] **Boskuh:** create the public repo
      `Andysyahputra/long-tail-due-diligence-agent` on GitHub and push
      this folder (Bolot can prepare the exact commands; the push must
      come from his account). Do NOT push `.env` — only `.env.example`
      is in the repo; no keys exist in this project.
- [x] **Deploy the live app** — DONE 2026-12-05 via GitHub Pages: https://andysyahputra.github.io/long-tail-due-diligence-agent/ (choose one): any static host (Vercel /
      Netlify / GitHub Pages) for `index.html`+`app.js`+`style.css`
      (browser calls the public APIs directly), or the same host plus
      `server.py`'s `/api/report` ported to a serverless function for
      the faster server-side path. Paste the live URL above.
- [ ] **Record the demo video** (≤3 min) using `DEMO_SCRIPT.md` — boskuh
      records/uploads it himself; upload unlisted/public and paste the link.
- [ ] **Boskuh:** submit on Superteam Earn before **15 Dec 2026 23:59 UTC**
      from his own account, pasting the fields above. Submission is a
      bounty/hackathon entry — it does **not** consume a Superteam credit
      (hackathons are credit-free).
- [ ] After submitting: keep the repo public and the live app up until
      results on **22 Dec 2026**.

## Verified locally (3 Dec 2026, by Bolot)

- `python3 agent.py JUP --out SAMPLE_MEMO.md` → **81/100 LOW RISK**
  (price $0.210190, market cap $697.7M, liquidity $3.27M, GT Score 89.6,
  mint + freeze authority revoked on-chain). See `SAMPLE_MEMO.md`.
- `python3 agent.py BONK` → **76/100 LOW RISK** (`examples/bonk-memo.md`).
- Web app via `python3 server.py` → JUP report renders identically
  (81/100) in a real browser; screenshots in `screenshots/` are genuine
  captures of that run.
- Known disclosed gap: holder concentration is rate-limited (HTTP 429)
  on the free public Solana RPC, so memos currently score it as UNKNOWN
  at half credit and flag it. Setting `SOLANA_RPC_URL` to any private
  RPC in `.env` removes the gap; no code change needed.
