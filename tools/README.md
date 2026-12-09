# NepByte content tools

## Brand
- Colours: red `#E8213F` (primary), light red `#F64459`, deep red `#9B031A`, navy `#060F35`, mid navy `#0B1A4A`, accent blue `#13307E`, white text, soft text `#CFD6F5`.
- Font: Poppins (Bold for headlines, Medium/Regular for body).
- Logo: `brand/nepbyte-logo-transparent.png` (never stretch; keep aspect ratio).
- Tagline: "Where Ideas Go Digital". Contact: nepbyte.com · nepbyte.it@gmail.com · Bhaktapur, Nepal.
- Never invent testimonials, client numbers, prices, discounts or awards.

## Graphics (1080x1080)
`python3 gfx.py spec.json <repo-root>` renders each spec item to `<repo-root>/<file>`.
Templates: `tips`, `myth`, `service`, `question`, `cover`, `slide`, `cta`, `season`. See `batch1.json`.
Needs Playwright + Google Chrome at `/usr/bin/google-chrome` and the Poppins font.

## Short videos (1080x1920, 30 fps)
`python3 vid.py spec.json out.mp4` renders hook → numbered points → CTA, with an original synthesized backing track. See `v1.json`.
Preview stills first: `python3 vid.py spec.json x.mp4 --preview --stills previews/`.

## Publishing
- Media URL: `https://raw.githubusercontent.com/nepbyte-it-company-in-nepal/nepbyte-social-assets/main/<date>/<file>`
- Buffer: Facebook, Instagram, Google Business Profile (queue max 10 per channel on the free plan).
- Metricool: TikTok + YouTube Shorts (20 published posts per month on the free plan).
- LinkedIn: written into the campaign sheet; posted by hand.
