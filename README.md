# LKEconomy

**Live site: https://amilawjsr.github.io/lkeconomy/**

The Sri Lankan economy from 1940 to 2031, drawn as a town of ten places. In English, Sinhala and Tamil, down to all 25 districts and 9 provinces, and compared with 15 Asian countries.

It opens on a drive to 2031: six dials show where the IMF expects the economy, growth, income per person, prices, debt and the budget to go. The budget, the dollar account, the rupee, oil and monthly prices can be read year by year or as a trend, with the causes drawn in.

**Every number says how it was made.** Tap an underlined number, or "How we got this number", to see the sum with its live figures, the rule in plain words, the series code, the full table and a link to the source.

Every place works the same way: first the idea in three small steps, then what happened, a closer look and a comparison. Parts of the pictures with a + can be tapped: they explain themselves and lead to the screen with the detail. The mind map is always one tap away. A link such as `#si/debt` opens one screen in one language.

There is no build step. Serve the folder (`python3 -m http.server`) and open it: the scripts are modules, so opening the file directly does not work.

| File | What it holds |
|---|---|
| `js/scenes.js` | The 58 screens in order, with the pictures of the older ones |
| `js/scenes-more.js` | The screens added in version 3: the drive, budget, prices, rupee, trade, neighbours |
| `js/kit.js` | Chart frames, bars, bands and the raised map, shared by the screens |
| `js/how.js` | How each number was worked out: sums, rules, series codes, tables and sources |
| `js/version.js` | Version number, date and the links on the last screen |
| `js/art.js` | The illustration kit: buildings, people, coins, the town places and the idea pictures |
| `js/i18n.js` | Words in three languages, and number formats |
| `js/words-en.js`, `-si`, `-ta` | Words for the version 3 screens and the workings |
| `js/map.js` | The mind map and its search |
| `js/app.js` | Navigation, sliders, cards, language, sources |
| `js/data.js` | Reading the numbers and the district shapes |
| `js/meta.js` | Name, unit and English meaning of each indicator |
| `data/*.js` | Generated numbers and district outlines |

## Updating the numbers

```
python3 scripts/build_data.py            # countries, World Bank, IMF, Gapminder
python3 scripts/build_geo.py             # district outlines
python3 scripts/build_more.py            # budget, dollars, monthly prices and rupee, oil, forecasts
python3 scripts/build_local.py <folder>  # district tables, from three official PDFs (listed in the script)
```

Tax, spending, dollar flows, provincial GDP and national poverty estimates are typed into `scripts/build_local.py` from the sources named there. The November 2026 inflation figure is typed into `js/i18n.js`.

## Read with care

- `income` (about $14,000) is what one person's share can buy, in 2021 international dollars. It is not GDP per person in bank dollars (about $5,000). The screen `two` walks from one to the other.
- Three facts come from press reports, not from the publisher itself: the IMF's December 2026 outlook, the dollar dues of the next 12 months and the count of IMF programmes.
- `whatif` is our own compound growth sum, not a forecast.
- The town, the cake, the tank and the dominoes are analogies. The charts and maps use the real numbers.
- District poverty is from the 2019 survey, before the crash. National poverty for 2023 and 2025 is an estimate.
- Provincial GDP shares for 2024 are provisional.
- The Sinhala and Tamil text has not yet been checked by a native speaker.
