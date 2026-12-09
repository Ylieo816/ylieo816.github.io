# Leo Yao — Personal Website

Live site: https://ylieo816.github.io/

A single-page, static personal website (bio, news, experience, projects, publications, education). GitHub Pages publishes the root directory of `main`. No build step.

## Editing

- `index.html`: all content. Add a news item at the top of the `#news` list; keep it to the latest 5–6.
- `style.css`: layout and theme (light/dark follow the system setting).
- `assets/leo-headshot.jpg`: portrait shown on the page; `assets/og-image.jpg`: link-preview image.
- `work.html` and `work/*.html`: case study index and pages. **Generated** — edit `tools/build_work.py`, then run `python3 tools/build_work.py .` from the repo root. Diagrams are plain HTML/CSS (`.diagram` in `style.css`), so they follow the light/dark theme and stack vertically on phones.
- `content.json`: older structured reference content; not used by the page.

Open `index.html` in a browser to preview locally.
