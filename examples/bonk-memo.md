# Due-Diligence Memo — Bonk (Bonk)

- **Mint:** `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- **Generated:** 2026-12-03T12:51:45.436986+00:00 (UTC) by the Long Tail Due-Diligence Agent
- **Verify on explorer:** https://solscan.io/token/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 · https://explorer.solana.com/address/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
- **GeckoTerminal page:** https://www.geckoterminal.com/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263

## Verdict: 76/100 — LOW RISK profile

| Component | Score | Evidence |
|---|---|---|
| Liquidity depth | 12/20 | $734,543 total reserve, top pools |
| Pool diversification | 10/10 | largest pool holds 26.7% of liquidity |
| Pool age | 8/10 | largest pool is 216 days old |
| Market size | 8/10 | market cap $174,427,269 |
| Holder concentration | 7/15 | unavailable from public RPC (rate limit) — half credit, flagged |
| Authority safety | 15/15 | mint authority revoked (no new supply can be minted); freeze authority revoked (issuer cannot freeze your tokens) |
| Momentum sanity | 10/10 | 24h price change -9.6% |
| GT Score | 6/10 | GeckoTerminal score 62.0/100 |

## Key figures (source shown for every number)

- Price: **$0.000002** — `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- 24h / 7d change (CoinGecko): **-9.24% / -10.01%** — `GET https://api.coingecko.com/api/v3/coins/solana/contract/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- 7d change (GeckoTerminal OHLCV, top pool): **-9.04%** over 30 daily candles — `GET https://api.geckoterminal.com/api/v2/networks/solana/pools/5zpyutJu9ee6jFymDGoK7F6S5Kczqtc9FomP3ueKuyA9/ohlcv/day`
- Market cap: **$174,427,269** · FDV: **$174,427,269** — `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- 24h volume (all pools): **$1,336,241** — `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- Total liquidity (top pools): **$734,543** — `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/pools`
- CoinGecko market-cap rank: **#161**, watchlisted by **209,914** users — `GET https://api.coingecko.com/api/v3/coins/solana/contract/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- On-chain supply: **87,994,263,807,040** tokens, **5** decimals — `Solana RPC getAccountInfo(DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263) via https://api.mainnet-beta.solana.com`
- Mint authority: **REVOKED (none)** · Freeze authority: **REVOKED (none)** — read from the mint account bytes via `Solana RPC getAccountInfo(DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263) via https://api.mainnet-beta.solana.com`
- Recent trades in top pool (latest page): **300** trades, **128 buys / 172 sells**, sample volume **$5,385** — `GET https://api.geckoterminal.com/api/v2/networks/solana/pools/5zpyutJu9ee6jFymDGoK7F6S5Kczqtc9FomP3ueKuyA9/trades`

## Top pools

| Pool | DEX | Liquidity (USD) | 24h volume (USD) | 24h change | Created | Explorer |
|---|---|---|---|---|---|---|
| Bonk / SOL | orca | $196,137 | $398,200 | -9.61% | 2026-05-01 | [Solscan](https://solscan.io/account/5zpyutJu9ee6jFymDGoK7F6S5Kczqtc9FomP3ueKuyA9) |
| Bonk / USDC | meteora | $185,343 | $521,804 | -9.06% | 2026-05-01 | [Solscan](https://solscan.io/account/31p1hptjhFo6ZD8oBqkfutNXQKGGPyi7YcEAfsyKW777) |
| Bonk / SOL | orca | $84,268 | $609 | -8.28% | 2023-07-05 | [Solscan](https://solscan.io/account/BqnpCdDLPV2pFdAaLnVidmn3G93RP2p5oRdGEY2sJGez) |
| Bonk / USDC | zerofi | $62,462 | $27,287 | -9.03% | 2026-06-16 | [Solscan](https://solscan.io/account/5Dp922oSaj9rdLHTxZzq1B7QV7KmwY7U7K1JNCRhc45J) |
| Bonk / SOL | orca | $49,874 | $5,108 | -9.15% | 2023-07-05 | [Solscan](https://solscan.io/account/3ne4mWqdYuNiYrYZC9TrA3FcfuFdErghH97vNPbjicr1) |

## Red flags

- 🚩 Holder concentration could not be verified (public Solana RPC rate-limits getTokenLargestAccounts) — treat distribution as UNKNOWN, not safe.

## Strengths

- ✅ Mint authority is revoked on-chain — supply cannot be inflated by the issuer.
- ✅ Freeze authority is revoked on-chain — the issuer cannot freeze holder balances.

## Narrative

Bonk (Bonk) scores **76/100 (LOW RISK profile)** under a fixed, published rubric: liquidity depth, pool diversification and age, market size, holder concentration, on-chain authority safety, momentum sanity and the GeckoTerminal trust score. The main concerns are: Holder concentration could not be verified (public Solana RPC rate-limits getTokenLargestAccounts) — treat distribution as UNKNOWN, not safe. This memo is a data summary, not financial advice — every figure above links back to the public CoinGecko / GeckoTerminal endpoint or the Solana RPC call it was read from, so any reader can re-verify it in one click.

## Data gaps (disclosed, never filled in)

- Solana RPC largest accounts (holder concentration unavailable): HTTP Error 429: Too Many Requests

---
*Data provided by CoinGecko and GeckoTerminal. On-chain data read directly from Solana mainnet via public RPC.*
