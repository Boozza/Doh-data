# Marriott-family hotels per Invader city, from OpenStreetMap via Nominatim.
# Usage: python3 mar_nom.py cities.json out_dir
import json, re, sys, time, subprocess, urllib.parse, os
cities = json.load(open(sys.argv[1]))['cities']
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
MB = [('Ritz-Carlton','ritz.?carlton','L'),('St. Regis',r'st\.? ?regis','L'),('JW Marriott',r'\bjw marriott','L'),('Luxury Collection','luxury collection','L'),('W Hotels',r'^w hotels?$|\bw hotels?\b|^w [a-z]','L'),('EDITION',r'\bedition\b','L'),('Bvlgari','b[vu]lgari','L'),
 ('Autograph Collection','autograph collection','P'),('Tribute Portfolio','tribute portfolio','P'),('Le Méridien','m[ée]ridien','P'),('Westin','westin','P'),('Sheraton','sheraton','P'),('Renaissance',r'renaissance .*hotel|renaissance hotel','P'),('Delta Hotels','delta hotels','P'),('Gaylord','gaylord','P'),
 ('Courtyard','courtyard by|courtyard .*marriott|^courtyard ','S'),('AC Hotels',r'\\bac hotel','S'),('Aloft','aloft','S'),('Moxy','moxy','S'),('Four Points','four points','S'),('Residence Inn','residence inn','S'),('Fairfield','fairfield (inn|by)','S'),('SpringHill Suites','springhill','S'),('Element',r'^element\b|element by westin','S'),('TownePlace','towneplace','S'),('Protea','protea hotel','S'),('City Express','city express','S'),
 ('Marriott','marriott','P')]
KW = ['Marriott','Sheraton','Westin','Courtyard','Moxy','Renaissance','Ritz-Carlton','Aloft','Meridien','AC Hotel','Four Points','St. Regis','Residence Inn','Fairfield','Element','W Hotel','EDITION','Delta Hotels','Protea','SpringHill','TownePlace','Bvlgari','Autograph Collection','Tribute Portfolio','Luxury Collection']
def brand(name, tags):
    for b in MB:
        if re.search(b[1], tags.get('brand', ''), re.I): return b
    txt = ' | '.join(filter(None, [tags.get('brand'), tags.get('operator'), name]))
    for b in MB:
        if re.search(b[1], txt, re.I): return b
    return None
def nom(qs, vb):
    u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': qs, 'format': 'jsonv2', 'limit': 50, 'bounded': 1, 'viewbox': vb, 'extratags': 1})
    for a in range(3):
        r = subprocess.run(['curl', '-sS', '-m', '40', '-A', 'doh-hunt-planner/1.0 (personal use)', u], capture_output=True, text=True)
        try: return json.loads(r.stdout)
        except Exception: time.sleep(5 * (a + 1))
    return None
summary = {}
for code, v in cities.items():
    lo0, la0, lo1, la1 = v[:4]; p = 0.03
    vb = f'{lo0-p:.4f},{la1+p:.4f},{lo1+p:.4f},{la0-p:.4f}'
    seen, hs, fails = set(), [], 0
    for k in KW:
        j = nom(k, vb); time.sleep(1.1)
        if j is None: fails += 1; continue
        for e in j:
            if not (e.get('category') == 'tourism' or e.get('type') == 'hotel'): continue
            if e.get('type') not in ('hotel', 'apartment', 'guest_house', 'yes', 'motel'): continue
            name = e.get('name') or ''
            if not name: continue
            b = brand(name, e.get('extratags') or {})
            if not b or name.lower() in seen: continue
            seen.add(name.lower())
            hs.append({'n': name, 'lat': round(float(e['lat']), 6), 'lon': round(float(e['lon']), 6), 'b': b[0], 't': b[2]})
    if fails == len(KW): summary[code] = 'FAIL'; continue
    json.dump({'city': code, 'updated': time.strftime('%Y-%m-%d'), 'hotels': hs}, open(f'{out}/{code}.json', 'w'), ensure_ascii=False)
    summary[code] = len(hs); print(code, len(hs), flush=True)
json.dump(summary, open(f'{out}/_summary.json', 'w'))
print(json.dumps(summary))
