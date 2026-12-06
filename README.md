# Al Ghassani Enterprises: "Orbit to Dubai" design

This branch (`redesign/orbit-to-dubai`) is a new homepage design for [alghassani.com](https://alghassani.com). It opens with a film that descends from geostationary orbit to the Dubai skyline, and the visitor's scroll is the playhead: scroll down and the camera falls toward Dubai, scroll up and it climbs back to orbit.

It branches from `redesign/northbank-dubai-photorealistic` and keeps that design's content and sections below the film. The live site deploys from `main` only, so nothing here is live until it is merged.

![Title frame: Earth from geostationary orbit with the AGE headline](docs/screenshots/01-orbit.jpg)

## The descent

| | |
|---|---|
| ![The Gulf from 4,300 km](docs/screenshots/02-the-gulf.jpg) | ![The Emirates from 470 km](docs/screenshots/03-the-emirates.jpg) |
| **01 · The Gulf.** The Arabian Peninsula fills the frame and the first chapter caption arrives. | **02 · The Emirates.** The UAE coast, from Abu Dhabi to the Musandam peninsula. |
| ![Dubai from 57 km](docs/screenshots/04-dubai.jpg) | ![Dropping through cloud above the skyline](docs/screenshots/05-through-the-clouds.jpg) |
| **03 · Dubai.** Palm Jumeirah, the World islands and the city grid. | The camera drops through a cloud layer lit by the sunset. |

![Arrival: the Dubai skyline at golden hour with the call to action](docs/screenshots/06-arrival.jpg)

**04 · Arrival.** The film ends on the skyline photograph and the main call to action.

On phones the film has its own portrait framing:

![Four phone screenshots: orbit, the Gulf, Dubai and arrival](docs/screenshots/07-phone.jpg)

## Main features

- **Scroll is the playhead.** The film never plays on its own. `orbit.js` turns scroll position into a film time, eases the playhead toward it and seeks the video frame by frame, so the descent stops when the visitor stops and reverses when they scroll back.
- **Real satellite imagery.** The 18 second zoom is rendered from Sentinel-2 imagery of the actual Gulf coast, so the Palm Jumeirah and the Dubai street grid in the film are the real ones. The night side of the globe shows real city lights.
- **Flight instruments.** A live altitude readout (35,786 km down to the water), the camera's latitude and longitude, a timecode, and a logarithmic altitude rail that marks geostationary orbit, GPS, the space station, the edge of space, airliner height and the Burj Khalifa.
- **Four chapters.** The Gulf, the Emirates, Dubai and Arrival each bring a headline in on the film's own timing, using copy from the existing site.
- **Desktop and phone films.** A 16:9 film in two sizes and a separate 9:16 film for phones, chosen by screen shape and size.
- **Fallbacks.** Six stills stand in for the film while it loads or on a data-saver connection. With reduced motion or without JavaScript the page shows the static skyline hero instead.

![Static hero shown with reduced motion or without JavaScript](docs/screenshots/08-static-fallback.jpg)

## Run it locally

The site is static, with no build step:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Then open <http://localhost:8080>. The contact form posts to the live form service even when run locally.

## How the film is made

The scripts are in `tools/orbit-film/` and need Python 3 with NumPy and Pillow, plus ffmpeg.

1. `fetch_sat.py <sat_dir>` downloads the imagery: a whole-world mosaic and eight nested patches centred on Dubai, each half the width of the one before (about 30 MB).
2. `render.py <sat_dir> <frames_dir>` ray-traces a textured globe from a camera that starts at geostationary altitude and descends on a logarithmic curve, with a low afternoon sun, atmosphere and stars. Set `PORTRAIT=1` for the phone framing. It writes 432 frames.
3. `final_leg.py <last_frame> <skyline_image> <frames_dir> 432` adds 120 frames that drop through cloud and come out on the skyline photograph.
4. `build_assets.sh <frames_landscape> <frames_portrait> assets/orbit` encodes the three videos and the stills. The videos have a keyframe every four frames and no B-frames, which is what makes frame-accurate scrubbing cheap.
5. `telemetry.py` prints the altitude and position table that `orbit.js` uses for the instruments.

## Files

| Path | What it is |
|---|---|
| `index.html` | The homepage, with the film stage in place of the old hero |
| `orbit.css`, `orbit.js` | The film stage, the instruments and the scroll scrubber |
| `home.css`, `home.js` | The rest of the page, unchanged apart from one guard for the old hero |
| `assets/orbit/` | The films (`descent-1600.mp4` 14 MB, `descent-960.mp4` 6 MB, `descent-portrait-720.mp4`) and twelve stills |
| `tools/orbit-film/` | The scripts that render and encode the film |
| `docs/screenshots/` | The screenshots in this README |

## Credits and things to know

- Satellite imagery: [Sentinel-2 cloudless](https://s2maps.eu) by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016), licensed CC BY 4.0. The licence requires this credit, so it also appears in the corner of the film and in the page footer. Night lights: NASA Black Marble.
- The imagery is from 2016, so recent construction is missing from the satellite view.
- The skyline photograph and the founder portrait are AI-generated. The skyline is a composite that places Dubai's landmarks side by side, not a real viewpoint.
- The altitude and position readouts are the render camera's true values during the zoom. The last five seconds, from the cloud layer to the skyline, are an artistic transition, and the readouts there are interpolated.
- The scroll-film technique follows the scroll-scrubbed films in the [Brandmotion](https://brandmotion.dev) catalogue. No Brandmotion source code is used.
