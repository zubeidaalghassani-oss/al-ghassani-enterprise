# Al Ghassani Enterprises: "Northbank Dubai" design, photographic skyline

This branch (`redesign/northbank-dubai-photorealistic`) is a new homepage design for [alghassani.com](https://alghassani.com). It uses the dark navy and gold editorial layout of `redesign/northbank-dubai-drawn`, and replaces that branch's illustrated skyline with a photographic view of Dubai at golden hour. It also carries the current founder portrait.

It changes the homepage only. The client workspace, corporate profile and presentation pages are the same as on `main`. The live site deploys from `main` only, so nothing here is live until it is merged.

![Hero: the Dubai skyline at golden hour with the AGE headline](docs/screenshots/01-hero.jpg)

## The hero photograph

| | |
|---|---|
| ![The hero on a wide screen, with the photograph at the right](docs/screenshots/09-wide-screen.jpg) | ![Founder card with the portrait in a dark kandura and white ghutra](docs/screenshots/06-founder.jpg) |
| **Wide screens.** On screens 16:9 and wider the whole photograph sits at the right, and its left edge fades into a matching sky and water gradient so the headline stays on open water. | **Founder portrait.** Yahya Al Ghassani in a dark kandura with a white ghutra tied in the hamdaniya style, beside his message, his quote and AGE's six values. |

On phones a separate upright crop of the photograph keeps the Burj Khalifa in frame:

![Four phone screenshots: hero, objectives, founder and the inquiry form](docs/screenshots/10-phone.jpg)

## The rest of the page

| | |
|---|---|
| ![Solutions ticker, approach statement and four counting numbers](docs/screenshots/02-approach.jpg) | ![Objective tabs with "Raise capital" selected](docs/screenshots/03-objectives.jpg) |
| **Approach and numbers.** A ticker of the eight AGE solutions runs under the hero. The four figures count up as they scroll into view. | **What brings you to the Gulf?** Four objectives. Each one swaps in its own line drawing, a short answer and the AGE solution that leads the work. |
| ![The eight AGE solutions in a grid](docs/screenshots/04-solutions.jpg) | ![The four step strategic pathway](docs/screenshots/05-pathway.jpg) |
| **Eight ways we open doors.** AGE Launch, Connect, Scale, AI, Capital, Trade, Sports and Hospitality. | **The strategic pathway.** Four steps from evaluation to accelerated scale. |
| ![Three case study cards](docs/screenshots/07-case-studies.jpg) | ![The inquiry form beside the three steps that follow a request](docs/screenshots/08-contact.jpg) |
| **Outcomes, not slides.** Three case studies, each as problem, solution and outcome. | **Request a strategic session.** The inquiry form sits beside the three steps that follow a request. |

## Main features

- **A photographic hero in two crops.** A landscape photograph for computers and tablets and an upright crop for tall phone screens, chosen by the shape of the screen.
- **Gentle depth.** The photograph drifts slightly with the pointer and moves slower than the page on scroll.
- **Objective tabs.** Enter the UAE, raise capital, find strategic partners and implement AI. The tabs work with the arrow keys.
- **Quiet motion.** Headlines, numbers and cards ease in as they are reached. Visitors who ask their device for reduced motion get a still page.
- **Honest form messages.** The inquiry form checks the name, email and company first, then shows either a confirmation or a clear error with the email address to use instead.
- **One typeface system.** Instrument Sans for text, Cormorant Garamond italics in gold for emphasis and IBM Plex Mono for labels.

## What this homepage leaves out

Compared with the homepage on `main`, this design does not have the light and dark theme switch, the region and currency selector, the GCC map and animated network, the client portal preview, or case studies read from the Google Sheet. The three case studies here are written into the page.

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
| `assets/dubai-skyline.jpg` | The hero photograph, landscape (2048 x 1360) |
| `assets/dubai-skyline-portrait.jpg` | The upright crop for phones (1140 x 2016) |
| `assets/founder-portrait.jpg` | The founder portrait |
| `age-mark.png`, `logo-240.png` | The AGE mark used in the header and as the page icon |
| `portal.html`, `profile.html`, `presentation.html`, `index.css`, `main.js` | The other pages, unchanged from `main` |
| `docs/screenshots/` | The screenshots in this README |

## Credits and things to know

- The layout follows the Northbank Capital design in the [Brandmotion](https://brandmotion.dev) catalogue, recoloured to AGE navy and gold.
- The skyline photograph is AI-generated with Higgsfield. It is a composite that places Dubai's landmarks side by side, not a real viewpoint.
- The founder portrait is AI-generated from reference photos. It went through four versions on this branch, and the dark kandura with the hamdaniya ghutra is the current one.

## Related branches

| Branch | What it is |
|---|---|
| `main` | The live site |
| `redesign/northbank-dubai-drawn` | This layout with an illustrated skyline drawn in code |
| `redesign/northbank-dubai-merged` | An earlier snapshot of this design, before the founder portrait |
| `redesign/orbit-to-dubai` | This design with a scroll film that descends from orbit to Dubai in place of the hero |
