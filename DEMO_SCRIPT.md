# Demo Video Script — Long Tail Due-Diligence Agent (≤ 3 minutes)

Target length: **2:30–2:50**. Record screen at 1080p, browser zoom 110%.
Narration can be read verbatim; timings are guides. Have the app already
running (`python3 server.py`) and a terminal open in the project folder.

| Time | On screen | Narration |
|---|---|---|
| 0:00–0:15 | Landing page, cursor over the mint input | "Every day, Solana traders buy tokens based on a chart and hype — and get rugged by things a chart never shows: a mint authority that can print new supply, one thin pool, a token created yesterday. This is the Long Tail Due-Diligence Agent. It checks all of that, in seconds, and shows its work." |
| 0:15–0:35 | Click the **JUP** preset; data loads | "Give it any Solana mint address. The agent autonomously queries CoinGecko and GeckoTerminal — price, market cap, liquidity, pools, recent trades, thirty days of price history — and reads the token's mint account directly from the Solana blockchain." |
| 0:35–1:05 | Verdict card + rubric table; scroll slowly | "JUP scores 81 out of 100 — a low-risk profile. And this is the important part: the rubric is fixed and published. Liquidity depth, pool age, market size, holder concentration — every component shows the evidence it was scored on. Nothing is a black box." |
| 1:05–1:30 | Key figures panel; hover a few source lines | "Every figure carries its source. Price — GeckoTerminal token endpoint. The 24 and 7-day changes — CoinGecko's coin record, cross-checked against GeckoTerminal's own OHLCV. And down here: mint authority — revoked. Freeze authority — revoked. That was parsed byte-by-byte from the mint account on Solana mainnet. No price site shows you that." |
| 1:30–1:55 | Top pools table + chart; click a Solscan link briefly | "Top pools across Meteora and Orca, each linked to Solscan so you can verify the same account on-chain yourself. And the agent is honest about what it could not verify — holder concentration is rate-limited on the public RPC, so it is scored as unknown and flagged, never guessed." |
| 1:55–2:25 | Switch to terminal: `python3 agent.py BONK --out memo.md`, open the memo | "The same agent runs headless. One command produces a full Markdown due-diligence memo — BONK scores 76 — ready to share in a Discord, a DAO forum, anywhere traders actually make decisions." |
| 2:25–2:50 | Back to the web app, footer visible | "Keyless, open, and built entirely on CoinGecko data and Solana's chain. Before you ape in — run the memo. Data provided by CoinGecko." |

## Recording notes

- Run the JUP analysis once before recording so `/api/report` is warm
  (server caches per mint for 60s); the on-camera run should still be live.
- If a public-API rate limit hits mid-recording, wait 60 seconds and
  re-shoot that segment — do not fake a result.
- End card (optional, 3s): project name + repo URL
  https://github.com/Andysyahputra14/long-tail-due-diligence-agent
