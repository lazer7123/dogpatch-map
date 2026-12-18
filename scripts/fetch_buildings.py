"""Snapshot OSM building footprints around 615 22nd St into buildings.json (run by the GitHub Action)."""
import json, sys, time, urllib.parse, urllib.request

Q = '[out:json][timeout:120];way["building"](around:460,37.757872,-122.387696);out tags geom;'
HOSTS = ['https://overpass-api.de/api/interpreter',
         'https://overpass.kumi.systems/api/interpreter',
         'https://overpass.private.coffee/api/interpreter']
KEEP = ('name', 'height', 'building:levels')

def fetch(host):
    body = urllib.parse.urlencode({'data': Q}).encode()
    req = urllib.request.Request(host, data=body, headers={
        'User-Agent': 'dogpatch-map/1.0 (github.com/lazer7123/dogpatch-map)',
        'Accept': 'application/json',
        'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)

for attempt in range(3):
    for h in HOSTS:
        try:
            j = fetch(h)
            els = [{'tags': {k: e['tags'][k] for k in KEEP if k in e.get('tags', {})},
                    'geometry': [{'lat': round(g['lat'], 6), 'lon': round(g['lon'], 6)} for g in e['geometry']]}
                   for e in j.get('elements', []) if len(e.get('geometry', [])) > 2]
            if not els:
                raise ValueError('no buildings in response')
            json.dump({'source': 'OpenStreetMap contributors (ODbL)', 'elements': els},
                      open('buildings.json', 'w'), separators=(',', ':'))
            print(f'{len(els)} buildings from {h}')
            sys.exit(0)
        except Exception as e:
            print(f'{h}: {e}', file=sys.stderr)
    time.sleep(20)
sys.exit('all Overpass mirrors failed')
