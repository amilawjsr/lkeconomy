#!/usr/bin/env python3
"""Build data/data.js, the numbers behind the site.

Downloads:
  * World Bank World Development Indicators (Gapminder's GitHub mirror)
  * Gapminder long-run series: income, life expectancy, child deaths, births per woman
  * Maddison Project 2020 (Our World in Data's GitHub copy): population before 1962
  * IMF DataMapper: government debt, revenue and interest

Usage: python3 scripts/build_data.py [cache_dir]
"""
import csv, io, json, pathlib, sys, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / ".cache")
CACHE.mkdir(parents=True, exist_ok=True)
RAW = "https://raw.githubusercontent.com/"
WDI = RAW + "open-numbers/ddf--open_numbers--world_development_indicators/master/datapoints/ddf--datapoints--%s--by--geo--time.csv"
GAP = RAW + "open-numbers/ddf--gapminder--fasttrack/master/countries_etc_datapoints/ddf--datapoints--%s--by--country--time.csv"
_M = "Maddison Project Database 2020 (Bolt and van Zanden (2020))"
MAD = RAW + "owid/owid-datasets/master/datasets/" + urllib.parse.quote(f"{_M}/{_M}.csv")
IMF = "https://www.imf.org/external/datamapper/api/v1/"

COUNTRIES = "lka ind pak bgd npl btn mdv afg sgp mys tha vnm idn phl kor chn".split()

# key: (source, code, first year, divisor, decimals)
SERIES = {
    "income":   (GAP, "gdp_pcap", 1940, 1, 0),
    "life":     (GAP, "lex", 1940, 1, 1),
    "child":    (GAP, "child_mortality_0_5_year_olds_dying_per_1000_born", 1940, 1, 1),
    "births":   (GAP, "children_per_woman_total_fertility", 1940, 1, 2),
    "gdp":      (WDI, "ny_gdp_mktp_cd", 1960, 1e9, 2),
    "gdppc":    (WDI, "ny_gdp_pcap_cd", 1960, 1, 0),
    "growth":   (WDI, "ny_gdp_mktp_kd_zg", 1960, 1, 1),
    "inflation":(WDI, "fp_cpi_totl_zg", 1960, 1, 1),
    "fx":       (WDI, "pa_nus_fcrf", 1960, 1, 2),
    "pop":      (WDI, "sp_pop_totl", 1960, 1e6, 2),
    "young":    (WDI, "sp_pop_0014_to_zs", 1960, 1, 1),
    "old":      (WDI, "sp_pop_65up_to_zs", 1960, 1, 1),
    "urban":    (WDI, "sp_urb_totl_in_zs", 1960, 1, 1),
    "agri":     (WDI, "nv_agr_totl_zs", 1960, 1, 1),
    "industry": (WDI, "nv_ind_totl_zs", 1960, 1, 1),
    "services": (WDI, "nv_srv_totl_zs", 1960, 1, 1),
    "agrijobs": (WDI, "sl_agr_empl_zs", 1990, 1, 1),
    "exports":  (WDI, "ne_exp_gnfs_zs", 1960, 1, 1),
    "imports":  (WDI, "ne_imp_gnfs_zs", 1960, 1, 1),
    "ca":       (WDI, "bn_cab_xoka_gd_zs", 1960, 1, 1),
    "remit":    (WDI, "bx_trf_pwkr_cd_dt", 1970, 1e9, 2),
    "remitgdp": (WDI, "bx_trf_pwkr_dt_gd_zs", 1970, 1, 1),
    "fdi":      (WDI, "bx_klt_dinv_wd_gd_zs", 1970, 1, 1),
    "reserves": (WDI, "fi_res_totl_cd", 1960, 1e9, 2),
    "months":   (WDI, "fi_res_totl_mo", 1960, 1, 1),
    "extdebt":  (WDI, "dt_dod_dect_gn_zs", 1970, 1, 1),
    "invest":   (WDI, "ne_gdi_ftot_zs", 1960, 1, 1),
    "manuf":    (WDI, "tx_val_manf_zs_un", 1960, 1, 1),
    "food":     (WDI, "tx_val_food_zs_un", 1960, 1, 1),
    "hitech":   (WDI, "tx_val_tech_mf_zs", 1990, 1, 1),
    "unemp":    (WDI, "sl_uem_totl_zs", 1990, 1, 1),
    "youth":    (WDI, "sl_uem_1524_zs", 1990, 1, 1),
    "women":    (WDI, "sl_tlf_cact_fe_zs", 1990, 1, 1),
    "poverty":  (WDI, "si_pov_lmic", 1980, 1, 1),
    "gini":     (WDI, "si_pov_gini", 1980, 1, 1),
    "literacy": (WDI, "se_adt_litr_zs", 1970, 1, 1),
    "college":  (WDI, "se_ter_enrr", 1970, 1, 1),
    "power":    (WDI, "eg_elc_accs_zs", 1990, 1, 1),
    "internet": (WDI, "it_net_user_zs", 1990, 1, 1),
    "defence":  (WDI, "ms_mil_xpnd_gd_zs", 1960, 1, 1),
}

# Central Bank of Sri Lanka, Annual Economic Review 2025: total revenue, % of GDP
REVENUE_2025 = 16.6
# IMF Country Report 26/111 (May 2026): interest 2,501 of revenue 5,449 (Rs billion);
# reserves $6,838 million, 3.1 months of imports, at the end of 2025
INTEREST_2025 = 45.9
RESERVES_2025, MONTHS_2025 = 6.84, 3.1


def get(url, name):
    f = CACHE / name
    if not f.exists():
        with urllib.request.urlopen(url, timeout=90) as r:
            f.write_bytes(r.read())
    return f.read_text("utf-8")


def table(text):
    out = {}
    for r in list(csv.reader(io.StringIO(text)))[1:]:
        if r[0] in COUNTRIES and r[2] != "":
            out.setdefault(r[0], {})[int(r[1])] = float(r[2])
    return out


def imf(code):
    path = "/".join(c.upper() for c in COUNTRIES)
    vals = json.loads(get(IMF + f"{code}/{path}", f"imf_{code}.json"))["values"][code]
    return {c: {int(y): v for y, v in vals.get(c.upper(), {}).items()} for c in COUNTRIES}


def pack(d, start, div=1, dec=1):
    """{year: value} -> [first_year, v, v, null, ...]"""
    ys = [y for y in d if start <= y <= 2025]
    if not ys:
        return None
    a, b = min(ys), max(ys)
    r = lambda v: int(round(v)) if dec == 0 else round(v, dec)
    return [a] + [r(d[y] / div) if y in d else None for y in range(a, b + 1)]


out = {}
for key, (src, code, start, div, dec) in SERIES.items():
    t = table(get(src % code, f"{code}.csv"))
    if key == "inflation":
        # The World Bank file shows -0.4 (2024) and -4.8 (2025) for Sri Lanka. The IMF and
        # the Central Bank both publish 1.2 and -0.5, so those two years come from the IMF.
        t["lka"].update({y: v for y, v in imf("PCPIPCH")["lka"].items() if y in (2024, 2025)})
    out[key] = {c: p for c in COUNTRIES if c in t and (p := pack(t[c], start, div, dec))}

# Government debt. "debt" is Sri Lanka's long history: IMF Global Debt Database, central
# government, with 2025 from the World Economic Outlook. "govdebt" compares countries (WEO).
gov = imf("GGXWDG_NGDP")
out["govdebt"] = {c: p for c in COUNTRIES if (p := pack(gov[c], 1980))}
out["debt"] = {"lka": pack({**imf("CG_DEBT_GDP")["lka"], 2025: gov["lka"][2025]}, 1950)}

# Revenue, and the share of it that goes on interest (IMF public finance data)
rev, ie = imf("rev"), imf("ie")
rev["lka"][2025] = REVENUE_2025
out["revenue"] = {c: p for c in COUNTRIES if (p := pack(rev[c], 1950))}
out["interest"] = {c: p for c in COUNTRIES
                   if (p := pack({y: 100 * ie[c][y] / rev[c][y] for y in ie[c] if rev[c].get(y)}, 1950))}

# GDP growth 1941-1961: change in Gapminder's income per person times change in Maddison's
# population, so the growth chart agrees with the income line.
pop = {int(r["Year"]): float(r["Population"]) for r in csv.DictReader(io.StringIO(get(MAD, "maddison.csv")))
       if r["Entity"] == "Sri Lanka" and r["Population"]}
inc = {out["income"]["lka"][0] + i: v for i, v in enumerate(out["income"]["lka"][1:])}
total = {y: inc[y] * pop[y] for y in range(1940, 1962)}
out["growth_old"] = {"lka": pack({y: (total[y] / total[y - 1] - 1) * 100 for y in range(1941, 1962)}, 1941)}

out["interest"]["lka"].append(INTEREST_2025)
out["reserves"]["lka"].append(RESERVES_2025)
out["months"]["lka"].append(MONTHS_2025)
# People, in millions: Maddison to 1959, World Bank after
wb = {out["pop"]["lka"][0] + i: v for i, v in enumerate(out["pop"]["lka"][1:])}
out["people"] = {"lka": pack({**{y: v / 1e6 for y, v in pop.items() if 1940 <= y < 1960}, **wb}, 1940, 1, 2)}

# IMF World Economic Outlook, history and forecast to 2031, for the "what next" scene
def ahead(code, dec=1):
    d = {y: v for y, v in imf(code)["lka"].items() if 2015 <= y <= 2031}
    return {"lka": [min(d)] + [round(d[y], dec) if dec else round(d[y]) for y in sorted(d)]}


out["f_income"] = ahead("NGDPDPC", 0)
out["f_growth"] = ahead("NGDP_RPCH")
out["f_prices"] = ahead("PCPIPCH")
out["f_debt"] = ahead("GGXWDG_NGDP")

js = "/* Built by scripts/build_data.py. Each series is [first year, value, value, ...]. */\nwindow.DATA={\n"
js += ",\n".join(f"{k}:{json.dumps(v, separators=(',', ':'))}" for k, v in out.items()) + "\n};\n"
(ROOT / "data/data.js").write_text(js)
print("data/data.js", len(js) // 1024, "KB")
for k, v in out.items():
    if "lka" in v and v["lka"]:
        s = v["lka"]
        print(f"{k:10} {len(v):2} countries  LKA {s[0]}-{s[0]+len(s)-2}  first {s[1]}  last {s[-1]}")
