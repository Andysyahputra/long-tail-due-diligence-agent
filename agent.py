#!/usr/bin/env python3
"""
Long Tail Due-Diligence Agent — Solana token risk memo from CoinGecko data.

CLI:
    python3 agent.py <SOLANA_MINT_ADDRESS> [--out MEMO.md] [--json REPORT.json]

Keyless by default (CoinGecko public API + GeckoTerminal onchain API +
public Solana RPC). Set COINGECKO_API_KEY (demo or pro) to raise limits.

Every figure in the memo is printed next to the endpoint it came from.
Nothing is estimated silently: unavailable data is labelled "unavailable".
"""
import base64
import json
import os
import struct
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone

GT = "https://api.geckoterminal.com/api/v2"
CG = "https://api.coingecko.com/api/v3"
RPC = os.environ.get("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
CG_KEY = os.environ.get("COINGECKO_API_KEY", "").strip()
CG_KEY_TYPE = os.environ.get("COINGECKO_API_KEY_TYPE", "demo").strip().lower()

PRESETS = {
    "JUP": "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN",
    "BONK": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
    "WIF": "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm",
    "SOL": "So11111111111111111111111111111111111111112",
}


def http_json(url, headers=None, payload=None, timeout=30):
    h = {"Accept": "application/json", "User-Agent": "long-tail-dd-agent/1.0"}
    if headers:
        h.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def cg_headers():
    if not CG_KEY:
        return {}
    if CG_KEY_TYPE == "pro":
        return {"x-cg-pro-api-key": CG_KEY}
    return {"x-cg-demo-api-key": CG_KEY}


def rpc(method, params):
    out = http_json(RPC, payload={"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    if "error" in out:
        raise RuntimeError(f"RPC {method}: {out['error'].get('message')}")
    return out.get("result")


def parse_mint_account(b64):
    """Parse an SPL Token mint account (82 bytes, Tokenkeg layout)."""
    raw = base64.b64decode(b64)
    if len(raw) < 82:
        return {}
    mint_auth_tag = struct.unpack_from("<I", raw, 0)[0]
    supply = struct.unpack_from("<Q", raw, 36)[0]
    decimals = raw[44]
    freeze_tag = struct.unpack_from("<I", raw, 46)[0]
    return {
        "mint_authority_present": mint_auth_tag == 1,
        "freeze_authority_present": freeze_tag == 1,
        "supply_raw": supply,
        "decimals": decimals,
        "supply_ui": supply / (10 ** decimals) if decimals else float(supply),
    }


def gather(mint):
    src = {}
    data = {"mint": mint, "errors": []}

    # --- GeckoTerminal: token core stats ---------------------------------
    try:
        t = http_json(f"{GT}/networks/solana/tokens/{mint}")["data"]["attributes"]
        data["token"] = t
        src["token"] = f"GET {GT}/networks/solana/tokens/{mint}"
    except Exception as e:
        data["errors"].append(f"GeckoTerminal token: {e}")
        data["token"] = {}

    # --- GeckoTerminal: token info (gt_score, links, description) --------
    try:
        info = http_json(f"{GT}/networks/solana/tokens/{mint}/info")["data"]["attributes"]
        data["info"] = info
        src["info"] = f"GET {GT}/networks/solana/tokens/{mint}/info"
    except Exception as e:
        data["info"] = {}
        data["errors"].append(f"GeckoTerminal info: {e}")

    # --- GeckoTerminal: pools --------------------------------------------
    pools = []
    try:
        raw = http_json(f"{GT}/networks/solana/tokens/{mint}/pools?page=1")["data"]
        inc = {}
        # included dexes are not in this payload; dex id is in relationships
        for p in raw:
            a = p["attributes"]
            rel = p.get("relationships", {})
            dex = rel.get("dex", {}).get("data", {}).get("id", "unknown")
            pools.append({
                "address": a["address"], "name": a["name"], "dex": dex,
                "created_at": a.get("pool_created_at"),
                "reserve_usd": float(a.get("reserve_in_usd") or 0),
                "volume_24h": float((a.get("volume_usd") or {}).get("h24") or 0),
                "price_change_24h": float((a.get("price_change_percentage") or {}).get("h24") or 0),
                "txns_24h": (a.get("transactions") or {}).get("h24") or {},
            })
        pools.sort(key=lambda x: x["reserve_usd"], reverse=True)
        src["pools"] = f"GET {GT}/networks/solana/tokens/{mint}/pools"
    except Exception as e:
        data["errors"].append(f"GeckoTerminal pools: {e}")
    data["pools"] = pools

    # --- GeckoTerminal: top pool trades + OHLCV ---------------------------
    if pools:
        top = pools[0]["address"]
        try:
            tr = http_json(f"{GT}/networks/solana/pools/{top}/trades")["data"]
            buys = sum(1 for x in tr if x["attributes"].get("kind") == "buy")
            sells = sum(1 for x in tr if x["attributes"].get("kind") == "sell")
            vol = sum(float(x["attributes"].get("volume_in_usd") or 0) for x in tr)
            data["recent_trades"] = {"count": len(tr), "buys": buys, "sells": sells,
                                     "sample_volume_usd": vol, "pool": top}
            src["trades"] = f"GET {GT}/networks/solana/pools/{top}/trades"
        except Exception as e:
            data["errors"].append(f"GeckoTerminal trades: {e}")
        try:
            oc = http_json(f"{GT}/networks/solana/pools/{top}/ohlcv/day?aggregate=1&limit=30")
            lst = oc["data"]["attributes"]["ohlcv_list"]
            data["ohlcv_list"] = lst
            closes = [row[4] for row in lst]  # API returns newest first
            if len(closes) >= 8:
                data["change_7d_pct"] = (closes[0] / closes[7] - 1) * 100
            data["ohlcv_days"] = len(lst)
            src["ohlcv"] = f"GET {GT}/networks/solana/pools/{top}/ohlcv/day"
        except Exception as e:
            data["errors"].append(f"GeckoTerminal OHLCV: {e}")

    # --- CoinGecko: canonical coin record ---------------------------------
    try:
        cg = http_json(f"{CG}/coins/solana/contract/{mint}", headers=cg_headers())
        md = cg.get("market_data") or {}
        data["coingecko"] = {
            "id": cg.get("id"), "name": cg.get("name"), "symbol": (cg.get("symbol") or "").upper(),
            "market_cap_rank": cg.get("market_cap_rank"),
            "watchlist_users": cg.get("watchlist_portfolio_users"),
            "sentiment_up_pct": cg.get("sentiment_votes_up_percentage"),
            "price_usd": (md.get("current_price") or {}).get("usd"),
            "market_cap_usd": (md.get("market_cap") or {}).get("usd"),
            "total_volume_usd": (md.get("total_volume") or {}).get("usd"),
            "change_24h_pct": md.get("price_change_percentage_24h"),
            "change_7d_pct": md.get("price_change_percentage_7d"),
            "ath_change_pct": md.get("ath_change_percentage", {}).get("usd")
            if isinstance(md.get("ath_change_percentage"), dict) else None,
        }
        src["coingecko"] = f"GET {CG}/coins/solana/contract/{mint}"
    except Exception as e:
        data["coingecko"] = {}
        data["errors"].append(f"CoinGecko coin: {e}")

    # --- Solana RPC: mint account straight from chain ----------------------
    try:
        acct = rpc("getAccountInfo", [mint, {"encoding": "base64"}])
        b64 = acct["value"]["data"][0]
        data["mint_account"] = parse_mint_account(b64)
        data["mint_account"]["owner_program"] = acct["value"]["owner"]
        src["mint_account"] = f"Solana RPC getAccountInfo({mint}) via {RPC}"
    except Exception as e:
        data["mint_account"] = {}
        data["errors"].append(f"Solana RPC mint account: {e}")

    # --- Solana RPC: largest holders (often rate-limited on public RPC) --
    try:
        time.sleep(1)
        largest = rpc("getTokenLargestAccounts", [mint])
        accts = largest["value"]
        supply_ui = (data.get("mint_account") or {}).get("supply_ui")
        amounts = [float(a["uiAmount"] or 0) for a in accts]
        if supply_ui:
            data["holders"] = {
                "top1_pct": amounts[0] / supply_ui * 100 if amounts else None,
                "top10_pct": sum(amounts[:10]) / supply_ui * 100,
                "top20_pct": sum(amounts) / supply_ui * 100,
                "accounts_returned": len(accts),
            }
            src["holders"] = f"Solana RPC getTokenLargestAccounts({mint})"
    except Exception as e:
        data["errors"].append(f"Solana RPC largest accounts (holder concentration unavailable): {e}")

    data["sources"] = src
    data["generated_at"] = datetime.now(timezone.utc).isoformat()
    return data


# --------------------------------------------------------------------------
# Scoring rubric (100 = lowest risk). Each component is printed in the memo.
#   Liquidity depth        0-20   total reserve across top-10 pools
#   Pool diversification   0-10   top pool's share of total liquidity
#   Pool age               0-10   age of the largest pool
#   Market size            0-10   market cap
#   Holder concentration   0-15   top-10 largest accounts share (if available)
#   Authority safety       0-15   mint/freeze authority revoked (from chain)
#   Momentum sanity        0-10   |24h move| — extreme spikes score low
#   GT Score               0-10   GeckoTerminal trust score (if available)
# Unknown components are scored at half credit and explicitly flagged.
# --------------------------------------------------------------------------
def score(d):
    parts, flags, strengths = [], [], []
    t = d.get("token") or {}
    pools = d.get("pools") or []
    total_liq = sum(p["reserve_usd"] for p in pools)
    now = datetime.now(timezone.utc)

    # Liquidity depth
    if total_liq >= 5_000_000: s = 20
    elif total_liq >= 1_000_000: s = 16
    elif total_liq >= 250_000: s = 12
    elif total_liq >= 50_000: s = 7
    elif total_liq > 0: s = 3
    else: s = 0
    parts.append(("Liquidity depth", s, 20, f"${total_liq:,.0f} total reserve, top pools"))
    if total_liq < 250_000 and total_liq > 0:
        flags.append(f"Thin liquidity: only ${total_liq:,.0f} across the top pools — slippage and exit risk are high.")
    if total_liq >= 1_000_000:
        strengths.append(f"Deep liquidity: ${total_liq:,.0f} pooled across the top pools.")

    # Pool diversification
    if pools and total_liq:
        share = pools[0]["reserve_usd"] / total_liq * 100
        s = 10 if share < 40 else 7 if share < 60 else 4 if share < 80 else 2
        parts.append(("Pool diversification", s, 10, f"largest pool holds {share:.1f}% of liquidity"))
        if share >= 80:
            flags.append(f"Liquidity concentrated in a single pool ({share:.1f}%) — one pool draining moves the whole market.")
    else:
        parts.append(("Pool diversification", 0, 10, "no pools found"))

    # Pool age
    if pools and pools[0].get("created_at"):
        created = datetime.fromisoformat(pools[0]["created_at"].replace("Z", "+00:00"))
        age_days = (now - created).days
        s = 10 if age_days >= 365 else 8 if age_days >= 90 else 5 if age_days >= 30 else 2 if age_days >= 7 else 0
        parts.append(("Pool age", s, 10, f"largest pool is {age_days} days old"))
        if age_days < 7:
            flags.append(f"Very new main pool ({age_days} days) — no track record, classic rug window.")
    else:
        parts.append(("Pool age", 5, 10, "pool creation time unavailable (half credit)"))

    # Market size
    mcap = float(t.get("market_cap_usd") or (d.get("coingecko") or {}).get("market_cap_usd") or 0)
    s = 10 if mcap >= 500_000_000 else 8 if mcap >= 100_000_000 else 6 if mcap >= 10_000_000 else 3 if mcap >= 1_000_000 else 1 if mcap > 0 else 0
    parts.append(("Market size", s, 10, f"market cap ${mcap:,.0f}"))

    # Holder concentration
    h = d.get("holders")
    if h and h.get("top10_pct") is not None:
        top10 = h["top10_pct"]
        s = 15 if top10 < 20 else 11 if top10 < 35 else 7 if top10 < 50 else 3 if top10 < 70 else 0
        parts.append(("Holder concentration", s, 15, f"top-10 accounts hold {top10:.1f}% of supply"))
        if top10 >= 50:
            flags.append(f"Extreme holder concentration: top-10 accounts hold {top10:.1f}% of supply.")
        elif top10 < 20:
            strengths.append(f"Well distributed: top-10 accounts hold only {top10:.1f}% of supply.")
    else:
        parts.append(("Holder concentration", 7, 15, "unavailable from public RPC (rate limit) — half credit, flagged"))
        flags.append("Holder concentration could not be verified (public Solana RPC rate-limits getTokenLargestAccounts) — treat distribution as UNKNOWN, not safe.")

    # Authority safety (read directly from the mint account on-chain)
    ma = d.get("mint_account") or {}
    if ma:
        s = 0
        notes = []
        if not ma.get("mint_authority_present"):
            s += 8; notes.append("mint authority revoked (no new supply can be minted)")
            strengths.append("Mint authority is revoked on-chain — supply cannot be inflated by the issuer.")
        else:
            flags.append("Mint authority is STILL ACTIVE on-chain — the issuer can mint new supply at any time.")
        if not ma.get("freeze_authority_present"):
            s += 7; notes.append("freeze authority revoked (issuer cannot freeze your tokens)")
            strengths.append("Freeze authority is revoked on-chain — the issuer cannot freeze holder balances.")
        else:
            flags.append("Freeze authority is STILL ACTIVE on-chain — the issuer can freeze token accounts.")
        parts.append(("Authority safety", s, 15, "; ".join(notes)))
    else:
        parts.append(("Authority safety", 7, 15, "mint account unavailable (half credit)"))

    # Momentum sanity
    chg = None
    if pools:
        chg = pools[0]["price_change_24h"]
    if chg is None and (d.get("coingecko") or {}).get("change_24h_pct") is not None:
        chg = d["coingecko"]["change_24h_pct"]
    if chg is not None:
        a = abs(chg)
        s = 10 if a < 10 else 7 if a < 25 else 4 if a < 50 else 1
        parts.append(("Momentum sanity", s, 10, f"24h price change {chg:+.1f}%"))
        if a >= 50:
            flags.append(f"Extreme 24h move ({chg:+.1f}%) — chasing moves like this is where most retail losses happen.")
    else:
        parts.append(("Momentum sanity", 5, 10, "24h change unavailable (half credit)"))

    # GT Score
    gt = (d.get("info") or {}).get("gt_score")
    if gt is not None:
        s = round(float(gt) / 10)
        parts.append(("GT Score", s, 10, f"GeckoTerminal score {float(gt):.1f}/100"))
        if float(gt) < 40:
            flags.append(f"Low GeckoTerminal trust score ({float(gt):.1f}/100).")
    else:
        parts.append(("GT Score", 5, 10, "gt_score not returned for this token (half credit)"))

    total = sum(p[1] for p in parts)
    verdict = ("LOW RISK profile" if total >= 75 else
               "MODERATE RISK profile" if total >= 55 else
               "HIGH RISK profile" if total >= 35 else
               "EXTREME RISK profile")
    return {"total": total, "verdict": verdict, "parts": parts,
            "flags": flags, "strengths": strengths, "total_liquidity": total_liq}


def fmt(n, dec=2):
    if n is None:
        return "unavailable"
    try:
        return f"{float(n):,.{dec}f}"
    except Exception:
        return str(n)


def memo(d, sc):
    t = d.get("token") or {}
    cg = d.get("coingecko") or {}
    ma = d.get("mint_account") or {}
    src = d.get("sources") or {}
    name = t.get("name") or cg.get("name") or "Unknown token"
    sym = t.get("symbol") or cg.get("symbol") or "?"
    lines = []
    lines.append(f"# Due-Diligence Memo — {name} ({sym})")
    lines.append("")
    lines.append(f"- **Mint:** `{d['mint']}`")
    lines.append(f"- **Generated:** {d['generated_at']} (UTC) by the Long Tail Due-Diligence Agent")
    lines.append(f"- **Verify on explorer:** https://solscan.io/token/{d['mint']} · "
                 f"https://explorer.solana.com/address/{d['mint']}")
    lines.append(f"- **GeckoTerminal page:** https://www.geckoterminal.com/solana/tokens/{d['mint']}")
    lines.append("")
    lines.append(f"## Verdict: {sc['total']}/100 — {sc['verdict']}")
    lines.append("")
    lines.append("| Component | Score | Evidence |")
    lines.append("|---|---|---|")
    for label, s, mx, ev in sc["parts"]:
        lines.append(f"| {label} | {s}/{mx} | {ev} |")
    lines.append("")
    lines.append("## Key figures (source shown for every number)")
    lines.append("")
    lines.append(f"- Price: **${fmt(t.get('price_usd'), 6)}** — `{src.get('token', 'GeckoTerminal token endpoint')}`")
    if cg.get("change_24h_pct") is not None or cg.get("change_7d_pct") is not None:
        lines.append(f"- 24h / 7d change (CoinGecko): **{fmt(cg.get('change_24h_pct'))}% / {fmt(cg.get('change_7d_pct'))}%** — `{src.get('coingecko', '')}`")
    if d.get("change_7d_pct") is not None:
        lines.append(f"- 7d change (GeckoTerminal OHLCV, top pool): **{d['change_7d_pct']:+.2f}%** over {d.get('ohlcv_days')} daily candles — `{src.get('ohlcv', '')}`")
    lines.append(f"- Market cap: **${fmt(t.get('market_cap_usd'), 0)}** · FDV: **${fmt(t.get('fdv_usd'), 0)}** — `{src.get('token', '')}`")
    lines.append(f"- 24h volume (all pools): **${fmt((t.get('volume_usd') or {}).get('h24'), 0)}** — `{src.get('token', '')}`")
    lines.append(f"- Total liquidity (top pools): **${fmt(sc['total_liquidity'], 0)}** — `{src.get('pools', '')}`")
    if cg.get("market_cap_rank"):
        lines.append(f"- CoinGecko market-cap rank: **#{cg['market_cap_rank']}**, watchlisted by **{fmt(cg.get('watchlist_users'), 0)}** users — `{src.get('coingecko', '')}`")
    if ma:
        lines.append(f"- On-chain supply: **{fmt(ma.get('supply_ui'), 0)}** tokens, **{ma.get('decimals')}** decimals — `{src.get('mint_account', '')}`")
        lines.append(f"- Mint authority: **{'ACTIVE' if ma.get('mint_authority_present') else 'REVOKED (none)'}** · "
                     f"Freeze authority: **{'ACTIVE' if ma.get('freeze_authority_present') else 'REVOKED (none)'}** — read from the mint account bytes via `{src.get('mint_account', '')}`")
    h = d.get("holders")
    if h:
        lines.append(f"- Holder concentration: top-1 **{fmt(h.get('top1_pct'))}%**, top-10 **{fmt(h.get('top10_pct'))}%**, top-20 **{fmt(h.get('top20_pct'))}%** of supply — `{src.get('holders', '')}`")
    rt = d.get("recent_trades")
    if rt:
        lines.append(f"- Recent trades in top pool (latest page): **{rt['count']}** trades, **{rt['buys']} buys / {rt['sells']} sells**, sample volume **${fmt(rt['sample_volume_usd'], 0)}** — `{src.get('trades', '')}`")
    lines.append("")
    lines.append("## Top pools")
    lines.append("")
    lines.append("| Pool | DEX | Liquidity (USD) | 24h volume (USD) | 24h change | Created | Explorer |")
    lines.append("|---|---|---|---|---|---|---|")
    for p in d["pools"][:5]:
        lines.append(f"| {p['name']} | {p['dex']} | ${fmt(p['reserve_usd'], 0)} | ${fmt(p['volume_24h'], 0)} | "
                     f"{p['price_change_24h']:+.2f}% | {(p.get('created_at') or '')[:10]} | "
                     f"[Solscan](https://solscan.io/account/{p['address']}) |")
    lines.append("")
    if sc["flags"]:
        lines.append("## Red flags")
        lines.append("")
        for f in sc["flags"]:
            lines.append(f"- 🚩 {f}")
        lines.append("")
    if sc["strengths"]:
        lines.append("## Strengths")
        lines.append("")
        for s in sc["strengths"]:
            lines.append(f"- ✅ {s}")
        lines.append("")
    lines.append("## Narrative")
    lines.append("")
    lines.append(
        f"{name} ({sym}) scores **{sc['total']}/100 ({sc['verdict']})** under a fixed, published rubric: "
        f"liquidity depth, pool diversification and age, market size, holder concentration, on-chain authority "
        f"safety, momentum sanity and the GeckoTerminal trust score. "
        + (f"The main concerns are: {'; '.join(sc['flags'][:2])}" if sc["flags"] else "No major red flags fired under the rubric.")
        + " This memo is a data summary, not financial advice — every figure above links back to the public "
          "CoinGecko / GeckoTerminal endpoint or the Solana RPC call it was read from, so any reader can re-verify it in one click."
    )
    lines.append("")
    if d["errors"]:
        lines.append("## Data gaps (disclosed, never filled in)")
        lines.append("")
        for e in d["errors"]:
            lines.append(f"- {e}")
        lines.append("")
    lines.append("---")
    lines.append("*Data provided by CoinGecko and GeckoTerminal. On-chain data read directly from Solana mainnet via public RPC.*")
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    mint = PRESETS.get(sys.argv[1].upper(), sys.argv[1])
    out, js = None, None
    args = sys.argv[2:]
    for i, a in enumerate(args):
        if a == "--out":
            out = args[i + 1]
        if a == "--json":
            js = args[i + 1]
    d = gather(mint)
    sc = score(d)
    text = memo(d, sc)
    if out:
        with open(out, "w") as f:
            f.write(text)
        print(f"Wrote {out}")
    else:
        print(text)
    if js:
        with open(js, "w") as f:
            json.dump({"data": d, "score": sc}, f, indent=2, default=str)
        print(f"Wrote {js}")


if __name__ == "__main__":
    main()
