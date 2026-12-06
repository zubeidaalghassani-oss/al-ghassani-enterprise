# How the photoreal film was generated

Made on OpenArt on 6 December 2026. Four keyframe stills, then three clips that each run from one
keyframe to the next, so the clips join into one continuous descent. One more still is the airliner
that crosses the frame at cruising level.

| Step | Model | Settings | Credits each |
|---|---|---|---|
| Keyframe stills | Nano Banana Pro | 16:9, 2K | 40 |
| Clips | Veo 3.1, Fast tier, first and last frame | 1080p, 8 s, no audio | 280 |
| Airliner still | Nano Banana Pro, with the AGE logo as reference image | 1:1, 2K | 40 |

Total spent: 4 keyframe stills (160), 4 clips (1,120, including one retake of clip 1) and 2 airliner
stills (80, the first was white with the logo on the roof), 1,360 credits.

## Keyframes

1. **Space station, 408 km.** Image to image from `ref-408km.jpg`. "Photorealistic photograph of the
   International Space Station in orbit 408 km above the Persian Gulf, shot with a 35 mm lens from a
   spacecraft flying just above the station, camera looking straight down. The reference image is the
   exact ground below: keep its geography, coastline shapes, positions and scale unchanged [...]. Late
   afternoon sun raking low from the west [...]. The whole space station is visible in the right half of
   the frame [...]. The centre of the frame, over Dubai, stays clear of the station."
2. **Dubai coast, 40 km.** Image to image from `ref-40km.jpg`. "Photorealistic aerial photograph taken
   from the stratosphere 40 km above Dubai, camera looking straight down. The reference image is the
   exact ground: keep its geography, coastline, positions and scale unchanged [...]. Golden hour: the
   sun very low in the west over the sea, long shadows stretching east from the towers [...]."
3. **Downtown at sunset.** Text to image. "Photorealistic aerial photograph of Downtown Dubai at sunset,
   taken from a helicopter about 2,500 metres above the ground, camera tilted steeply down [...]. The
   Burj Khalifa stands in the exact centre of the frame [...] Burj Lake with the Dubai Fountain, the low
   wide roof of The Dubai Mall, the Address Downtown tower [...]."
4. **Burj Khalifa at dusk.** Image to image from keyframe 3. "The same real place as the reference image,
   about twenty minutes later at blue hour just after sunset. The camera has flown down and in [...]. The
   Burj Khalifa stands in the exact centre of the frame and dominates it [...] an orange and magenta
   afterglow that fades up into a deep indigo sky."

Every prompt ends with "No text, no logos" and asks for a full-frame camera look and true-to-life colour.
Subjects are kept in the centre of the frame so that the phone film can be a centre crop.

## Clips

Each prompt opens with "One continuous unbroken shot, no cuts" and ends with "The shot ends exactly on
the last frame".

1. **Keyframe 1 to 2.** The camera passes the station and descends straight down toward the Dubai coast.
   The first take drew white speed streaks across the frame. The retake added: "The air is perfectly
   clear and still. There are no clouds rushing past, no white streaks, no speed lines, no light rays, no
   warp or hyperspace effect", and asked for a steady, even speed.
2. **Keyframe 2 to 3.** The camera plunges through thin cloud toward Downtown, then tilts up so that the
   Burj Khalifa rises into the centre of the frame.
3. **Keyframe 3 to 4.** The camera glides down around the tower and tilts up to the horizon while sunset
   turns to blue hour and the city lights come on.

## The airliner

One still, image to image with the AGE logo as the reference: "Photorealistic air-to-air photograph of
an Airbus A380-800 [...] in cruise flight, photographed from another aircraft flying higher and off to
its left side: a three-quarter view from above and to the side [...]. Livery: the whole aircraft is
painted in one deep navy blue colour scheme [...] with thin gold pinstripe trim lines [...]. No white
paint anywhere. The logo in the reference image, the interlaced gold AGE monogram, is reproduced exactly
in metallic gold: once very large on the left side of the forward fuselage [...] and once on the left
face of the navy tail fin [...]. Lighting: warm low golden-hour sunlight coming from the top-left [...].
Background: one perfectly flat, uniform, solid pure magenta colour (#FF00FF) [...] like a chroma key
screen: no sky, no clouds, no ground, no gradient, no cast shadow, no contrails".

The flat magenta field is what lets `cutout.py` lift the aircraft off its background. The contrails are
not generated: `flyby.py` draws them. `plane/a380-navy.json` holds the points `flyby.py` needs from the
still (nose, tail, and where each engine's exhaust leaves the nacelle).

## Joining and finishing

The generator reaches each end keyframe about seven frames before the clip ends and then drifts, and it
holds still at the start and end of a clip. `assemble.py` cuts each clip at its closest match to the next
clip's first frame, dissolves the last ten frames into it, and drops frames where nothing moves.

Clip 2 has a second fault. About 2.6 seconds in, the generator does not fly from the high view to the
Downtown view: it fades one picture into the other while both stand still, which shows as a double
exposure. `transition.py` throws those 17 frames away and builds 22 new ones from the clean frame on
each side: one camera move (a 46 degree roll and a push in) carries the tower in the first frame onto
the tower in the second, with real motion blur, while the camera falls through a thin cloud deck.

`flyby.py` then draws the airliner and its four contrails over frames 156 to 224, and `finish.py` trims
the thin black lines the generator leaves at the top and bottom of every frame and cuts the phone film.
Three 8 second clips become one 19.7 second film of 473 frames.
