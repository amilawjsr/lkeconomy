# LKEconomy

**Live site: https://amilawjsr.github.io/lkeconomy/**

The Sri Lankan economy from 1940 to 2031, told one screen at a time by 21,782 moving dots. Each dot is 1,000 people. In English, Sinhala and Tamil, down to all 25 districts and 9 provinces, and compared with 15 Asian countries.

Tap to go on, tap the left edge to go back, or open the mind map to jump to any scene, number, district or country. A link such as `#si/debt` opens one scene in one language.

There is no build step. Serve the folder (`python3 -m http.server`) and open it: the scripts are modules, so opening the file directly does not work.

| File | What it holds |
|---|---|
| `js/scenes.js` | The 30 scenes: where every dot goes, and the controls |
| `js/i18n.js` | Every word in three languages, and number formats |
| `js/field.js` | The dots (WebGL, with a plain canvas fallback) |
| `js/atlas.js` | The mind map and its search |
| `js/app.js` | Navigation, sliders, language, sources |
| `js/meta.js` | Name, unit and English meaning of each indicator |
| `data/*.js` | Generated numbers and district outlines |

## Updating the numbers

```
python3 scripts/build_data.py            # countries, World Bank, IMF, Gapminder
python3 scripts/build_geo.py             # district outlines
python3 scripts/build_local.py <folder>  # district tables, from three official PDFs (listed in the script)
```

Tax, spending, dollar flows, provincial GDP and national poverty estimates are typed into `scripts/build_local.py` from the sources named there. The November 2026 inflation figure is typed into `js/i18n.js`.

## Read with care

- Dots are placed at random inside their district.
- District poverty is from the 2019 survey, before the crash. National poverty for 2023 and 2025 is an estimate.
- Provincial GDP shares for 2024 are provisional.
- The Sinhala and Tamil text has not yet been checked by a native speaker.
