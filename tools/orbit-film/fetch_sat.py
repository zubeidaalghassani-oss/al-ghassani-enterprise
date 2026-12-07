"""Download the satellite imagery the film is rendered from.

Sources (both served by the EOX WMS at tiles.maps.eox.at):
  - s2cloudless: Sentinel-2 cloudless 2016 by EOX IT Services GmbH, CC BY 4.0
    (contains modified Copernicus Sentinel data 2016), https://s2maps.eu
  - blackmarble: NASA Black Marble night lights, public domain

usage: fetch_sat.py <out_dir>      (about 30 MB, 38 JPEGs)
"""
import subprocess, os, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
BASE = 'https://tiles.maps.eox.at/wms'
LAT, LON = 25.16, 55.21          # centre of the nested patches; must match render.py


def get(name, layer, w, s, e, n, px_w, px_h):
    path = os.path.join(OUT, name)
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        return
    url = (f'{BASE}?service=WMS&request=GetMap&version=1.1.1&layers={layer}&styles=&srs=EPSG:4326'
           f'&bbox={w},{s},{e},{n}&width={px_w}&height={px_h}&format=image/jpeg')
    subprocess.run(['curl', '-sS', '--retry', '3', '-m', '240', '-o', path, url])
    print(name, os.path.getsize(path) if os.path.exists(path) else 'MISSING', flush=True)


# nested patches centred on Dubai, each half the width of the one before, fetched as four 2048 px quadrants
for h in [0.2, 0.4, 0.8, 1.6, 3.2, 6.4, 12.8, 25.6]:
    for qi, (dx0, dx1) in enumerate([(-h, 0), (0, h)]):
        for qj, (dy0, dy1) in enumerate([(0, h), (-h, 0)]):      # qj 0 = north half, 1 = south half
            get(f's2_h{h}_x{qi}_y{qj}.jpg', 's2cloudless', round(LON + dx0, 6), round(LAT + dy0, 6), round(LON + dx1, 6), round(LAT + dy1, 6), 2048, 2048)
# whole-world layers as west and east halves
for layer in ['s2cloudless', 'blackmarble']:
    get(f'{layer}_world_W.jpg', layer, -180, -90, 0, 90, 4096, 4096)
    get(f'{layer}_world_E.jpg', layer, 0, -90, 180, 90, 4096, 4096)
