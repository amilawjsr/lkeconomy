# LKEconomy

**Live site: https://amilawjsr.github.io/lkeconomy/**

The Sri Lankan economy from 1940 to 2031, drawn as a town of ten places. In English, Sinhala and Tamil, down to all 25 districts and 9 provinces, and compared with 15 Asian countries.

Every place works the same way: first the idea in three small steps, then what happened, a closer look and a comparison. Parts of the pictures with a + can be tapped: they explain themselves and lead to the screen with the detail. The mind map is always one tap away. A link such as `#si/debt` opens one screen in one language.

There is no build step. Serve the folder (`python3 -m http.server`) and open it: the scripts are modules, so opening the file directly does not work.

| File | What it holds |
|---|---|
| `js/scenes.js` | The 41 screens: controls, live numbers and pictures |
| `js/art.js` | The illustration kit: buildings, people, coins, the town places and the idea pictures |
| `js/i18n.js` | Every word in three languages, and number formats |
| `js/map.js` | The mind map and its search |
| `js/app.js` | Navigation, sliders, cards, language, sources |
| `js/data.js` | Reading the numbers and the district shapes |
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

- The town, the cake, the tank and the dominoes are analogies. The charts and maps use the real numbers.
- District poverty is from the 2019 survey, before the crash. National poverty for 2023 and 2025 is an estimate.
- Provincial GDP shares for 2024 are provisional.
- The Sinhala and Tamil text has not yet been checked by a native speaker.
