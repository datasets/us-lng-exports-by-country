#!/usr/bin/env python3
"""US natural gas exports by month: liquefied gas by country, and pipelines, from the US Energy Information Administration.

pip install xlrd==2.0.1
python3 scripts/build.py            fetch, save in archive/, build data/
python3 scripts/build.py --offline  rebuild from archive/
Then python3 scripts/guard.py ... (see .github/workflows/update.yml) compares with the published version.
"""
import csv, datetime, gzip, re, sys, time, urllib.request
from pathlib import Path
import xlrd
ROOT = Path(__file__).resolve().parent.parent
URL = 'https://www.eia.gov/dnav/ng/xls/NG_MOVE_EXPC_S1_M.xls'
RAW = ROOT / 'archive' / 'ng_move_expc_s1_m.xls.gz'
START = '2016-02-01'   # first shipment from the US mainland; before that, small amounts from Alaska and re-exports
ISO = {'Antigua and Barbuda': 'ATG', 'Argentina': 'ARG', 'Bahamas': 'BHS', 'Bahrain': 'BHR', 'Bangladesh': 'BGD', 'Barbados': 'BRB', 'Belgium': 'BEL', 'Brazil': 'BRA', 'Canada': 'CAN', 'Chile': 'CHL', 'China': 'CHN', 'Colombia': 'COL', 'Croatia': 'HRV', 'Dominican Republic': 'DOM', 'Egypt': 'EGY', 'El Salvador': 'SLV', 'Finland': 'FIN', 'France': 'FRA', 'Germany': 'DEU', 'Greece': 'GRC', 'Haiti': 'HTI', 'Honduras': 'HND', 'India': 'IND', 'Indonesia': 'IDN', 'Israel': 'ISR', 'Italy': 'ITA', 'Jamaica': 'JAM', 'Japan': 'JPN', 'Jordan': 'JOR', 'Kuwait': 'KWT', 'Lithuania': 'LTU', 'Malaysia': 'MYS', 'Malta': 'MLT', 'Mauritania': 'MRT', 'Mexico': 'MEX', 'Netherlands': 'NLD', 'Nicaragua': 'NIC', 'Pakistan': 'PAK', 'Panama': 'PAN', 'Philippines': 'PHL', 'Poland': 'POL', 'Portugal': 'PRT', 'Russia': 'RUS', 'Senegal': 'SEN', 'Singapore': 'SGP', 'South Korea': 'KOR', 'Spain': 'ESP', 'Taiwan': 'TWN', 'Thailand': 'THA', 'Turkiye': 'TUR', 'United Arab Emirates': 'ARE', 'United Kingdom': 'GBR', 'Vietnam': 'VNM',
       # possible new buyers, so that a first cargo does not stop the job
       'Albania': 'ALB', 'Australia': 'AUS', 'Costa Rica': 'CRI', 'Cyprus': 'CYP', 'Denmark': 'DNK', 'Ecuador': 'ECU', 'Estonia': 'EST', 'Ghana': 'GHA', 'Guatemala': 'GTM', 'Iceland': 'ISL', 'Ireland': 'IRL', 'Latvia': 'LVA', 'Lebanon': 'LBN', 'Morocco': 'MAR', 'Myanmar': 'MMR', 'New Zealand': 'NZL', 'Nigeria': 'NGA', 'Norway': 'NOR', 'Oman': 'OMN', 'Peru': 'PER', 'Saudi Arabia': 'SAU', 'Slovenia': 'SVN', 'South Africa': 'ZAF', 'Sri Lanka': 'LKA', 'Suriname': 'SUR', 'Sweden': 'SWE', 'Syria': 'SYR', 'Trinidad and Tobago': 'TTO', 'Ukraine': 'UKR', 'Uruguay': 'URY'}
MAIN = {'lng_mmcf': ('Data 1', 'Liquefied U.S. Natural Gas Exports (MMcf)'), 'lng_price_usd_per_mcf': ('Data 2', 'Price of Liquefied U.S. Natural Gas Exports (Dollars per Thousand Cubic Feet)'),
        'pipeline_canada_mmcf': ('Data 1', 'U.S. Natural Gas Pipeline Exports to Canada (MMcf)'), 'pipeline_mexico_mmcf': ('Data 1', 'U.S. Natural Gas Pipeline Exports to Mexico (MMcf)'), 'all_exports_mmcf': ('Data 1', 'U.S. Natural Gas Exports (MMcf)')}
live = '--offline' not in sys.argv
if live:
    req = urllib.request.Request(URL, headers={'User-Agent': 'DataHub (+https://datahub.io)'})
    for i in range(5):
        try: raw = urllib.request.urlopen(req, timeout=180).read(); break
        except OSError:
            if i == 4: raise
            time.sleep(15 * (i + 1))
    RAW.write_bytes(gzip.compress(raw, 9, mtime=0))
book = xlrd.open_workbook(file_contents=gzip.decompress(RAW.read_bytes()))
clean = lambda t: re.sub(r'\s+', ' ', str(t)).strip()
sheets = {n: book.sheet_by_name(n) for n in ('Data 1', 'Data 2')}
head = {n: [clean(s.cell_value(2, c)) for c in range(s.ncols)] for n, s in sheets.items()}
def months(s): return [xlrd.xldate_as_datetime(s.cell_value(r, 0), book.datemode).strftime('%Y-%m-01') for r in range(3, s.nrows)]
def column(sheet, c):
    s = sheets[sheet]; return {m: s.cell_value(r + 3, c) for r, m in enumerate(months(s)) if s.cell_type(r + 3, c) == xlrd.XL_CELL_NUMBER}
got = {}
for name, (sheet, title) in MAIN.items():
    assert head[sheet].count(title) == 1, ('heading missing or changed', title); got[name] = column(sheet, head[sheet].index(title))
ms = [m for m in months(sheets['Data 1']) if m >= '1997-01-01']
assert len(ms) >= 357 and all((int(b[:4]) * 12 + int(b[5:7])) - (int(a[:4]) * 12 + int(a[5:7])) == 1 for a, b in zip(ms, ms[1:])), 'short file or a month missing'
if live: assert (datetime.date.today() - datetime.date.fromisoformat(ms[-1])).days <= 150, ('source has stopped', ms[-1])
rows = [{'month': m, **{n: (f"{got[n][m]:.2f}" if 'price' in n else f"{got[n][m]:.0f}") if m in got[n] else '' for n in MAIN}} for m in ms]
for r in rows:
    assert all(v or (n == 'lng_price_usd_per_mcf' and r['month'] < START) for n, v in r.items()), ('blank', r)
    if r['month'] >= START: assert 100 < int(r['lng_mmcf']) < 2_000_000 and 2 < float(r['lng_price_usd_per_mcf']) < 40, ('implausible', r)
    parts = sum(int(r[n]) for n in ('lng_mmcf', 'pipeline_canada_mmcf', 'pipeline_mexico_mmcf')); assert abs(int(r['all_exports_mmcf']) - parts) <= max(300, .01 * parts), ('parts do not add up', r, parts)
vessel = column('Data 1', head['Data 1'].index('Liquefied U.S. Natural Gas Exports by Vessel (MMcf)'))
again = column('Data 1', head['Data 1'].index('Liquefied U.S. Natural Gas Re-Exports (MMcf)'))
out, seen = [], set()
for c, h in enumerate(head['Data 1']):
    m = re.fullmatch(r'(?:Liquefied U\.S\. Natural Gas|U\.S\. Liquefied Natural Gas) Exports by Vessels? (?:to|from) (.+?) \((?:MMcf|Million Cubic Feet)\)', h)
    if not m: assert 'by Vessel' not in h or h.endswith('by Vessel (MMcf)') or 'and Truck' in h, ('heading not understood', h); continue
    name = m[1]; assert name in ISO and name not in seen, ('new country name: add its code', name); seen.add(name)
    out += [{'month': d, 'country': {'Turkiye': 'Türkiye'}.get(name, name), 'iso3': ISO[name], 'lng_mmcf': f'{v:.0f}'} for d, v in column('Data 1', c).items() if d >= START and v > 0]
assert len(seen) >= 53, ('countries gone', len(seen))
for m in ms:
    if m < START: continue
    t = sum(int(r['lng_mmcf']) for r in out if r['month'] == m); assert abs(t - vessel[m]) <= max(30, again.get(m, 0) + 30), ('countries do not add up to the total', m, t, vessel[m])
f = ROOT / 'data' / 'lng-by-country.csv'
if f.exists():   # countries mixed up: many published cargoes gone or very different
    old = {(r['month'], r['country']): int(r['lng_mmcf']) for r in csv.DictReader(open(f))}; new = {(r['month'], r['country']): int(r['lng_mmcf']) for r in out}
    odd = [k for k, v in old.items() if abs(new.get(k, 0) - v) > max(500, .25 * v)]; assert len(odd) <= 25, ('country history rewritten', len(odd), odd[:4])
out.sort(key=lambda r: (r['month'], r['country']))
for name, t in (('monthly', rows), ('lng-by-country', out)):
    with open(ROOT / 'data' / f'{name}.csv', 'w', newline='') as h:
        w = csv.DictWriter(h, list(t[0]), lineterminator='\n'); w.writeheader(); w.writerows(t)
print(len(rows), 'months to', ms[-1], '|', len(out), 'country rows,', len({r['country'] for r in out}), 'countries |', rows[-1])
