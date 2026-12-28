#!/usr/bin/env python3
"""Build data/more.js: the budget and the dollar account year by year, monthly prices and
rupee, oil, central bank lending, trade partners, births and deaths, and IMF forecasts.

Downloads from the IMF data service (api.imf.org, no key needed) and Gapminder's copy of the
World Bank indicators. Figures typed in below come from the report named beside them.

Usage: python3 scripts/build_more.py [cache_dir]
"""
import collections, csv, io, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / ".cache")
CACHE.mkdir(parents=True, exist_ok=True)
API = "https://api.imf.org/external/sdmx/3.0/data/dataflow/%s/+/%s"
PEERS = "LKA IND PAK BGD NPL BTN MDV AFG SGP MYS THA VNM IDN PHL KOR CHN".split()


def get(name, url, *head):
    f = CACHE / name
    if not f.exists():
        subprocess.run(["curl", "-gsfL", "--compressed", "-m", "300", *head, "-o", str(f), url], check=True)
    return list(csv.DictReader(io.StringIO(f.read_text("utf-8-sig"))))


def imf(name, flow, key="LKA.*"):
    return get(name + ".csv", API % (flow, key), "-H", "Accept: text/csv")


def pick(rows, **want):
    """{period: value} for the rows that match"""
    return {r["TIME_PERIOD"]: float(r["OBS_VALUE"]) for r in rows
            if r["OBS_VALUE"] and all(r[k] == v for k, v in want.items())}


out = {}

# ---- The budget. 2000-2023: IMF Government Finance Statistics, budgetary central government.
# 2024 and 2025: IMF Country Report 26/111, table 2a (data from the Sri Lankan authorities).
gfs = imf("soo", "IMF.STA/GFS_SOO")
g = {k: pick(gfs, INDICATOR=k + "_T", SECTOR="S1311B", TYPE_OF_TRANSFORMATION="XDC") for k in
     "G1 G11 G111 G11411 G1142 G115 G2M G24 G21 G22 G25 G26 G27 G28 G31_A".split()}
money_in, money_out = [], []
for y in map(str, range(2000, 2024)):
    v = lambda k: g[k].get(y, 0) / 1e9
    tax = [v("G11411"), v("G111"), v("G1142"), v("G115")]
    money_in.append([round(x) for x in (*tax, v("G11") - sum(tax), v("G1") - v("G11"))])
    money_out.append([round(x) for x in (v("G24"), v("G21"), v("G25") + v("G26") + v("G27") + v("G28"), v("G22"), v("G31_A"))])
    # The parts must add up to the published total. In 2019 the IMF's own parts are Rs 7 billion (0.25%) over it.
    assert abs(sum(money_out[-1]) / v("G2M") - 1) < .006 and min(money_in[-1]) >= 0, y
# order: VAT, income tax, excise, trade taxes, other taxes, everything else (fees, profits, grants)
money_in += [[1310, 1026, 597, 477, 294, 326 + 60], [1747, 1139, 1059, 712, 393, 400 + 36]]
# order: interest, wages, pensions/help/transfers, running costs, building
money_out += [[2272, 1047, 1233, 370, 777], [2501, 1164, 1233, 335, 998]]
weo = imf("weop", "IMF.RES/WEO", "+".join(PEERS) + ".*")
w = lambda c, k: {int(y): v for y, v in pick(weo, COUNTRY=c, INDICATOR=k).items()}
lk = imf("weo", "IMF.RES/WEO")
one = lambda k: {int(y): v for y, v in pick(lk, INDICATOR=k).items() if "-" not in y}
gdp, rev, spend = one("NGDP"), one("GGR"), one("GGX")
out["bud"] = {"from": 2000, "in": money_in, "out": money_out,
              "gdp": [round(gdp[y] / 1e9) for y in range(2000, 2032)],
              "next": [[y, round(rev[y] / 1e9), round(spend[y] / 1e9)] for y in range(2026, 2032)]}

# ---- What the money is spent on (IMF GFS by function). No data for 2020.
cof = imf("cofog", "IMF.STA/GFS_COFOG")
fn = {n: pick(cof, INDICATOR=k + "_T", SECTOR="S1311B", TYPE_OF_TRANSFORMATION="XDC") for n, k in
      {"school": "GF09", "health": "GF07", "army": "GF02"}.items()}
out["what"] = {"from": 2000, **{n: [round(d[str(y)] / 1e9) if d.get(str(y)) else None for y in range(2000, 2024)] for n, d in fn.items()}}

# ---- Dollars in and out, $ million (IMF Balance of Payments)
bop = imf("bop", "IMF.STA/BOP")
b = lambda k, e: pick(bop, INDICATOR=k, BOP_ACCOUNTING_ENTRY=e, UNIT="USD", FREQUENCY="A")
gx, gm, sx, sm = b("G", "CD_T"), b("G", "DB_T"), b("GS", "CD_T"), b("GS", "DB_T")
i1, i2, cab = b("IN1", "NETCD_T"), b("IN2", "NETCD_T"), b("CAB", "NETCD_T")
rows = []
for y in map(str, range(1975, 2026)):
    r = [round(x / 1e6) for x in (gx[y], i2[y], sx[y] - gx[y], gm[y], sm[y] - gm[y], -i1[y], cab[y])]
    assert abs(r[0] + r[1] + r[2] - r[3] - r[4] - r[5] - r[6]) < 5, y
    rows.append(r)
out["usd"] = {"from": 1975, "rows": rows}   # goods sold, sent home (net), services sold, goods bought, services bought, income paid (net), left over

# ---- Prices, change on a year earlier, monthly. To July 2023: IMF (national index, later basket).
# From August 2023: Department of Census and Statistics releases, because the IMF file switches to
# the Colombo index in September 2024 and that makes a false fall of 10%.
cpi = imf("cpi", "IMF.STA/CPI")
yoy = pick(cpi, FREQUENCY="M", COICOP_1999="_T", TYPE_OF_TRANSFORMATION="SRP_YOY_PCH_PA_PT")
yoy = {k: v for k, v in yoy.items() if k <= "2023-M07"}
dcs = [2.1, .8, 1.0, 2.8, 4.2, 6.5, 5.1, 2.5, 2.7, 1.6, 2.4, 2.5, 1.1, -.2, -.7, -1.7, -2.0,
       -4.0, -3.9, -1.9, -.8, .6, .3, .7, 1.5, 2.1, 2.7, 2.4, 2.9, 2.4, 1.6, 2.4, 4.7, 5.4, 6.5, 7.2, 8.1, 8.1, 8.5, 9.8]
yoy.update({f"{2023 + (7 + i) // 12}-M{(7 + i) % 12 + 1:02d}": v for i, v in enumerate(dcs)})
months = lambda a, z: [f"{y}-M{m:02d}" for y in range(a, z + 1) for m in range(1, 13)]
line = lambda d, a: [round(d[k], 1) if k in d else None for k in months(a, 2026)]
trim = lambda s: s[:max(i for i, v in enumerate(s) if v is not None) + 1]
out["cpi"] = {"from": 2005, "m": trim(line(yoy, 2005))}

# ---- What pushed prices: weight x change in price, in percentage points
index, weight = collections.defaultdict(dict), collections.defaultdict(dict)
for r in cpi:
    if r["FREQUENCY"] == "M" and r["OBS_VALUE"] and r["TYPE_OF_TRANSFORMATION"] in ("IX", "WGT_PT"):
        (index if r["TYPE_OF_TRANSFORMATION"] == "IX" else weight)[r["COICOP_1999"]][r["TIME_PERIOD"]] = float(r["OBS_VALUE"])
push = {}
for t in ("2019-M12", "2021-M12", "2022-M09"):
    p = f"{int(t[:4]) - 1}{t[4:]}"
    part = {c: weight[c][t] * (index[c][t] - index[c][p]) / index["_T"][p] for c in (f"CP{i:02d}" for i in range(1, 13))}
    total = 100 * (index["_T"][t] / index["_T"][p] - 1)
    main = [part["CP01"], part["CP07"], part["CP04"], part["CP11"]]
    push[t] = [round(total, 1)] + [round(v, 1) for v in main] + [round(total - sum(main), 1)]
    push[t + "x"] = [[c, round(weight[c][t], 1), round(100 * (index[c][t] / index[c][p] - 1), 1)] for c in ("CP01", "CP07", "CP04", "CP11")]
# November 2026: Department of Census and Statistics, 21 December 2026, contributions as published
push["2026-M11"] = [9.8, 4.3, 2.6, 1.2, .5, 1.2]
out["push"] = push   # total, food, transport, home and energy, eating out, all else

# ---- Rupees for a dollar, monthly average (IMF Exchange Rates)
er = imf("er", "IMF.STA/ER")
fx = pick(er, INDICATOR="XDC_USD", TYPE_OF_TRANSFORMATION="PA_RT")
out["fx"] = {"from": 1975, "m": trim(line(fx, 1975))}

# ---- A barrel of Brent oil in dollars (IMF Primary Commodity Prices); 2026 is January to July
oil = pick(get("pcps.csv", API % ("IMF.RES/PCPS", "G001.*"), "-H", "Accept: text/csv"), INDICATOR="POILBRE", DATA_TRANSFORMATION="USD")
part = [f"2026-M{m:02d}" for m in range(1, 8)]
barrel = [[y, round(oil[str(y)], 1), round(fx[str(y)], 1)] for y in range(1992, 2026)]
barrel.append([2026, round(sum(oil[k] for k in part) / 7, 1), round(sum(fx[k] for k in part) / 7, 1)])
out["oil"] = barrel

# ---- Central Bank holdings of government securities, Rs billion, end of year, net of repos, book value.
# Treasury, Budget Economic and Fiscal Position Report 2027, annex table 11. 2026 is the end of August.
out["print"] = [[2015, 79], [2016, 330], [2017, 26], [2018, 274], [2019, 125], [2020, 737], [2021, 1960],
                [2022, 3187], [2023, 1956], [2024, 1551], [2025, 1601], [2026, 1274]]

# ---- Who buys from us, who sells to us, $ million (IMF International Trade in Goods)
tr = imf("imts", "IMF.STA/IMTS")
out["mates"] = {}
for y in ("2005", "2025"):
    s = {r["COUNTERPART_COUNTRY"]: float(r["OBS_VALUE"]) / 1e6 for r in tr if r["INDICATOR"] == "XG_FOB_USD" and r["TIME_PERIOD"] == y and r["OBS_VALUE"]}
    m = {r["COUNTERPART_COUNTRY"]: float(r["OBS_VALUE"]) / 1e6 for r in tr if r["INDICATOR"] == "MG_CIF_USD" and r["TIME_PERIOD"] == y and r["OBS_VALUE"]}
    out["mates"][y] = {c: [round(s.get(c, 0)), round(m.get(c, 0))] for c in "USA GBR DEU ITA CHN IND ARE JPN SGP".split()}

# ---- Births and deaths for every 1,000 people (World Bank)
WDI = "https://raw.githubusercontent.com/open-numbers/ddf--open_numbers--world_development_indicators/master/datapoints/ddf--datapoints--%s--by--geo--time.csv"
def wdi(code):
    return {int(r["time"]): float(r[code]) for r in get(f"w_{code}.csv", WDI % code) if r["geo"] == "lka" and r[code]}
out["born"], out["died"] = ([[y, round(v, 1)] for y, v in sorted(wdi(c).items())] for c in ("sp_dyn_cbrt_in", "sp_dyn_cdrt_in"))

# ---- Neighbours and Sri Lanka, 2000-2031 (IMF World Economic Outlook, October 2026)
out["weo"] = {"from": 2000}
for key, code, dec in (("w_growth", "NGDP_RPCH", 1), ("w_prices", "PCPIPCH", 1), ("w_pc", "NGDPDPC", 0),
                       ("w_debt", "GGXWDG_NGDP", 1), ("w_rev", "GGR_NGDP", 1), ("w_ca", "BCA_NGDPD", 1)):
    out["weo"][key] = {c.lower(): [None if y not in d else round(d[y], dec) if dec else round(d[y]) for y in range(2000, 2032)]
                       for c in PEERS if (d := w(c, code))}
out["road"] = [[y, round(one("NGDPD")[y] / 1e9, 1), round(one("NGDPDPC")[y]), round(one("NGDP_RPCH")[y], 1), round(one("PCPIPCH")[y], 1),
                round(one("GGXWDG_NGDP")[y], 1), round(rev[y] / 1e9), round(spend[y] / 1e9), round(one("LP")[y] / 1e6, 2)] for y in range(2025, 2032)]
# The two ways of measuring income per person, 2025
out["two"] = {"gdp": round(gdp[2025] / 1e9), "people": round(one("LP")[2025] / 1e6, 3), "rate": round(gdp[2025] / one("NGDPD")[2025], 1),
              "ppp": round(one("PPPEX")[2025], 1), "usd": round(one("NGDPDPC")[2025]), "intl": round(one("PPPPC")[2025]), "real": round(one("NGDPRPPPPC")[2025])}

js = "/* Built by scripts/build_more.py. */\nwindow.MORE={\n" + ",\n".join(f"{k}:{json.dumps(v, separators=(',', ':'))}" for k, v in out.items()) + "\n};\n"
(ROOT / "data/more.js").write_text(js)
print("data/more.js", len(js) // 1024, "KB")
for k in ("push", "two", "road", "oil", "mates", "what"): print(k, json.dumps(out[k])[:900])
print("cpi", len(out["cpi"]["m"]), out["cpi"]["m"][-41:], "fx", out["fx"]["m"][-3:], "usd", rows[0], rows[-1], out["born"][-1], out["died"][-1])
print("bud", money_in[0], money_in[-3:], money_out[-3:], out["bud"]["next"])
