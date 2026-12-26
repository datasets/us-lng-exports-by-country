The US shipped a record 5.5 trillion cubic feet of liquefied natural gas (LNG) in 2025, up from almost none in 2015. In the first nine months of 2026 Egypt and the Netherlands bought the most, about a tenth each. This dataset has US gas exports for every month: LNG by country since February 2016, and totals, prices and pipeline exports since 1997.

## What stands out

- **LNG exports grew 26% in 2025.** They passed gas exports by pipeline in the spring of 2020, slipped back that summer, and were 533 billion cubic feet in September 2026, against 309 billion by pipeline.
- **Egypt went from no US gas to the top of the list.** It took none from 2019 to May 2024, and 496 billion cubic feet from January to September 2026. The Netherlands took 491 billion.
- **China almost stopped buying.** It took 213 billion cubic feet in 2024, one small cargo in 2025, and small amounts from June 2026.
- **Europe's share moves a lot.** European countries, with Türkiye and the UK, took 34% of US cargoes in 2021, 69% in 2022 and 55% in the first nine months of 2026.
- **The average price was about $9 per thousand cubic feet in September 2026.** It was almost $17 in September 2022.

## Data

- `data/monthly.csv`: one row per month since January 1997: all LNG and its average price, pipeline gas to Canada and Mexico, and all gas exports.
- `data/lng-by-country.csv`: one row per country and month since February 2016, for gas sent by ship. A month with none has no row.

One thousand million cubic feet is a billion. A billion cubic feet is about 28 million cubic metres.

## Caveats

- **The country is where the ship unloads.** Gas landed in the Netherlands or Belgium may be used in the countries next door.
- **Before 2016 the exports were small**: LNG from Alaska, trucks to Mexico, and foreign gas sent on from US ports. That is why the country table starts when the first new terminal on the Gulf coast began shipping.
- **Egypt and the Netherlands are close.** A revision could change which is first.
- **Country cargoes add up to the total by ship**, not to all LNG: a few trucks a month go to Canada or Mexico.
- **The price is an average of what was reported**, mixing long contracts and single cargoes. It leaves out the cost of shipping, except to Japan.
- **Recent months are preliminary.** The EIA revises them.

## Source and licence

US Energy Information Administration, [U.S. Natural Gas Exports and Re-Exports by Country](https://www.eia.gov/dnav/ng/ng_move_expc_s1_m.htm), release of 30 November 2026, retrieved 26 December 2026. The EIA takes the figures from the Department of Energy. US government work in the [public domain](https://www.eia.gov/about/copyrights_reuse.php). We gave the columns plain names, dropped empty months and added country codes.

See also [natural gas prices](https://datahub.io/core/natural-gas) and [US natural gas storage](https://datahub.io/core/us-natural-gas-storage).

## Upkeep

Updated monthly: the EIA publishes at the end of each month, with figures for two months earlier, and a job fetches and checks them. Figures quoted here and in the chart text are as of the November 2026 release.
