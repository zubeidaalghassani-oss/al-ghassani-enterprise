"""Print the TEL constant for orbit.js: camera altitude and position sampled every STEP frames."""
import os, sys, json, math, importlib
STEP = 4
def run(portrait):
    if portrait: os.environ['PORTRAIT'] = '1'
    else: os.environ.pop('PORTRAIT', None)
    import render; importlib.reload(render)
    N, LEG = render.N, 120
    alt, lat, lon = [], [], []
    for i in range(0, N + LEG + 1, STEP):
        i = min(i, N + LEG - 1)
        if i < N:
            c = render.camera(i); alt.append(c['alt']); lat.append(c['lat']); lon.append(c['lon'])
        else:
            g = (i - (N - 1)) / LEG
            e = g * g * (3 - 2 * g)
            alt.append(math.exp(math.log(render.H1) + (math.log(0.12) - math.log(render.H1)) * e))   # down to roughly 120 m above the water
            lat.append(render.TGT[0] + (25.2048 - render.TGT[0]) * e); lon.append(render.TGT[1] + (55.2708 - render.TGT[1]) * e)
    r = lambda a, n: [round(v, n) for v in a]
    return dict(alt=[float(f'{v:.5g}') for v in alt], lat=r(lat, 3), lon=r(lon, 3))
print('const TEL = ' + json.dumps(dict(l=run(False), p=run(True)), separators=(',', ':')) + ';')
