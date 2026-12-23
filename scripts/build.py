"""Build data/*.csv from Eurostat's hospital beds table (hlth_rs_bds1).
    python3 scripts/build.py                 download from Eurostat and build
    python3 scripts/build.py --from FILE     build from a saved copy, such as archive/hlth_rs_bds1.csv
    python3 scripts/build.py --save-raw      also overwrite archive/hlth_rs_bds1.csv with the download
Standard library only.

hospital-beds.csv           all beds, one row per country and year
hospital-beds-by-kind.csv   acute, rehabilitation, long-term, other and psychiatric beds; the five add up to all beds
curative-beds.csv           curative beds with the psychiatric ones counted in, which goes back further than acute beds
european-union.csv          the EU as a whole: all, acute and psychiatric beds

Only EU, EFTA and EU candidate countries: Eurostat's terms do not allow commercial reuse of data for others.
Stops if columns, codes or flags change, a key repeats, kinds of bed do not add up to the total, a rate does not
match its count, or there are fewer figures than before.
"""
import csv, io, pathlib, sys, time, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "archive" / "hlth_rs_bds1.csv"
URL = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/hlth_rs_bds1/A.NR+P_HTHAB...?format=SDMX-CSV"
AGENT = "DataHub (+https://datahub.io)"
HEADER = ["DATAFLOW", "LAST UPDATE", "freq", "unit", "facility", "hlthcare", "geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG", "CONF_STATUS"]
FLAGS = {"b": "break in series", "d": "definition differs", "e": "estimated", "p": "provisional"}
COUNTRIES = {  # Eurostat code: name, ISO 3166-1 alpha-3, group
    "AT": ("Austria", "AUT", "EU"), "BE": ("Belgium", "BEL", "EU"), "BG": ("Bulgaria", "BGR", "EU"),
    "HR": ("Croatia", "HRV", "EU"), "CY": ("Cyprus", "CYP", "EU"), "CZ": ("Czechia", "CZE", "EU"),
    "DK": ("Denmark", "DNK", "EU"), "EE": ("Estonia", "EST", "EU"), "FI": ("Finland", "FIN", "EU"),
    "FR": ("France", "FRA", "EU"), "DE": ("Germany", "DEU", "EU"), "EL": ("Greece", "GRC", "EU"),
    "HU": ("Hungary", "HUN", "EU"), "IE": ("Ireland", "IRL", "EU"), "IT": ("Italy", "ITA", "EU"),
    "LV": ("Latvia", "LVA", "EU"), "LT": ("Lithuania", "LTU", "EU"), "LU": ("Luxembourg", "LUX", "EU"),
    "MT": ("Malta", "MLT", "EU"), "NL": ("Netherlands", "NLD", "EU"), "PL": ("Poland", "POL", "EU"),
    "PT": ("Portugal", "PRT", "EU"), "RO": ("Romania", "ROU", "EU"), "SK": ("Slovakia", "SVK", "EU"),
    "SI": ("Slovenia", "SVN", "EU"), "ES": ("Spain", "ESP", "EU"), "SE": ("Sweden", "SWE", "EU"),
    "IS": ("Iceland", "ISL", "EFTA"), "LI": ("Liechtenstein", "LIE", "EFTA"), "NO": ("Norway", "NOR", "EFTA"),
    "CH": ("Switzerland", "CHE", "EFTA"),
    "AL": ("Albania", "ALB", "EU candidate"), "MD": ("Moldova", "MDA", "EU candidate"),
    "ME": ("Montenegro", "MNE", "EU candidate"), "MK": ("North Macedonia", "MKD", "EU candidate"),
    "RS": ("Serbia", "SRB", "EU candidate"), "TR": ("Türkiye", "TUR", "EU candidate"),
}
# Candidate countries Eurostat had no figures for in December 2026; let in if they appear
LATER = {"BA": ("Bosnia and Herzegovina", "BIH", "EU candidate"), "GE": ("Georgia", "GEO", "EU candidate"),
         "UA": ("Ukraine", "UKR", "EU candidate")}
EU = "EU27_2020"
TOTAL, CURATIVE = ("TOTAL", "HBEDT"), ("TOTAL", "HBEDT_CUR")  # (type of care, function of the bed)
KINDS = {  # these five do not overlap and add up to TOTAL
    "acute": ("SOM", "HBEDT_CUR"), "rehabilitation": ("SOM", "HBEDT_REH"), "long-term": ("SOM", "HBEDT_LT"),
    "other": ("SOM", "HBEDT_OTH"), "psychiatric": ("PSY", "HBEDT"),
}
MIN_ROWS = {"hospital-beds": 1310, "hospital-beds-by-kind": 3080, "curative-beds": 590, "european-union": 28}


def stop(msg):
    raise SystemExit(f"build: {msg}")


def download():
    for attempt in range(6):
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500:
                stop(f"Eurostat refused the request: {e}")
            err = e
        except OSError as e:
            err = e
        time.sleep(5 * (attempt + 1))
    stop(f"could not reach Eurostat: {err}")


def parse(raw):
    """{(care, function): {(geo, year): [beds, beds per 1,000 or None, flags]}}"""
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    if reader.fieldnames != HEADER:
        stop(f"columns changed: {reader.fieldnames}")
    units = {"NR": {}, "P_HTHAB": {}}
    for r in reader:
        if r["freq"] != "A" or r["unit"] not in units or set(r["OBS_FLAG"]) - set(FLAGS) or r["CONF_STATUS"]:
            stop(f"unexpected row {r}")
        if not r["OBS_VALUE"]:
            continue
        k, v = (r["hlthcare"], r["facility"], r["geo"], int(r["TIME_PERIOD"])), float(r["OBS_VALUE"])
        if k in units[r["unit"]]:
            stop(f"two figures for {k}")
        if v < 0 or k[3] < 1960 or (r["unit"] == "NR" and v % 1):
            stop(f"impossible figure {r}")
        units[r["unit"]][k] = (v, r["OBS_FLAG"])
    beds, rates = units["NR"], units["P_HTHAB"]
    if set(rates) - set(beds):
        stop("rates without a number of beds")
    out = {}
    for (care, fn, geo, year), (n, flag) in beds.items():
        rate, rate_flag = rates.get((care, fn, geo, year), (None, flag))
        if rate_flag != flag:
            stop(f"flags differ for {care} {fn} {geo} {year}")
        out.setdefault((care, fn), {})[geo, year] = [int(n), None if rate is None else rate / 100, flag]
    return out


def check(data):
    """Kinds add up to the total, and no part is above it. Rates match counts: every kind implies the same population."""
    full = 0
    for key, (total, rate, _) in data[TOTAL].items():
        parts = [data[k][key][0] for k in KINDS.values() if key in data[k]]
        if sum(parts) > total + 1:
            stop(f"kinds of bed above the total for {key}")
        if len(parts) == len(KINDS):
            full += 1
            if total - sum(parts) > max(1, 0.001 * total):
                stop(f"kinds of bed do not add up for {key}: {sum(parts)} against {total}")
        for k in [*KINDS.values(), CURATIVE]:
            n, part_rate, _ = data[k].get(key, (0, None, ""))
            if part_rate is not None and rate and abs(part_rate - n * rate / total) > 0.01:
                stop(f"rate does not match the count for {k} {key}")
        if rate is not None and not 0.5 < rate < 20:
            stop(f"impossible rate for {key}: {rate}")
    if full < 460:
        stop(f"only {full} country-years with all five kinds")


def main():
    args = sys.argv[1:]
    raw = pathlib.Path(args[args.index("--from") + 1]).read_bytes() if "--from" in args else download()
    data = parse(raw)
    check(data)
    if "--save-raw" in args:
        RAW.write_bytes(raw)

    found = {g for g, _ in data[TOTAL]}
    if set(COUNTRIES) - found or EU not in found:
        stop(f"missing: {sorted(set(COUNTRIES) - found)}")
    left_out = found - set(COUNTRIES) - set(LATER) - {EU}
    if left_out - {"EU28"}:
        print(f"left out, not covered by the terms: {sorted(left_out - {'EU28'})}")
    countries = sorted(((c, *v) for c, v in {**COUNTRIES, **LATER}.items() if c in found), key=lambda c: c[1].replace("ü", "u"))

    def rows(key, geo):
        series = 1
        for y in sorted(y for g, y in data[key] if g == geo):
            n, rate, flags = data[key][geo, y]
            series += "b" in flags
            yield y, n, "" if rate is None else f"{rate:.4f}", series, "; ".join(FLAGS[f] for f in sorted(flags))

    head = ["beds", "beds_per_1000", "series", "status"]
    tables = [
        ("hospital-beds", ["country", "iso3", "group", "year", *head],
         [[*c, *r] for code, *c in countries for r in rows(TOTAL, code)]),
        ("hospital-beds-by-kind", ["country", "iso3", "group", "kind", "year", *head],
         [[*c, kind, *r] for code, *c in countries for kind, key in KINDS.items() for r in rows(key, code)]),
        ("curative-beds", ["country", "iso3", "group", "year", *head],
         [[*c, *r] for code, *c in countries for r in rows(CURATIVE, code)]),
        ("european-union", ["kind", "year", "beds", "beds_per_1000", "status"],
         [[kind, y, n, rate, status] for kind, key in {"all": TOTAL, **KINDS}.items() for y, n, rate, _, status in rows(key, EU)]),
    ]
    (ROOT / "data").mkdir(exist_ok=True)
    for name, header, out in tables:
        if len(out) < MIN_ROWS[name]:
            stop(f"{name}: only {len(out)} rows, expected at least {MIN_ROWS[name]}")
        with open(ROOT / "data" / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(out)
        print(f"data/{name}.csv: {len(out)} rows")


if __name__ == "__main__":
    main()
