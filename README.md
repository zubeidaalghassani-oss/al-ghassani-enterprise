# Al Ghassani Enterprises: the live website

This branch (`main`) is the website that is live at [alghassani.com](https://alghassani.com). It is the site for Al Ghassani Enterprises (AGE), a growth advisory firm in Dubai: a homepage, a client workspace, a printable corporate profile and a slide deck.

Every push to `main` is published straight to the live site by GitHub Pages, so a change here is a change to the public site. The redesigns live on their own branches (listed at the end) and are not live.

![Homepage hero in the light theme](docs/screenshots/01-home-hero.jpg)

## The homepage

| | |
|---|---|
| ![The same hero in the dark theme](docs/screenshots/02-dark-theme.jpg) | ![GCC Strategic Ecosystem: objective explorer, map and animated network](docs/screenshots/03-gcc-ecosystem.jpg) |
| **Light and dark themes.** The sun and moon button in the header switches theme, and the choice is remembered. Public pages open in light, the client workspace in dark. | **GCC Strategic Ecosystem.** Four objectives (enter the UAE, raise capital, find partners, implement AI), a map of AGE's footprint and an animated network of capabilities. Picking an objective highlights the matching points. Shown in the dark theme. |
| ![Our Solutions: the AGE product cards](docs/screenshots/04-solutions.jpg) | ![The four step Strategic Pathway](docs/screenshots/05-pathway.jpg) |
| **Eight solutions.** AGE Launch, Connect, Scale, AI, Capital, Trade, Sports and Hospitality, each with a one line promise. | **The Strategic Pathway.** Four steps from first evaluation to accelerated scale. |
| ![Case Studies and Insights cards](docs/screenshots/06-case-studies.jpg) | ![The inquiry form](docs/screenshots/07-contact.jpg) |
| **Case studies and insights.** Cards are read from a Google Sheet, so they can be edited without touching the code. Three built-in cards show if the sheet cannot be reached. | **Inquiry form.** Requests are sent to the Chairman's Office by email through the Web3Forms service. |

On phones the page becomes a single column with a menu drawer:

![Four phone screenshots: hero, solutions, case studies and the inquiry form](docs/screenshots/11-phone.jpg)

## The other pages

| | |
|---|---|
| ![Corporate profile page](docs/screenshots/09-corporate-profile.jpg) | ![Slide four of the corporate presentation](docs/screenshots/10-presentation.jpg) |
| **Corporate profile** (`profile.html`). A document-style company profile with an "Export Profile as PDF" button that opens the print dialog. | **Corporate presentation** (`presentation.html`). A seven slide deck with arrow navigation and a "Download PDF Deck" button that opens the print dialog. |

![Client workspace lock screen](docs/screenshots/08-client-workspace.jpg)

**Client workspace** (`portal.html`), reached from "Sign In". It is a demonstration dashboard, not a real login: an overview, a growth assessment with eight sliders and a score, a deal pipeline, a document vault and a table of site traffic. See the note about it under "Things to know".

## Main features

- **Region and currency.** The header selector switches between GCC (AED), Europe (EUR) and Global (USD) and updates the hero badge and the figures on the page.
- **Theme switch.** Light and dark themes, remembered between visits.
- **Objective explorer.** The four objectives drive the text panel, the map and the animated network together.
- **Editable case studies.** The cards come from the "Insights" tab of a Google Sheet, with a built-in fallback.
- **Inquiry form.** Sent through Web3Forms to info@alghassani.com.
- **Visitor log.** `visitor-notifier.js` records each page view (page, time, approximate city and country, network, referrer and device) in the visitor's own browser, and the client workspace has a traffic table that reads it. Email and Discord alerts for each visit are built in, but they only send once a key is set, and this branch does not set one.
- **Mobile view preview.** On a computer, a floating "Mobile View" button previews the phone layout.
- **Brand kit.** `brand/` holds a business card, a letterhead and LinkedIn graphics, and `age_design_system.md` documents the colours, type and spacing.

## Run it locally

The site is static, with no build step:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Then open <http://localhost:8080>. The icons and fonts load from the internet. The inquiry form posts to the live form service even when run locally, so a test submission reaches the real inbox.

## Files

| Path | What it is |
|---|---|
| `index.html` | The homepage |
| `portal.html` | The client workspace demonstration |
| `profile.html` | The printable corporate profile |
| `presentation.html` | The seven slide deck |
| `index.css`, `main.js` | Styles and behaviour shared by all four pages |
| `visitor-notifier.js` | The visitor log, traffic reports and form notifications |
| `brand/`, `age_design_system.md` | Brand kit and design guidelines |
| `age_digital_assets/`, `age_digital_assets.zip` | An older packaged copy of the site and brand files |
| `.github/workflows/deploy.yml`, `CNAME` | Publishing to GitHub Pages at alghassani.com |
| `docs/screenshots/` | The screenshots in this README |

## Things to know

- **Pushing is publishing.** Everything in this branch is served by the live site, including this README and the screenshots.
- **The client workspace does not unlock.** On `portal.html` the script stops with an error because `main.js` looks for an element named `res-expansion-status` that the page does not have. The lock screen above stays up and "Establish Connection" does nothing. The other three pages are not affected.
- **Two panels are hard to read in the light theme.** In the GCC Strategic Ecosystem section the map's detail card shows dark text on a dark card and the animated network sits on a grey panel. Both read correctly in the dark theme, which is why that screenshot uses it.
- **The inquiry form reports success even when sending fails.** If the form service cannot be reached, the visitor still sees "Advisory Request Processed" and the request may never arrive.
- **Figures are illustrative.** The workspace numbers and the region figures are written into the page, not drawn from live data.
- **Visitor data.** Each page view asks ipapi.co for the visitor's approximate location from their IP address, including when the site is run locally.

## Other branches

| Branch | What it is |
|---|---|
| `redesign/northbank-dubai-drawn` | New homepage layout with an illustrated Dubai skyline |
| `redesign/northbank-dubai-photorealistic` | The same layout with a photographic skyline and the current founder portrait |
| `redesign/northbank-dubai-merged` | An earlier snapshot of the photographic version, kept for history |
| `redesign/orbit-to-dubai` | The photographic version with a scroll film that descends from orbit to Dubai |
