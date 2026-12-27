# LKEconomy

**Live site: https://amilawjsr.github.io/lkeconomy/**

An interactive, mobile-first story of the Sri Lankan economy from 1940 to today, in plain language, compared with 15 Asian countries.

Open `index.html` in a browser. There is no build step and no dependency beyond two Google Fonts.

| File | What it holds |
|---|---|
| `index.html` | The page and its section text |
| `js/story.js` | Captions, eras, dominoes, 2026 figures and other written content |
| `js/meta.js` | Name, unit and plain-language meaning of every indicator |
| `js/charts.js` | Small SVG chart kit |
| `js/app.js` | The train, the race, sliders, report card and explorer |
| `img/` | Logo, phone icon and link-preview picture |
| `data/data.js` | Generated numbers |
| `scripts/build_data.py` | Rebuilds `data/data.js` |

## Updating the numbers

```
python3 scripts/build_data.py
```

Delete `.cache/` first to download fresh copies. The 2026 figures at the top of the "Today" section, and the short facts beside the charts, are typed by hand in `js/story.js` and `js/app.js`, so review them after a rebuild.

Sources and known data problems are listed at the foot of the page.
