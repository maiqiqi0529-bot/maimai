#!/usr/bin/env python3
"""
CFTC positioning fetcher for 华尔街虾虾.

This is the conversation-ready version of the old HTML report. It keeps the
full CFTC/yfinance analysis logic, but writes JSON and Markdown tables that
华尔街虾虾 can read and paste into a chat instead of opening an HTML file.
"""

from __future__ import annotations

import argparse
import json
import os
import time
import warnings
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import requests
import yfinance as yf

warnings.filterwarnings("ignore")

CFTC_TFF_URL = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
CFTC_DISAGG_URL = "https://publicreporting.cftc.gov/resource/72hh-3qpy.json"
LOOKBACK_DAYS = 1200
ZSCORE_WINDOW = 156

TFF_CONTRACTS = [
 {"name": "标普500", "cftc": "E-MINI S&P 500 -", "section": "股指", "yf": "^GSPC"},
 {"name": "纳斯达克100", "cftc": "NASDAQ MINI", "section": "股指", "yf": "^NDX"},
 {"name": "罗素2000", "cftc": "RUSSELL E-MINI", "section": "股指", "yf": "^RUT"},
 {"name": "MSCI新兴市场", "cftc": "MSCI EM INDEX", "section": "股指", "yf": "EEM"},
 {"name": "MSCI发达市场", "cftc": "MSCI EAFE", "section": "股指", "yf": "EFA"},
 {"name": "日经225", "cftc": "NIKKEI STOCK AVERAGE", "section": "股指", "yf": "^N225"},
 {"name": "2年期美债", "cftc": "UST 2Y NOTE", "section": "债券", "yf": "ZT=F"},
 {"name": "10年期美债", "cftc": "UST 10Y NOTE", "section": "债券", "yf": "ZN=F"},
 {"name": "超长期美债", "cftc": "ULTRA UST BOND", "section": "债券", "yf": "UB=F"},
 {"name": "联邦基金", "cftc": "FED FUNDS", "section": "利率", "yf": "ZQ=F"},
 {"name": "欧元/美元", "cftc": "EURO FX - CHICAGO", "section": "外汇/加密", "yf": "EURUSD=X"},
 {"name": "英镑/美元", "cftc": "BRITISH POUND", "section": "外汇/加密", "yf": "GBPUSD=X"},
 {"name": "日元/美元", "cftc": "JAPANESE YEN", "section": "外汇/加密", "yf": "JPYUSD=X"},
 {"name": "澳元/美元", "cftc": "AUSTRALIAN DOLLAR", "section": "外汇/加密", "yf": "AUDUSD=X"},
 {"name": "比特币", "cftc": "BITCOIN - CHICAGO MERCANTILE", "section": "外汇/加密", "yf": "BTC-USD"},
]

DISAGG_CONTRACTS = [
 {"name": "WTI原油", "cftc": "WTI-PHYSICAL", "section": "能源", "yf": "CL=F"},
 {"name": "天然气", "cftc": "NAT GAS NYME", "section": "能源", "yf": "NG=F"},
 {"name": "铜", "cftc": "COPPER- #1", "section": "金属", "yf": "HG=F"},
 {"name": "黄金", "cftc": "GOLD - COMMODITY", "section": "金属", "yf": "GC=F"},
 {"name": "白银", "cftc": "SILVER - COMMODITY", "section": "金属", "yf": "SI=F"},
 {"name": "玉米", "cftc": "CORN - CHICAGO", "section": "农产品", "yf": "ZC=F"},
]


def fetch_cftc(endpoint: str, start_date: str, limit: int = 50000) -> pd.DataFrame:
 """Fetch CFTC Socrata data with basic retry handling."""
 params = {
 "$where": f"report_date_as_yyyy_mm_dd >= '{start_date}'",
 "$limit": limit,
 "$order": "report_date_as_yyyy_mm_dd ASC",
 }
 for attempt in range(3):
  try:
   resp = requests.get(endpoint, params=params, timeout=120)
   resp.raise_for_status()
   break
  except (requests.exceptions.SSLError, requests.exceptions.ConnectionError):
   if attempt < 2:
    print(f" [retry {attempt + 1}] connection error, retrying in 3s...")
    time.sleep(3)
   else:
    raise

 df = pd.DataFrame(resp.json())
 if df.empty:
  return df

 skip_cols = {
 "market_and_exchange_names",
 "report_date_as_yyyy_mm_dd",
 "cftc_contract_market_code",
 "cftc_market_code",
 "cftc_commodity_code",
 "cftc_region_code",
 "cftc_subgroup_code",
 "contract_market_name",
 "contract_units",
 "futonly_or_combined",
 "id",
 "commodity",
 "commodity_group_name",
 "commodity_name",
 "commodity_subgroup_name",
 "report_date_as_mm_dd_yyyy",
 "yyyy_report_week_ww",
 }
 for col in df.columns:
  if col not in skip_cols:
   df[col] = pd.to_numeric(df[col], errors="coerce")

 df["report_date"] = pd.to_datetime(df["report_date_as_yyyy_mm_dd"])
 return df


def match_cftc(df: pd.DataFrame, search_pattern: str | None) -> pd.DataFrame | None:
 """Match a contract by CFTC market name, keeping the most liquid match."""
 if search_pattern is None:
  return None
 names_upper = df["market_and_exchange_names"].str.upper()
 pattern_upper = search_pattern.upper()

 mask = names_upper == pattern_upper
 if not mask.any():
  mask = names_upper.str.startswith(pattern_upper, na=False)
 if not mask.any():
  mask = df["market_and_exchange_names"].str.contains(search_pattern, case=False, na=False)

 matched = df[mask].copy()
 if matched.empty:
  return None

 if matched["market_and_exchange_names"].nunique() > 1:
  names = matched["market_and_exchange_names"].unique()
  for name in names:
   if "Consolidated" in name:
    matched = matched[matched["market_and_exchange_names"] == name]
    break
  else:
   avg_oi = matched.groupby("market_and_exchange_names")["open_interest_all"].mean()
   matched = matched[matched["market_and_exchange_names"] == avg_oi.idxmax()]

 if (
  "cftc_contract_market_code" in matched.columns
  and matched["cftc_contract_market_code"].nunique() > 1
 ):
  avg_oi = matched.groupby("cftc_contract_market_code")["open_interest_all"].mean()
  matched = matched[matched["cftc_contract_market_code"] == avg_oi.idxmax()]

 return matched.sort_values("report_date").reset_index(drop=True)


def calc_zscore(series: pd.Series, window: int = ZSCORE_WINDOW) -> float:
 s = series.dropna()
 if len(s) < 10:
  return np.nan
 tail = s.tail(window)
 mean, std = tail.mean(), tail.std()
 if std == 0 or np.isnan(std):
  return 0.0
 return round(float((s.iloc[-1] - mean) / std), 1)


def calc_change_zscore(series: pd.Series, window: int = ZSCORE_WINDOW) -> float:
 changes = series.diff().dropna()
 if len(changes) < 10:
  return np.nan
 tail = changes.tail(window)
 mean, std = tail.mean(), tail.std()
 if std == 0 or np.isnan(std):
  return 0.0
 return round(float((changes.iloc[-1] - mean) / std), 1)


def flow_state(z_dlong: float, z_dshort: float) -> str:
 """Classify weekly long/short changes into a flow state."""
 if np.isnan(z_dlong) or np.isnan(z_dshort):
  return ""
 zl, zs = float(z_dlong), float(z_dshort)

 if zl >= 0.8 and zs <= -0.8:
  return "多头挤压"
 if zl <= -0.8 and zs >= 0.8:
  return "空头施压"
 if zl >= 0.8 and zs >= 0.8:
  return "多空双增"
 if zl <= -0.8 and zs <= -0.8:
  return "多空双减"
 if zl >= 0.8 and abs(zs) < 0.5:
  return "多头建仓"
 if zs <= -0.8 and abs(zl) < 0.5:
  return "空头回补"
 if zs >= 0.8 and abs(zl) < 0.5:
  return "空头建仓"
 if zl <= -0.8 and abs(zs) < 0.5:
  return "多头平仓"
 return ""


def crowding_label(net_z: float, long_z: float, short_z: float) -> str:
 """Crowding uses net/long/short z-scores, matching the old HTML report."""
 nz = 0.0 if np.isnan(net_z) else float(net_z)
 lz = 0.0 if np.isnan(long_z) else float(long_z)
 sz = 0.0 if np.isnan(short_z) else float(short_z)

 if nz >= 2.0 or lz >= 2.0:
  return "极端多头" if nz >= 2.75 or lz >= 2.75 else "拥挤多头"
 if nz <= -2.0 or sz >= 2.0:
  return "极端空头" if nz <= -2.75 or sz >= 2.75 else "拥挤空头"
 return ""


def is_divergence(flow: str, price_chg: float | None) -> bool:
 """Flag flow/price divergence during the CFTC Tue-to-Tue report period."""
 if not flow or price_chg is None or np.isnan(price_chg):
  return False
 bull = {"多头建仓", "空头回补", "多头挤压"}
 bear = {"空头建仓", "多头平仓", "空头施压"}
 if flow in bull and price_chg < -0.05:
  return True
 if flow in bear and price_chg > 0.05:
  return True
 return False


def position_group(matched: pd.DataFrame, long_col: str, short_col: str) -> dict:
 """Calculate net/long/short position, z-score and weekly change."""
 long_s = matched[long_col].fillna(0)
 short_s = matched[short_col].fillna(0)
 net_s = long_s - short_s
 oi = matched["open_interest_all"].fillna(0).replace(0, np.nan)

 long_oi = long_s / oi
 short_oi = short_s / oi
 net_oi = net_s / oi

 z_dlong = calc_change_zscore(long_s)
 z_dshort = calc_change_zscore(short_s)
 latest_long = float(long_s.iloc[-1])
 latest_short = float(short_s.iloc[-1])
 latest_net = latest_long - latest_short

 net_z = calc_zscore(net_oi)
 long_z = calc_zscore(long_oi)
 short_z = calc_zscore(short_oi)
 flow = flow_state(z_dlong, z_dshort)

 return {
 "net": int(latest_net),
 "net_z": net_z,
 "net_ww": int(net_s.diff().iloc[-1]) if len(net_s) > 1 else 0,
 "net_ww_z": calc_change_zscore(net_s),
 "long": int(latest_long),
 "long_z": long_z,
 "long_ww": int(long_s.diff().iloc[-1]) if len(long_s) > 1 else 0,
 "long_ww_z": z_dlong,
 "short": int(latest_short),
 "short_z": short_z,
 "short_ww": int(short_s.diff().iloc[-1]) if len(short_s) > 1 else 0,
 "short_ww_z": z_dshort,
 "flow_state": flow,
 "crowding": crowding_label(net_z, long_z, short_z),
 }


def fetch_tue_tue_returns(contracts: list[dict], cftc_date: str) -> dict:
 """Fetch Tue-to-Tue price changes for the CFTC reporting week."""
 results = {}
 tue_end = pd.Timestamp(cftc_date)
 tue_start = tue_end - timedelta(days=7)
 fetch_start = (tue_start - timedelta(days=5)).strftime("%Y-%m-%d")
 fetch_end = (tue_end + timedelta(days=3)).strftime("%Y-%m-%d")

 tickers = {c["name"]: c.get("yf") for c in contracts if c.get("yf")}
 for name, ticker in tickers.items():
  for attempt in range(3):
   try:
    data = yf.download(ticker, start=fetch_start, end=fetch_end, interval="1d", progress=False)
    if data is None or len(data) < 2:
     break
    if isinstance(data.columns, pd.MultiIndex):
     close = data[("Close", ticker)]
    else:
     close = data["Close"]
    close = close.dropna()
    px_end = close[close.index <= tue_end]
    px_start = close[close.index <= tue_start]
    if len(px_end) > 0 and len(px_start) > 0:
     p1 = float(px_start.iloc[-1])
     p2 = float(px_end.iloc[-1])
     results[name] = {
     "ret": round((p2 / p1 - 1) * 100, 2),
     "ticker": ticker,
     "date_start": px_start.index[-1].strftime("%Y-%m-%d"),
     "date_end": px_end.index[-1].strftime("%Y-%m-%d"),
     "px_start": p1,
     "px_end": p2,
     }
     break
   except Exception:
    if attempt < 2:
     time.sleep(2)
 return results


def build_rows(
 df: pd.DataFrame,
 contracts: list[dict],
 long_col: str,
 short_col: str,
 report_type: str,
 price_data: dict | None = None,
) -> list[dict]:
 rows = []
 for contract in contracts:
  matched = match_cftc(df, contract["cftc"])
  if matched is None or matched.empty:
   continue

  row = position_group(matched, long_col, short_col)
  row["asset"] = contract["name"]
  row["section"] = contract["section"]
  row["report_type"] = report_type
  pd_info = price_data.get(contract["name"]) if price_data else None
  row["price_chg"] = pd_info["ret"] if pd_info else None
  row["price_ticker"] = pd_info["ticker"] if pd_info else contract.get("yf")
  row["price_start_date"] = pd_info["date_start"] if pd_info else None
  row["price_end_date"] = pd_info["date_end"] if pd_info else None
  row["divergence"] = is_divergence(row["flow_state"], row["price_chg"])
  rows.append(row)
 return rows


def fmt_int(value: int | float | None) -> str:
 if value is None or (isinstance(value, float) and np.isnan(value)):
  return "—"
 return f"{int(value):,}"


def fmt_z(value: int | float | None) -> str:
 if value is None or (isinstance(value, float) and np.isnan(value)):
  return "—"
 return f"{float(value):.1f}"


def fmt_pct(value: int | float | None) -> str:
 if value is None or (isinstance(value, float) and np.isnan(value)):
  return "—"
 return f"{float(value):+.1f}%"


def fmt_change(value: int | float | None, z_value: int | float | None) -> str:
 if value is None or (isinstance(value, float) and np.isnan(value)):
  return "—"
 z = fmt_z(z_value)
 return f"{fmt_int(value)} ({z}z)" if z != "—" else fmt_int(value)


def signal_rank(row: dict) -> tuple:
 max_abs_z = max(
 abs(float(row[z])) for z in ("net_z", "long_z", "short_z") if not np.isnan(row[z])
 )
 return (
 1 if "极端" in row["crowding"] else 0,
 1 if row["crowding"] else 0,
 1 if row["divergence"] else 0,
 1 if row["flow_state"] else 0,
 max_abs_z,
 )


def top_signal_rows(rows: list[dict], limit: int = 8) -> list[dict]:
 signals = [r for r in rows if r["crowding"] or r["divergence"] or r["flow_state"]]
 return sorted(signals, key=signal_rank, reverse=True)[:limit]


def signal_line(row: dict) -> str:
 tags = []
 if row["crowding"]:
  tags.append(row["crowding"])
 if row["divergence"]:
  tags.append("价格背离")
 if row["flow_state"]:
  tags.append(row["flow_state"])
 tag_text = " / ".join(tags) if tags else "无特殊信号"
 return (
 f"- {row['asset']}：{tag_text}；同期涨跌 {fmt_pct(row['price_chg'])}，"
 f"净持仓 {fmt_int(row['net'])}，净z {fmt_z(row['net_z'])}，"
 f"净周变 {fmt_change(row['net_ww'], row['net_ww_z'])}"
 )


def append_table(md: list[str], title: str, rows: list[dict]) -> None:
 md.append(f"## {title}")
 md.append("| 分组 | 资产 | 同期涨跌 | 净持仓 | 净z | 净周变 | 多头 | 多z | 多周变 | 空头 | 空z | 空周变 | 动作 | 拥挤度 | 背离 |")
 md.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|")
 for row in rows:
  md.append(
  "| "
  f"{row['section']} | {row['asset']} | {fmt_pct(row['price_chg'])} | "
  f"{fmt_int(row['net'])} | {fmt_z(row['net_z'])} | {fmt_change(row['net_ww'], row['net_ww_z'])} | "
  f"{fmt_int(row['long'])} | {fmt_z(row['long_z'])} | {fmt_change(row['long_ww'], row['long_ww_z'])} | "
  f"{fmt_int(row['short'])} | {fmt_z(row['short_z'])} | {fmt_change(row['short_ww'], row['short_ww_z'])} | "
  f"{row['flow_state'] or '—'} | {row['crowding'] or '—'} | {'是' if row['divergence'] else '—'} |"
  )
 md.append("")


def build_markdown(results: dict) -> str:
 all_rows = results["data"]["tff"] + results["data"]["disagg"]
 top_rows = top_signal_rows(all_rows)

 md = [
 f"# CFTC 持仓多维表 — {results['report_date']}",
 "",
 f"- 生成时间：{results['generated']}",
 "- 数据来源：CFTC Socrata API + yfinance",
 "- 口径：TFF 使用 Leveraged Funds；Disaggregated COT 使用 Managed Money",
 "- z-score：基于 156 周窗口；周变化括号内为变化本身的 z-score",
 "- 同期涨跌：CFTC 报告期 Tue→Tue 价格变动",
 "",
 ]

 md.append("## 重点信号")
 if top_rows:
  md.extend(signal_line(row) for row in top_rows)
 else:
  md.append("- 本期没有极端拥挤、明显背离或显著 flow state。")
 md.append("")

 append_table(md, "杠杆基金 Leveraged Funds（TFF）", results["data"]["tff"])
 append_table(md, "管理资金 Managed Money（Disaggregated COT）", results["data"]["disagg"])

 md.extend(
 [
 "## 判读规则",
 "- 拥挤度：net/long/short z 任一达到 2.0 视为拥挤，达到 2.75 视为极端。",
 "- 价格背离：看多资金动作但价格下跌，或看空资金动作但价格上涨。",
 "- 动作：由多头和空头周变化 z-score 判断，包括多头建仓/平仓、空头建仓/回补、多头挤压/空头施压、多空双增/双减。",
 "- MSCI 新兴/发达市场同期涨跌使用 EEM/EFA 作为 ETF 代理。",
 ]
 )
 return "\n".join(md) + "\n"


def sanitize_for_json(value):
 if isinstance(value, dict):
  return {k: sanitize_for_json(v) for k, v in value.items()}
 if isinstance(value, list):
  return [sanitize_for_json(v) for v in value]
 if isinstance(value, (np.integer,)):
  return int(value)
 if isinstance(value, (np.floating,)):
  if np.isnan(value):
   return None
  return float(value)
 if isinstance(value, float) and np.isnan(value):
  return None
 return value


def main() -> None:
 parser = argparse.ArgumentParser(description="Fetch CFTC positioning data and write chat-ready tables.")
 parser.add_argument("--date", help="Use data up to this CFTC report date, e.g. 2026-03-31")
 args = parser.parse_args()

 start_date = (datetime.now() - timedelta(days=LOOKBACK_DAYS)).strftime("%Y-%m-%d")

 print("Fetching CFTC TFF data...")
 df_tff = fetch_cftc(CFTC_TFF_URL, start_date)
 print(f" {len(df_tff)} rows")

 print("Fetching CFTC Disaggregated data...")
 df_disagg = fetch_cftc(CFTC_DISAGG_URL, start_date)
 print(f" {len(df_disagg)} rows")

 if args.date:
  cutoff = pd.Timestamp(args.date)
  df_tff = df_tff[df_tff["report_date"] <= cutoff]
  df_disagg = df_disagg[df_disagg["report_date"] <= cutoff]

 report_date = df_tff["report_date"].max().strftime("%Y-%m-%d") if not df_tff.empty else "N/A"
 print(f"Report date: {report_date}")

 all_contracts = TFF_CONTRACTS + DISAGG_CONTRACTS
 print("Fetching Tue-to-Tue price data...")
 price_data = fetch_tue_tue_returns(all_contracts, report_date)
 print(f" {len(price_data)}/{len([c for c in all_contracts if c.get('yf')])} instruments")

 print("Building positioning tables...")
 tff_rows = build_rows(
 df_tff,
 TFF_CONTRACTS,
 "lev_money_positions_long",
 "lev_money_positions_short",
 "Leveraged Funds",
 price_data,
 )
 disagg_rows = build_rows(
 df_disagg,
 DISAGG_CONTRACTS,
 "m_money_positions_long_all",
 "m_money_positions_short_all",
 "Managed Money",
 price_data,
 )

 results = {
 "report_date": report_date,
 "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
 "lookback_days": LOOKBACK_DAYS,
 "zscore_window_weeks": ZSCORE_WINDOW,
 "data": {
 "tff": tff_rows,
 "disagg": disagg_rows,
 },
 "price_data": price_data,
 }

 os.makedirs("data/cftc", exist_ok=True)
 json_content = json.dumps(sanitize_for_json(results), ensure_ascii=False, indent=2)
 markdown = build_markdown(results)

 json_path = f"data/cftc/{report_date}.json"
 md_path = f"data/cftc/{report_date}.md"
 with open(json_path, "w", encoding="utf-8") as f:
  f.write(json_content)
 with open("data/cftc/latest.json", "w", encoding="utf-8") as f:
  f.write(json_content)
 with open(md_path, "w", encoding="utf-8") as f:
  f.write(markdown)
 with open("data/cftc/latest.md", "w", encoding="utf-8") as f:
  f.write(markdown)

 print(f"Wrote {json_path}")
 print(f"Wrote {md_path}")


if __name__ == "__main__":
 main()
