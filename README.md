# Al Ghassani Enterprises: "Northbank Dubai" design, merged snapshot

This branch (`redesign/northbank-dubai-merged`) is a snapshot of the "Northbank Dubai" homepage redesign for [alghassani.com](https://alghassani.com), taken when its two versions were brought onto one branch: the illustrated skyline and the photographic skyline.

The photographic version was built on top of the illustrated one, so the homepage here is the photographic version. The illustrated hero is in this branch's history, not on the page. Work continued on the two branches named below, so this branch is kept for reference and is not where new changes go.

![Hero: the Dubai skyline at golden hour with the AGE headline](docs/screenshots/01-hero.jpg)

## What is on this branch

| | |
|---|---|
| ![The hero on a wide screen, with the photograph at the right](docs/screenshots/04-wide-screen.jpg) | ![Objective tabs with "Raise capital" selected](docs/screenshots/02-objectives.jpg) |
| **Photographic hero.** On screens 16:9 and wider the whole photograph sits at the right and fades into a matching gradient on the left. | **Objective tabs.** Four objectives, each with its own line drawing, a short answer and the AGE solution that leads the work. |

![Founder card showing the initials YA in place of a portrait](docs/screenshots/03-founder.jpg)

**Founder card with initials.** This snapshot was taken before the founder portrait was added, so the card shows the initials "YA". That is the one visible difference from `redesign/northbank-dubai-photorealistic`.

On phones:

![Four phone screenshots: hero, objectives, founder and the inquiry form](docs/screenshots/05-phone.jpg)

## How it differs from the other redesign branches

| Branch | Hero | Founder card |
|---|---|---|
| `redesign/northbank-dubai-drawn` | Illustrated skyline drawn in code | First portrait, white kandura |
| `redesign/northbank-dubai-merged` (this branch) | Photograph | Initials "YA" |
| `redesign/northbank-dubai-photorealistic` | Photograph | Current portrait, dark kandura |
| `redesign/orbit-to-dubai` | Scroll film from orbit to Dubai | Current portrait, dark kandura |

For the full tour of the page, see the README on `redesign/northbank-dubai-photorealistic`. The sections are the same here.

## Run it locally

The site is static, with no build step:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Then open <http://localhost:8080>. The inquiry form posts to the live form service even when run locally, so a test submission reaches the real inbox.

## Files

| Path | What it is |
|---|---|
| `index.html` | The redesigned homepage |
| `home.css`, `home.js` | Styles and behaviour for the homepage only |
| `assets/dubai-skyline.jpg`, `assets/dubai-skyline-portrait.jpg` | The hero photograph and its upright crop for phones |
| `age-mark.png`, `logo-240.png` | The AGE mark used in the header and as the page icon |
| `portal.html`, `profile.html`, `presentation.html`, `index.css`, `main.js` | The other pages, unchanged from `main` |
| `docs/screenshots/` | The screenshots in this README |

## Credits and things to know

- The live site deploys from `main` only, so nothing here is live.
- The layout follows the Northbank Capital design in the [Brandmotion](https://brandmotion.dev) catalogue, recoloured to AGE navy and gold.
- The skyline photograph is AI-generated with Higgsfield. It is a composite that places Dubai's landmarks side by side, not a real viewpoint.
- The merge commit names the two versions by their earlier branch names, `redesign/northbank-dubai` and `redesign/northbank-dubai-photo`.
