# Al Ghassani Enterprises: "Northbank Dubai" design, drawn skyline

This branch (`redesign/northbank-dubai-drawn`) is a new homepage design for [alghassani.com](https://alghassani.com). It rebuilds the homepage on a dark navy and gold editorial layout, and opens on an illustrated Dubai skyline at sunset that is drawn in code, not a photograph.

It branches from `main` and changes the homepage only. The client workspace, corporate profile and presentation pages are the same as on `main`. The live site deploys from `main` only, so nothing here is live until it is merged.

![Hero: the illustrated Dubai skyline at sunset with the AGE headline](docs/screenshots/01-hero.jpg)

## The page, top to bottom

| | |
|---|---|
| ![Solutions ticker, approach statement and four counting numbers](docs/screenshots/02-approach.jpg) | ![Objective tabs with "Raise capital" selected](docs/screenshots/03-objectives.jpg) |
| **Approach and numbers.** A ticker of the eight AGE solutions runs under the hero. The four figures count up as they scroll into view. | **What brings you to the Gulf?** Four objectives. Each one swaps in its own line drawing, a short answer and the AGE solution that leads the work. |
| ![The eight AGE solutions in a grid](docs/screenshots/04-solutions.jpg) | ![The four step strategic pathway](docs/screenshots/05-pathway.jpg) |
| **Eight ways we open doors.** AGE Launch, Connect, Scale, AI, Capital, Trade, Sports and Hospitality. | **The strategic pathway.** Four steps from evaluation to accelerated scale. |
| ![Founder card with portrait, biography and quote](docs/screenshots/06-founder.jpg) | ![Three case study cards](docs/screenshots/07-case-studies.jpg) |
| **Founder.** A portrait card for Yahya Al Ghassani beside his message, his quote and AGE's six values. | **Outcomes, not slides.** Three case studies, each as problem, solution and outcome. |

![The inquiry form beside the three steps that follow a request](docs/screenshots/08-contact.jpg)

**Request a strategic session.** The inquiry form sits beside the three steps that follow a request.

On phones the skyline is reframed around the Burj Khalifa and the objective tabs become a row of chips:

![Four phone screenshots: hero, objectives, founder and the inquiry form](docs/screenshots/09-phone.jpg)

## Main features

- **A skyline drawn in code.** The hero is layered vector artwork inside `index.html`: the sky, far towers, mid towers, the waterfront and the landmark labels. It names eight landmarks: Cayan Tower, Emirates Towers, Burj Khalifa, Museum of the Future, Dubai Frame, Burj Al Arab, Ain Dubai and Atlantis. There is no image file to download, and it stays sharp at any screen size.
- **Depth on pointer and scroll.** The layers shift by different amounts as the pointer moves and as the page scrolls, so nearer buildings travel further than the sky.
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
| `index.html` | The redesigned homepage, including the skyline artwork |
| `home.css`, `home.js` | Styles and behaviour for the homepage only |
| `assets/founder-portrait.jpg` | The founder portrait |
| `age-mark.png`, `logo-240.png` | The AGE mark used in the header and as the page icon |
| `portal.html`, `profile.html`, `presentation.html`, `index.css`, `main.js` | The other pages, unchanged from `main` |
| `docs/screenshots/` | The screenshots in this README |

## Credits and things to know

- The layout follows the Northbank Capital design in the [Brandmotion](https://brandmotion.dev) catalogue, recoloured to AGE navy and gold.
- The skyline is an illustration that places Dubai's landmarks side by side. It is not a real viewpoint.
- The founder portrait is AI-generated from reference photos. This branch has the first version, in a white kandura with a ghutra and agal. The later portrait is on `redesign/northbank-dubai-photorealistic`.

## Related branches

| Branch | What it is |
|---|---|
| `main` | The live site |
| `redesign/northbank-dubai-photorealistic` | This layout with a photographic skyline and the current founder portrait |
| `redesign/northbank-dubai-merged` | An earlier snapshot of the photographic version, kept for history |
| `redesign/orbit-to-dubai` | The photographic version with a scroll film that descends from orbit to Dubai |
