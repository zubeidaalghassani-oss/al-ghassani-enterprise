# Al Ghassani Enterprises: "Space station to the Burj Khalifa" design

This branch (`redesign/orbit-to-dubai-photoreal`) is a homepage design for [alghassani.com](https://alghassani.com). It opens with a photoreal film that falls from the International Space Station to the Burj Khalifa at dusk, and the visitor's scroll is the playhead: scroll down and the camera descends, scroll up and it climbs back to orbit.

It branches from `redesign/orbit-to-dubai`, which has the same page with a film rendered from satellite imagery, and keeps that design's content and sections below the film. The live site deploys from `main` only, so nothing here is live until it is merged.

![Title frame: the space station above the Gulf with the AGE headline](docs/screenshots/01-space-station.jpg)

## The descent

| | |
|---|---|
| ![The coast of the Emirates from about 200 km](docs/screenshots/02-the-gulf.jpg) | ![Dubai from 40 km](docs/screenshots/03-dubai.jpg) |
| **01 · The Gulf.** The camera has passed the station and the coast of the Emirates fills the frame. | **02 · Dubai.** Palm Jumeirah, The World islands, the Creek and the city grid at golden hour. |
| ![A navy Airbus A380 with the AGE logo crossing above Dubai, trailing four contrails](docs/screenshots/04-airliner.jpg) | ![Above Downtown at sunset](docs/screenshots/05-downtown.jpg) |
| **Airliner level.** At 11 km an Airbus A380 in AGE colours crosses the frame, trailing four contrails. Then the camera falls through a thin cloud deck. | **03 · Downtown.** The Burj Khalifa, Burj Lake and The Dubai Mall at sunset. |

![Arrival: the Burj Khalifa lit at dusk with the call to action](docs/screenshots/06-arrival.jpg)

**04 · Arrival.** Sunset turns to blue hour, the city lights come on, and the film ends on the tower with the main call to action.

On phones the film is a portrait crop of the same footage:

![Four phone screenshots: the space station, Dubai, Downtown and arrival](docs/screenshots/07-phone.jpg)

## Main features

- **Scroll is the playhead.** The film never plays on its own. `orbit.js` turns scroll position into a film time, eases the playhead toward it and seeks the video frame by frame, so the descent stops when the visitor stops and reverses when they scroll back.
- **Photoreal film with real geography.** The film is AI-generated: four keyframe stills and three clips between them, made on OpenArt (Nano Banana Pro and Veo 3.1), plus one still of the airliner. The two views from altitude were generated from real satellite views of the Gulf coast, so Palm Jumeirah, The World islands and the Creek sit where they really are.
- **An A380 in company colours.** As the readout reaches airliner height, a navy Airbus A380 with the gold AGE logo on its side and tail crosses the frame with four contrails. The aircraft is one generated still, cut out and flown through the film by `flyby.py`, which also draws the contrails.
- **Flight instruments.** An altitude readout (408 km down to 500 m), the position of the Burj Khalifa, a timecode, and a logarithmic altitude rail that marks the space station, the edge of space, the stratosphere, airliner height and the top of the Burj Khalifa.
- **Four chapters.** The Gulf, Dubai, Downtown and Arrival each bring a headline in on the film's own timing, using copy from the existing site.
- **Desktop and phone films.** A 16:9 film in two sizes and a 9:16 crop for phones, chosen by screen shape and size.
- **Fallbacks.** Six stills stand in for the film while it loads or on a data-saver connection. With reduced motion or without JavaScript the page shows a static hero on the film's last frame.

![Static hero shown with reduced motion or without JavaScript](docs/screenshots/08-static-fallback.jpg)

## Run it locally

The site is static, with no build step:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Then open <http://localhost:8080>. The contact form posts to the live form service even when run locally.

## How the film is made

The scripts and the prompts are in `tools/orbit-film/`. They need Python 3 with NumPy and Pillow, plus ffmpeg. The generation itself was done on OpenArt.

1. `fetch_sat.py <sat_dir>` downloads Sentinel-2 imagery: a whole-world mosaic and eight nested patches centred on Dubai.
2. `photoreal/ref.py <sat_dir> <ref_dir>` renders the real ground straight down from 408 km and 40 km, centred on the Burj Khalifa. These are the reference views.
3. Four keyframe stills are generated from the references and the prompts in `photoreal/PROMPTS.md`: the space station, the Dubai coast, Downtown at sunset and the Burj Khalifa at dusk. A fifth still is the A380, generated with the AGE logo as its reference.
4. Three 8 second clips are generated, each from one keyframe to the next.
5. `photoreal/assemble.py <film_dir> <clip1_frames> <clip2_frames> <clip3_frames>` joins the clips where they meet, dissolves the joins and drops the frames where the generator holds still.
6. `photoreal/transition.py <film_dir>/l <film2_dir>/l` rebuilds the one passage where the generator cross-faded between two views instead of flying between them: a single camera move through a thin cloud deck.
7. `photoreal/cutout.py <airliner_still.png> <cutout.png>` lifts the A380 off its flat background, and `photoreal/flyby.py <film2_dir>/l <cutout.png> photoreal/plane/a380-navy.json` flies it through the film with its contrails.
8. `photoreal/finish.py <film2_dir> 6.375 13.125` trims the generator's letterbox lines and cuts the phone film. The result is 473 frames, 19.7 seconds.
9. `photoreal/build_assets.sh <film2_dir> <last_keyframe.png> assets/orbit` encodes the three videos and cuts the stills. The videos have a keyframe every eight frames and no B-frames, which keeps seeking cheap.

## Files

| Path | What it is |
|---|---|
| `index.html` | The homepage, with the film stage in place of the old hero |
| `orbit.css`, `orbit.js` | The film stage, the instruments and the scroll scrubber |
| `home.css`, `home.js` | The rest of the page |
| `assets/orbit/` | The films (`iss-1600.mp4` 17 MB, `iss-960.mp4` 8 MB, `iss-portrait.mp4` 9 MB), twelve stills and the static hero |
| `tools/orbit-film/` | The reference renderer, the prompts and the scripts that join and encode the film |
| `docs/screenshots/` | The screenshots in this README |

## Credits and things to know

- The film, the static hero and the founder portrait are AI-generated. The film is an artist's impression: details of buildings, streets and the space station are invented by the model and will not all match the real ones.
- The altitude readout is approximate. It is interpolated between the heights the keyframes were composed for, because a generated film has no real camera to read.
- The A380 in AGE colours is an illustration, not a photograph of a real aircraft.
- The reference views were rendered from [Sentinel-2 cloudless](https://s2maps.eu) by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016), licensed CC BY 4.0. The page footer carries this credit.
- The scroll-film technique follows the scroll-scrubbed films in the [Brandmotion](https://brandmotion.dev) catalogue. No Brandmotion source code is used.
