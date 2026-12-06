# How the photoreal film was generated

Made on OpenArt on 6 December 2026. Four keyframe stills, then three clips that each run from one
keyframe to the next, so the clips join into one continuous descent.

| Step | Model | Settings | Credits each |
|---|---|---|---|
| Keyframe stills | Nano Banana Pro | 16:9, 2K | 40 |
| Clips | Veo 3.1, Fast tier, first and last frame | 1080p, 8 s, no audio | 280 |

Total spent: 4 stills (160) and 4 clips (1,120, including one retake of clip 1), 1,280 credits.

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

## Joining

The generator reaches each end keyframe about seven frames before the clip ends and then drifts, and it
holds still at the start and end of a clip. `assemble.py` cuts each clip at its closest match to the next
clip's first frame, dissolves the last ten frames into it, and drops frames where nothing moves. Three
8 second clips become one 19.5 second film.
