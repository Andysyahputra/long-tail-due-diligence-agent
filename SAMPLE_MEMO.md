# Due-Diligence Memo — Jupiter (JUP)

- **Mint:** `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- **Generated:** 2026-12-03T12:49:42.491488+00:00 (UTC) by the Long Tail Due-Diligence Agent
- **Verify on explorer:** https://solscan.io/token/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN · https://explorer.solana.com/address/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN
- **GeckoTerminal page:** https://www.geckoterminal.com/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN

## Verdict: 81/100 — LOW RISK profile

| Component | Score | Evidence |
|---|---|---|
| Liquidity depth | 16/20 | $3,264,259 total reserve, top pools |
| Pool diversification | 7/10 | largest pool holds 44.5% of liquidity |
| Pool age | 10/10 | largest pool is 989 days old |
| Market size | 10/10 | market cap $697,697,724 |
| Holder concentration | 7/15 | unavailable from public RPC (rate limit) — half credit, flagged |
| Authority safety | 15/15 | mint authority revoked (no new supply can be minted); freeze authority revoked (issuer cannot freeze your tokens) |
| Momentum sanity | 7/10 | 24h price change -12.9% |
| GT Score | 9/10 | GeckoTerminal score 89.6/100 |

## Key figures (source shown for every number)

- Price: **$0.210190** — `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- 24h / 7d change (CoinGecko): **-12.97% / -10.54%** — `GET https://api.coingecko.com/api/v3/coins/solana/contract/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- 7d change (GeckoTerminal OHLCV, top pool): **-11.25%** over 30 daily candles — `GET https://api.geckoterminal.com/api/v2/networks/solana/pools/C8Gr6AUuq9hEdSYJzoEpNcdjpojPZwqG5MtQbeouNNwg/ohlcv/day`
- Market cap: **$697,697,724** · FDV: **$1,442,214,605** — `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- 24h volume (all pools): **$4,392,983** — `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- Total liquidity (top pools): **$3,264,259** — `GET https://api.geckoterminal.com/api/v2/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/pools`
- CoinGecko market-cap rank: **#78**, watchlisted by **139,008** users — `GET https://api.coingecko.com/api/v3/coins/solana/contract/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`
- On-chain supply: **6,861,485,400** tokens, **6** decimals — `Solana RPC getAccountInfo(JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN) via https://api.mainnet-beta.solana.com`
- Mint authority: **REVOKED (none)** · Freeze authority: **REVOKED (none)** — read from the mint account bytes via `Solana RPC getAccountInfo(JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN) via https://api.mainnet-beta.solana.com`
- Recent trades in top pool (latest page): **300** trades, **123 buys / 177 sells**, sample volume **$293,010** — `GET https://api.geckoterminal.com/api/v2/networks/solana/pools/C8Gr6AUuq9hEdSYJzoEpNcdjpojPZwqG5MtQbeouNNwg/trades`

## Top pools

| Pool | DEX | Liquidity (USD) | 24h volume (USD) | 24h change | Created | Explorer |
|---|---|---|---|---|---|---|
| JUP / SOL | meteora | $1,451,050 | $1,253,093 | -12.91% | 2024-03-19 | [Solscan](https://solscan.io/account/C8Gr6AUuq9hEdSYJzoEpNcdjpojPZwqG5MtQbeouNNwg) |
| JUP / SOL | orca | $430,065 | $1,254,084 | -13.40% | 2026-05-01 | [Solscan](https://solscan.io/account/C1MgLojNLWBKADvu9BHdtgzz1oZX4dZ5zGdGcgvvW8Wz) |
| JUP / JitoSOL | meteora | $315,568 | $66,602 | -12.52% | 2024-03-19 | [Solscan](https://solscan.io/account/2QrWsSWrGvoAqkDC5XSGqjS752RWLaopqAaGrbugSxBL) |
| JUP / USDC | meteora | $198,668 | $259,735 | -13.15% | 2024-05-27 | [Solscan](https://solscan.io/account/HfgjZDmexhFVD28Vkb1NbQwWeXP3uDcVTLPjSGHmRHhL) |
| JUP / bSOL | meteora | $166,078 | $15,282 | -9.39% | 2024-03-19 | [Solscan](https://solscan.io/account/6cDtJkcJKFEsGDhptmgvy3XtbwyRqnW3GoGcmnwVzJ7U) |

## Red flags

- 🚩 Holder concentration could not be verified (public Solana RPC rate-limits getTokenLargestAccounts) — treat distribution as UNKNOWN, not safe.

## Strengths

- ✅ Deep liquidity: $3,264,259 pooled across the top pools.
- ✅ Mint authority is revoked on-chain — supply cannot be inflated by the issuer.
- ✅ Freeze authority is revoked on-chain — the issuer cannot freeze holder balances.

## Narrative

Jupiter (JUP) scores **81/100 (LOW RISK profile)** under a fixed, published rubric: liquidity depth, pool diversification and age, market size, holder concentration, on-chain authority safety, momentum sanity and the GeckoTerminal trust score. The main concerns are: Holder concentration could not be verified (public Solana RPC rate-limits getTokenLargestAccounts) — treat distribution as UNKNOWN, not safe. This memo is a data summary, not financial advice — every figure above links back to the public CoinGecko / GeckoTerminal endpoint or the Solana RPC call it was read from, so any reader can re-verify it in one click.

## Data gaps (disclosed, never filled in)

- Solana RPC largest accounts (holder concentration unavailable): HTTP Error 429: Too Many Requests

---
*Data provided by CoinGecko and GeckoTerminal. On-chain data read directly from Solana mainnet via public RPC.*
