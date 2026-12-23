Sweden has 1.3 acute hospital beds for every 1,000 people, the fewest in the EU, with the Netherlands almost level. Germany has 4.7 and Bulgaria 6.7. Acute beds are those for treating illness and injury, without psychiatric, rehabilitation or long-term beds. The figures cover beds of every kind in 37 European countries each year, back to 1960 for Greece, Lithuania and Sweden.

Updated annually. The newest full year is 2024.

## What stands out

- **More than a quarter of the EU's hospital beds are in Germany.** It has 630,000 of the 2.3 million. Rehabilitation clinics count as hospitals there, so comparing acute beds is fairer.
- **Most countries have fewer beds per person than in 2010.** Of the 19 where Eurostat marks no change in counting since then, 14 have fewer. Bulgaria, Romania, Serbia, Türkiye and Liechtenstein have more.
- **The EU has lost about a tenth of its beds.** It went from 2.5 million in 2010 to 2.3 million in 2024, though some countries changed how they count.
- **Latvia lost a third of its acute beds in two years.** Health reforms took it from 5.3 per 1,000 people in 2008 to 3.5 in 2010.

## Data

- `data/hospital-beds-by-kind.csv`: acute, rehabilitation, long-term, other and psychiatric beds. The five add up to all beds.
- `data/hospital-beds.csv`: all beds.
- `data/curative-beds.csv`: acute beds with psychiatric curative beds counted in, which goes back further for some countries.
- `data/european-union.csv`: the EU as a whole since 2009.

## Caveats

- **A sudden drop can be a change in counting.** Sweden went from 12 beds per 1,000 people in 1991 to 7 in 1992, when about 31,000 long-term beds moved from hospitals to the municipalities and privately financed beds left the count. Compare years only where `series` is the same.
- **Not every jump is marked.** Montenegro's count falls by two-fifths in 1990 with no explanation.
- **Countries count differently.** Denmark's acute beds include rehabilitation and long-term beds, Türkiye's include long-term beds and Cyprus counts all its non-psychiatric beds as acute. Sweden's may miss some private beds and leave out beds for older patients, which it files under rehabilitation. Serbia leaves private hospitals out. Bulgaria changed its categories in 2016. The `status` column shows Eurostat's flags.
- **Fewer beds need not mean worse care.** [Shorter stays and same-day treatment](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Healthcare_resource_statistics_-_beds) reduce the number needed.
- **Years covered differ.** Iceland stops in 2023, North Macedonia in 2021 and Albania in 2013. Eurostat's table has no UK figures.

## Source and licence

Source: Eurostat, [Hospital beds by function and type of care](https://doi.org/10.2908/HLTH_RS_BDS1) (hlth_rs_bds1), last updated 13 July 2026, accessed 23 December 2026, with [notes on each country](https://ec.europa.eu/eurostat/cache/metadata/en/hlth_res_esms.htm). Changed by DataHub: rates given per 1,000 people instead of 100,000, kinds of bed named, `series` added. Eurostat is not responsible for this version.

Licence: CC BY 4.0. Eurostat's [copyright notice](https://ec.europa.eu/eurostat/web/main/help/copyright-notice) allows reuse if the source is credited, but not commercial reuse of data for countries outside the EU, EFTA and the official candidates. There are none here.

## Upkeep

Living: a [monthly job](https://github.com/datasets/europe-hospital-beds/blob/main/.github/workflows/update.yml) checks Eurostat, which normally adds a year each July. The 2025 figures are due in July 2027.
