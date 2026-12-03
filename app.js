/* Long Tail Due-Diligence Agent — browser edition.
   Same rubric + weights as agent.py. Keyless: GeckoTerminal + CoinGecko
   public APIs (CORS-enabled) and the public Solana RPC, called directly
   from the browser. An optional demo API key can be pasted in localStorage
   under "CG_KEY" — never ship a key in this file. */
const GT = "https://api.geckoterminal.com/api/v2";
const CG = "https://api.coingecko.com/api/v3";
const RPC = "https://api.mainnet-beta.solana.com";
const $ = s => document.querySelector(s);

async function jget(url, opts = {}) {
  const r = await fetch(url, { headers: { "Accept": "application/json" }, ...opts });
  if (!r.ok) throw new Error("HTTP " + r.status + " " + url);
  return r.json();
}
function cgOpts() {
  const k = localStorage.getItem("CG_KEY");
  return k ? { headers: { "Accept": "application/json", "x-cg-demo-api-key": k } } : {};
}
async function rpc(method, params) {
  const out = await jget(RPC, { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }) });
  if (out.error) throw new Error(out.error.message);
  return out.result;
}
function parseMint(b64) {
  const raw = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  const dv = new DataView(raw.buffer);
  const supply = Number(dv.getBigUint64(36, true));
  const decimals = raw[44];
  return { mintAuth: dv.getUint32(0, true) === 1, freezeAuth: dv.getUint32(46, true) === 1,
           supply, decimals, supplyUi: supply / 10 ** decimals };
}
const fmt = (n, d = 2) => n == null || isNaN(n) ? "unavailable" : Number(n).toLocaleString("en-US", { maximumFractionDigits: d, minimumFractionDigits: 0 });

async function gather(mint) {
  const d = { mint, errors: [], sources: {} };
  const [tok, info] = await Promise.allSettled([
    jget(`${GT}/networks/solana/tokens/${mint}`),
    jget(`${GT}/networks/solana/tokens/${mint}/info`)]);
  d.token = tok.status === "fulfilled" ? tok.value.data.attributes : {};
  if (tok.status === "fulfilled") d.sources.token = `GET ${GT}/networks/solana/tokens/${mint}`;
  else d.errors.push("GeckoTerminal token: " + tok.reason.message);
  d.info = info.status === "fulfilled" ? info.value.data.attributes : {};

  try {
    const raw = (await jget(`${GT}/networks/solana/tokens/${mint}/pools?page=1`)).data;
    d.pools = raw.map(p => ({ address: p.attributes.address, name: p.attributes.name,
      dex: p.relationships?.dex?.data?.id || "unknown", created: p.attributes.pool_created_at,
      reserve: +(p.attributes.reserve_in_usd || 0), vol24: +(p.attributes.volume_usd?.h24 || 0),
      chg24: +(p.attributes.price_change_percentage?.h24 || 0) }))
      .sort((a, b) => b.reserve - a.reserve);
    d.sources.pools = `GET ${GT}/networks/solana/tokens/${mint}/pools`;
  } catch (e) { d.pools = []; d.errors.push("GeckoTerminal pools: " + e.message); }

  if (d.pools.length) {
    const top = d.pools[0].address;
    try {
      const tr = (await jget(`${GT}/networks/solana/pools/${top}/trades`)).data;
      d.trades = { count: tr.length,
        buys: tr.filter(x => x.attributes.kind === "buy").length,
        sells: tr.filter(x => x.attributes.kind === "sell").length,
        vol: tr.reduce((s, x) => s + +(x.attributes.volume_in_usd || 0), 0) };
      d.sources.trades = `GET ${GT}/networks/solana/pools/${top}/trades`;
    } catch (e) { d.errors.push("GeckoTerminal trades: " + e.message); }
    try {
      const oc = (await jget(`${GT}/networks/solana/pools/${top}/ohlcv/day?aggregate=1&limit=30`)).data.attributes.ohlcv_list;
      d.ohlcv = oc; // newest first
      if (oc.length >= 8) d.change7d = (oc[0][4] / oc[7][4] - 1) * 100;
      d.sources.ohlcv = `GET ${GT}/networks/solana/pools/${top}/ohlcv/day`;
    } catch (e) { d.errors.push("GeckoTerminal OHLCV: " + e.message); }
  }
  try {
    const cg = await jget(`${CG}/coins/solana/contract/${mint}`, cgOpts());
    const md = cg.market_data || {};
    d.cg = { rank: cg.market_cap_rank, watch: cg.watchlist_portfolio_users,
      chg24: md.price_change_percentage_24h, chg7d: md.price_change_percentage_7d,
      mcap: md.market_cap?.usd };
    d.sources.cg = `GET ${CG}/coins/solana/contract/${mint}`;
  } catch (e) { d.cg = {}; d.errors.push("CoinGecko coin: " + e.message); }

  try {
    const acct = await rpc("getAccountInfo", [mint, { encoding: "base64" }]);
    d.mintAcct = parseMint(acct.value.data[0]);
    d.sources.mint = `Solana RPC getAccountInfo(${mint})`;
  } catch (e) { d.errors.push("Solana RPC mint account: " + e.message); }

  try {
    const largest = await rpc("getTokenLargestAccounts", [mint]);
    const amts = largest.value.map(a => a.uiAmount || 0);
    if (d.mintAcct) d.holders = { top1: amts[0] / d.mintAcct.supplyUi * 100,
      top10: amts.slice(0, 10).reduce((a, b) => a + b, 0) / d.mintAcct.supplyUi * 100,
      top20: amts.reduce((a, b) => a + b, 0) / d.mintAcct.supplyUi * 100 };
    d.sources.holders = `Solana RPC getTokenLargestAccounts(${mint})`;
  } catch (e) { d.errors.push("Holder concentration unavailable (public RPC rate limit): " + e.message); }
  return d;
}

/* Rubric identical to agent.py — 100 = lowest risk. */
function score(d) {
  const parts = [], flags = [], strengths = [];
  const pools = d.pools || [], totalLiq = pools.reduce((s, p) => s + p.reserve, 0);
  let s = totalLiq >= 5e6 ? 20 : totalLiq >= 1e6 ? 16 : totalLiq >= 250e3 ? 12 : totalLiq >= 5e4 ? 7 : totalLiq > 0 ? 3 : 0;
  parts.push(["Liquidity depth", s, 20, `$${fmt(totalLiq, 0)} total reserve, top pools`]);
  if (totalLiq > 0 && totalLiq < 250e3) flags.push(`Thin liquidity: only $${fmt(totalLiq, 0)} across the top pools — slippage and exit risk are high.`);
  if (totalLiq >= 1e6) strengths.push(`Deep liquidity: $${fmt(totalLiq, 0)} pooled across the top pools.`);
  if (pools.length && totalLiq) {
    const share = pools[0].reserve / totalLiq * 100;
    s = share < 40 ? 10 : share < 60 ? 7 : share < 80 ? 4 : 2;
    parts.push(["Pool diversification", s, 10, `largest pool holds ${share.toFixed(1)}% of liquidity`]);
    if (share >= 80) flags.push(`Liquidity concentrated in a single pool (${share.toFixed(1)}%).`);
  } else parts.push(["Pool diversification", 0, 10, "no pools found"]);
  if (pools.length && pools[0].created) {
    const age = Math.floor((Date.now() - new Date(pools[0].created)) / 864e5);
    s = age >= 365 ? 10 : age >= 90 ? 8 : age >= 30 ? 5 : age >= 7 ? 2 : 0;
    parts.push(["Pool age", s, 10, `largest pool is ${age} days old`]);
    if (age < 7) flags.push(`Very new main pool (${age} days) — classic rug window.`);
  } else parts.push(["Pool age", 5, 10, "pool creation time unavailable (half credit)"]);
  const mcap = +(d.token.market_cap_usd || d.cg?.mcap || 0);
  s = mcap >= 5e8 ? 10 : mcap >= 1e8 ? 8 : mcap >= 1e7 ? 6 : mcap >= 1e6 ? 3 : mcap > 0 ? 1 : 0;
  parts.push(["Market size", s, 10, `market cap $${fmt(mcap, 0)}`]);
  if (d.holders) {
    const t10 = d.holders.top10;
    s = t10 < 20 ? 15 : t10 < 35 ? 11 : t10 < 50 ? 7 : t10 < 70 ? 3 : 0;
    parts.push(["Holder concentration", s, 15, `top-10 accounts hold ${t10.toFixed(1)}% of supply`]);
    if (t10 >= 50) flags.push(`Extreme holder concentration: top-10 accounts hold ${t10.toFixed(1)}% of supply.`);
    if (t10 < 20) strengths.push(`Well distributed: top-10 accounts hold only ${t10.toFixed(1)}% of supply.`);
  } else {
    parts.push(["Holder concentration", 7, 15, "unavailable from public RPC (rate limit) — half credit, flagged"]);
    flags.push("Holder concentration could not be verified (public Solana RPC rate-limits getTokenLargestAccounts) — treat distribution as UNKNOWN, not safe.");
  }
  if (d.mintAcct) {
    s = 0; const notes = [];
    if (!d.mintAcct.mintAuth) { s += 8; notes.push("mint authority revoked"); strengths.push("Mint authority is revoked on-chain — supply cannot be inflated by the issuer."); }
    else flags.push("Mint authority is STILL ACTIVE on-chain — the issuer can mint new supply at any time.");
    if (!d.mintAcct.freezeAuth) { s += 7; notes.push("freeze authority revoked"); strengths.push("Freeze authority is revoked on-chain — the issuer cannot freeze holder balances."); }
    else flags.push("Freeze authority is STILL ACTIVE on-chain — the issuer can freeze token accounts.");
    parts.push(["Authority safety", s, 15, notes.join("; ") || "both authorities active"]);
  } else parts.push(["Authority safety", 7, 15, "mint account unavailable (half credit)"]);
  const chg = pools.length ? pools[0].chg24 : d.cg?.chg24;
  if (chg != null) {
    const a = Math.abs(chg);
    s = a < 10 ? 10 : a < 25 ? 7 : a < 50 ? 4 : 1;
    parts.push(["Momentum sanity", s, 10, `24h price change ${chg >= 0 ? "+" : ""}${chg.toFixed(1)}%`]);
    if (a >= 50) flags.push(`Extreme 24h move (${chg.toFixed(1)}%) — chasing moves like this is where most retail losses happen.`);
  } else parts.push(["Momentum sanity", 5, 10, "24h change unavailable (half credit)"]);
  const gt = d.info?.gt_score;
  if (gt != null) {
    parts.push(["GT Score", Math.round(gt / 10), 10, `GeckoTerminal score ${(+gt).toFixed(1)}/100`]);
    if (gt < 40) flags.push(`Low GeckoTerminal trust score (${(+gt).toFixed(1)}/100).`);
  } else parts.push(["GT Score", 5, 10, "gt_score not returned for this token (half credit)"]);
  const total = parts.reduce((a, p) => a + p[1], 0);
  const verdict = total >= 75 ? "LOW RISK profile" : total >= 55 ? "MODERATE RISK profile" : total >= 35 ? "HIGH RISK profile" : "EXTREME RISK profile";
  return { total, verdict, parts, flags, strengths, totalLiq };
}

function drawChart(ohlcv) {
  const c = $("#chart"), ctx = c.getContext("2d");
  ctx.clearRect(0, 0, c.width, c.height);
  if (!ohlcv || !ohlcv.length) return;
  const closes = ohlcv.map(r => r[4]).reverse();
  const min = Math.min(...closes), max = Math.max(...closes), pad = (max - min) * 0.1 || 1;
  ctx.beginPath();
  closes.forEach((v, i) => {
    const x = 8 + i * (c.width - 16) / (closes.length - 1);
    const y = c.height - 12 - (v - min + pad) / (max - min + 2 * pad) * (c.height - 24);
    i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
  });
  ctx.strokeStyle = "#7c5cff"; ctx.lineWidth = 2; ctx.stroke();
  $("#chart-src").textContent = "Source: " + (window._lastSources?.ohlcv || "GeckoTerminal OHLCV");
}

/* Adapter: shape the server-side report (agent.py via /api/report)
   into the same object the direct-browser gather() returns. */
function adapt(rep) {
  const r = rep.data, d = { mint: r.mint, errors: r.errors || [], sources: r.sources || {} };
  d.token = r.token || {}; d.info = r.info || {};
  d.pools = (r.pools || []).map(p => ({ address: p.address, name: p.name, dex: p.dex,
    created: p.created_at, reserve: p.reserve_usd, vol24: p.volume_24h, chg24: p.price_change_24h }));
  if (r.recent_trades) d.trades = { count: r.recent_trades.count, buys: r.recent_trades.buys,
    sells: r.recent_trades.sells, vol: r.recent_trades.sample_volume_usd };
  d.ohlcv = r.ohlcv_list || null; d.change7d = r.change_7d_pct;
  const cg = r.coingecko || {};
  d.cg = { rank: cg.market_cap_rank, watch: cg.watchlist_users, chg24: cg.change_24h_pct,
           chg7d: cg.change_7d_pct, mcap: cg.market_cap_usd };
  const ma = r.mint_account || {};
  if (ma.supply_ui != null) d.mintAcct = { mintAuth: ma.mint_authority_present,
    freezeAuth: ma.freeze_authority_present, supplyUi: ma.supply_ui, decimals: ma.decimals };
  if (r.holders) d.holders = { top1: r.holders.top1_pct, top10: r.holders.top10_pct, top20: r.holders.top20_pct };
  const s = rep.score || {};
  d._serverScore = s.total != null ? { total: s.total, verdict: s.verdict, parts: s.parts,
    flags: s.flags, strengths: s.strengths, totalLiq: s.total_liquidity } : null;
  return d;
}

async function run(mint) {
  $("#status").textContent = "Agent is gathering data from CoinGecko, GeckoTerminal and Solana RPC…";
  $("#result").classList.add("hidden");
  try {
    let d, sc;
    try {
      const rep = await jget(`/api/report?mint=${encodeURIComponent(mint)}`);
      d = adapt(rep); sc = d._serverScore || score(d);
    } catch (e) {           /* static hosting: no local API — go direct */
      d = await gather(mint); sc = score(d);
    }
    window._lastSources = d.sources;
    const name = d.token.name || "Unknown token", sym = d.token.symbol || "?";
    $("#v-title").textContent = `${name} (${sym}) — ${sc.verdict}`;
    $("#v-score").textContent = sc.total;
    $("#v-label").textContent = "risk score / 100 (higher = safer)";
    $("#v-links").innerHTML =
      `Mint: <code>${mint}</code><br>` +
      `<a target="_blank" href="https://solscan.io/token/${mint}">Verify on Solscan</a> · ` +
      `<a target="_blank" href="https://explorer.solana.com/address/${mint}">Solana Explorer</a> · ` +
      `<a target="_blank" href="https://www.geckoterminal.com/solana/tokens/${mint}">GeckoTerminal</a>`;
    $("#rubric tbody").innerHTML = sc.parts.map(p =>
      `<tr><td>${p[0]}</td><td><b>${p[1]}/${p[2]}</b></td><td>${p[3]}</td></tr>`).join("");
    const figs = [];
    const F = (label, val, src) => figs.push(`<li><b>${label}:</b> ${val}<span class="src">${src || ""}</span></li>`);
    F("Price", "$" + fmt(d.token.price_usd, 6), d.sources.token);
    if (d.cg?.chg24 != null) F("24h / 7d change (CoinGecko)", `${fmt(d.cg.chg24)}% / ${fmt(d.cg.chg7d)}%`, d.sources.cg);
    if (d.change7d != null) F("7d change (GT OHLCV, top pool)", `${d.change7d >= 0 ? "+" : ""}${d.change7d.toFixed(2)}%`, d.sources.ohlcv);
    F("Market cap / FDV", `$${fmt(d.token.market_cap_usd, 0)} / $${fmt(d.token.fdv_usd, 0)}`, d.sources.token);
    F("24h volume (all pools)", "$" + fmt(d.token.volume_usd?.h24, 0), d.sources.token);
    F("Total liquidity (top pools)", "$" + fmt(sc.totalLiq, 0), d.sources.pools);
    if (d.cg?.rank) F("CoinGecko rank / watchlists", `#${d.cg.rank} / ${fmt(d.cg.watch, 0)} users`, d.sources.cg);
    if (d.mintAcct) {
      F("On-chain supply / decimals", `${fmt(d.mintAcct.supplyUi, 0)} / ${d.mintAcct.decimals}`, d.sources.mint);
      F("Mint / freeze authority", `${d.mintAcct.mintAuth ? "ACTIVE ⚠️" : "REVOKED ✅"} / ${d.mintAcct.freezeAuth ? "ACTIVE ⚠️" : "REVOKED ✅"} (read from mint account bytes)`, d.sources.mint);
    }
    if (d.holders) F("Holder concentration (top-1 / top-10 / top-20)", `${fmt(d.holders.top1)}% / ${fmt(d.holders.top10)}% / ${fmt(d.holders.top20)}%`, d.sources.holders);
    if (d.trades) F("Recent trades, top pool (latest page)", `${d.trades.count} trades — ${d.trades.buys} buys / ${d.trades.sells} sells, $${fmt(d.trades.vol, 0)} sample volume`, d.sources.trades);
    $("#figures").innerHTML = figs.join("");
    $("#pools tbody").innerHTML = (d.pools || []).slice(0, 5).map(p =>
      `<tr><td>${p.name}</td><td>${p.dex}</td><td>$${fmt(p.reserve, 0)}</td><td>$${fmt(p.vol24, 0)}</td>` +
      `<td>${p.chg24 >= 0 ? "+" : ""}${p.chg24.toFixed(2)}%</td><td>${(p.created || "").slice(0, 10)}</td>` +
      `<td><a target="_blank" href="https://solscan.io/account/${p.address}">Solscan</a></td></tr>`).join("");
    $("#flags").innerHTML = sc.flags.map(f => `<li>${f}</li>`).join("") || "<li>None fired under the rubric.</li>";
    $("#strengths").innerHTML = sc.strengths.map(f => `<li>${f}</li>`).join("") || "<li>None recorded.</li>";
    $("#narrative").textContent =
      `${name} (${sym}) scores ${sc.total}/100 (${sc.verdict}) under a fixed, published rubric: liquidity depth, pool diversification and age, market size, holder concentration, on-chain authority safety, momentum sanity and the GeckoTerminal trust score. ` +
      (sc.flags.length ? "Main concerns: " + sc.flags.slice(0, 2).join("; ") : "No major red flags fired under the rubric.");
    drawChart(d.ohlcv);
    $("#result").classList.remove("hidden");
    $("#status").textContent = d.errors.length ? "Done, with disclosed data gaps: " + d.errors.join(" · ") : "Done — all data sources responded.";
  } catch (e) {
    $("#status").textContent = "Failed: " + e.message + " (public APIs are rate-limited; wait a minute and retry)";
  }
}
$("#run").addEventListener("click", () => { const m = $("#mint").value.trim(); if (m) run(m); });
document.querySelectorAll(".presets button").forEach(b =>
  b.addEventListener("click", () => { $("#mint").value = b.dataset.mint; run(b.dataset.mint); }));
