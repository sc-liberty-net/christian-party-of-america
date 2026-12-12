# Christian Party of America: Website Redesign Concept

An unofficial redesign concept for [christianpartyofamerica.com](https://christianpartyofamerica.com/). The official site remains the party's own; this one is marked as a concept on every page and is hidden from search engines.

Live preview: https://sc-liberty-net.github.io/christian-party-of-america/

## What Is In It

- All 14 pages of the current site, with the platform and the responses to objections as real web pages instead of PDF downloads.
- A route through the site: progress ring in the header, visited pages remembered on the device, "page N of 14" stepper and next/previous cards.
- "On this page" rail that follows the reader, breadcrumbs and a reading progress bar.
- Documents linked to each other, with preview cards on hover, focus or tap.
- Glossary tooltips, a filter for the objections, founder filters for the heritage quotes, a live countdown to the monthly call.
- Scroll reveals and motion that switch off for visitors who ask for reduced motion. Light and dark mode.
- No forms, no tracking, no outside scripts or fonts.

## How It Is Built

Plain HTML, CSS and JavaScript. `build.py` assembles the page fragments in `content/` and the files in `assets/` into `docs/`, which GitHub Pages serves.

```
python build.py
```

## Content

The text, the shield logo and the linked PDFs belong to the Christian Party of America. The PDFs are linked on the party's own host, not copied here.
