"""Builds data/local.js: district, province, tax and trade figures.

District tables are read from the Department of Census and Statistics' PDFs
(needs the pdftotext command). The rest is typed from the sources named beside it.
Usage: python3 scripts/build_local.py [cache_dir]
"""
import json, pathlib, re, subprocess, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / ".cache")
CACHE.mkdir(exist_ok=True)
DCS = "https://www.statistics.gov.lk/"
NAMES = {"Colombo": 11, "Gampaha": 12, "Kalutara": 13, "Kandy": 21, "Matale": 22, "Nuwara Eliya": 23, "Galle": 31,
         "Matara": 32, "Hambantota": 33, "Jaffna": 41, "Mannar": 42, "Vavuniya": 43, "Mullaitivu": 44, "Kilinochchi": 45,
         "Batticaloa": 51, "Ampara": 52, "Trincomalee": 53, "Kurunegala": 61, "Puttalam": 62, "Anuradhapura": 71,
         "Polonnaruwa": 72, "Badulla": 81, "Moneragala": 82, "Ratnapura": 91, "Kegalle": 92}


def text(path, name):
    f = CACHE / (name + ".pdf")
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(DCS + path, timeout=120).read())
    return subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True, text=True, check=True).stdout


def table(doc, title, pick, last=False):
    """Read one figure per district from the table whose heading holds `title`"""
    at = [m.start() for m in re.finditer(re.escape(title), doc)][-1]
    part = doc[at:at + 14000]
    out = {}
    for name, code in NAMES.items():
        m = re.search(r"^.*?\b" + name.replace("Ratna", "Rath?na") + r"\b[ \t]+([-+\d].*)$", part, re.M)
        nums = [float(x.replace(",", "").replace("+", "")) for x in re.findall(r"[-+]?\d[\d,]*\.?\d*", m[1])]
        out[code] = nums[pick]
    assert len(out) == 25, title
    return out


census = text("Resource/en/Population/CPH_2024/CPH2024_Final_Eng.pdf", "census2024")
pocket = text("Publication/PocketBook2026", "pocketbook2026")
poor = text("abstract2024/CHAP4/4.7.pdf", "poor_households")

d = {}
rows = {}
for name, code in NAMES.items():
    # name, census totals (1981, 2001, 2012, 2024), then yearly growth rates
    m = re.search(r"^\s*" + name + r"\s+(\d[\d,]*,\d{3}\s+(?:-|\d[\d,]*,\d{3})\s+\d[\d,]*,\d{3}\s+\d[\d,]*,\d{3})\s+[-\d. ]+$", census, re.M)
    a = [int(x.replace(",", "")) if x != "-" else None for x in m[1].split()]
    rows[code] = a
d["pop"] = {k: a[3] for k, a in rows.items()}
assert sum(d["pop"].values()) == 21781800, sum(d["pop"].values())
d["grow"] = {k: round(100 * (a[3] / a[2] - 1), 1) for k, a in rows.items()}
d["dense"] = {k: int(v) for k, v in table(census, "Population Density (Persons per Square Kilometer)", -1).items()}
d["poor"] = table(poor, "Table 4.7", -1)
d["line"] = {k: int(v) for k, v in table(pocket, "4.2 Poverty Lines by District", -1).items()}
job = table(census, "Table 8.10 :", 2)
d["unemp"] = {k: round(100 - v, 1) for k, v in job.items()}
net = table(census, "Table 5.1.2 :", 2)
d["moved"] = {k: round(100 * v / d["pop"][k], 1) for k, v in net.items()}
d["english"] = table(census, "Table 7.10 :", -1)
d["digital"] = table(census, "Table 7.13 :", -1)

local = {
    "d": d,
    # Central Bank of Sri Lanka, Provincial GDP 2024 (22 December 2025), share of nominal GDP, %
    "p": {"gdp": {1: 42.4, 2: 10.7, 3: 8.9, 4: 4.4, 5: 5.0, 6: 11.5, 7: 4.6, 8: 4.8, 9: 7.7}},
    # IMF Country Report 26/111, Table 2a, 2025 actual, Rs billion
    "tax": {"vat": 1747, "income": 1139, "excise": 1059, "trade": 712, "other": 393, "total": 5049, "revenue": 5449},
    "spend": {"interest": 2501, "help": 1233, "wages": 1164, "build": 998, "run": 335, "total": 6230},
    # The same report, Table 4a, 2025, US$ million. "left" is the current account surplus.
    "usd": {"in": [["i_goods", 13581], ["i_remit", 7946], ["i_serv", 7066]],
            "out": [["o_goods", 17437], ["o_oil", 4043], ["o_serv", 3359], ["o_inc", 2036], ["o_left", 1719]]},
    # Living on under $4.20 a day, %. 2019: World Bank survey data. 2023 and 2025: World Bank
    # estimates, Sri Lanka Development Update, October 2026.
    "poor": [[2019, 11.5], [2023, 20.7], [2025, 16.9]],
}
js = "/* Built by scripts/build_local.py. District codes: first digit is the province. */\nwindow.LOCAL=" + json.dumps(local, separators=(",", ":")) + ";\n"
(ROOT / "data/local.js").write_text(js)
for k, v in d.items():
    print(k, dict(list(v.items())[:6]), "min", min(v.values()), "max", max(v.values()))
