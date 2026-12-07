"""Reference views for the photoreal keyframes.

Renders the real ground, straight down and centred on the Burj Khalifa, from Sentinel-2 imagery
(see ../fetch_sat.py and ../render.py). The image model is given these views so that the coast,
the islands and the city sit where they really are.

usage: ref.py <sat_dir> <out_dir>
"""
import sys, math, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import render as R

BK = (25.1972, 55.2744)     # Burj Khalifa
R.TGT = BK
sat, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
R.load(sat)


def view(alt_km, fov_deg, name):
    R.FOVY = math.radians(fov_deg)
    R.camera = lambda i, n=None: dict(p=1, u=1.0, alt=alt_km, lat=BK[0], lon=BK[1], roll=0.0, shift=(0.0, 0.0))
    img, _ = R.render(0, 1920, 1080, 1.5)
    img.save(os.path.join(out, name + '.jpg'), quality=93)
    print(name, flush=True)


view(408, 62, 'ref-408km')    # the space station's altitude: the Gulf, Hormuz and the Emirates
view(40, 40, 'ref-40km')      # the Dubai coast: Palm Jumeirah, The World, the Creek
view(12, 40, 'ref-12km')
