# Combine per-city files into marriott.json for the app. Usage: python3 merge.py out_dir marriott.json
import json, glob, os, sys, time
out_dir, dest = sys.argv[1], sys.argv[2]
cities = {}
for f in sorted(glob.glob(os.path.join(out_dir, '*.json'))):
    if os.path.basename(f) == '_summary.json': continue
    d = json.load(open(f, encoding='utf-8'))
    code = d.get('city') or os.path.basename(f)[:-5]
    hs = [{k: h[k] for k in ('n', 'lat', 'lon', 'b', 't') if k in h} for h in d.get('hotels', [])]
    cities[code] = {'updated': d.get('updated', ''), 'hotels': hs}
out = {'updated': time.strftime('%Y-%m-%d'), 'source': 'OpenStreetMap via Nominatim (refreshed monthly)', 'cities': cities}
json.dump(out, open(dest, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('cities', len(cities), 'hotels', sum(len(c['hotels']) for c in cities.values()))
