# Provenance

Retrieved 23 December 2026, User-Agent `DataHub (+https://datahub.io)`. No key or login. Eurostat's last update: 13 July 2026.

| File | URL | sha256 |
| --- | --- | --- |
| hlth_rs_bds1.csv | https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/hlth_rs_bds1/A.NR+P_HTHAB...?format=SDMX-CSV | 2071ff8d754037663089a1846e95f63ff5454c798f887c2ff519045195ec0375 |
| (not kept) national notes, 2.9 MB zip of Word files | https://ec.europa.eu/eurostat/cache/metadata/Annexes/hlth_res_esms_an_National_Methodological_Annexe.zip | 35c14f7a3967bbc674ddc939e25f702b84e391011182a1071bbf7d65dbdb0284 |

robots.txt (https://ec.europa.eu/robots.txt) does not bar /eurostat/api/ or /eurostat/cache/.

Terms: https://ec.europa.eu/eurostat/web/main/help/copyright-notice. "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged." Editorial content is under CC BY 4.0. Not reusable commercially: "Data for countries other than: Member States of the European Union (EU); Member States of the European Free Trade Association (EFTA); official EU acceding and candidate countries." The table holds no such country today; scripts/build.py leaves out any that appears.

Left out: EU28 (2009 to 2019, the EU with the UK) and the unit "inhabitants per bed", which is the rate turned upside down. The table has no figures for the UK.

## What the codes mean

- Rates come per 100,000 people; divided by 100 here.
- acute = SOM + HBEDT_CUR (curative beds, somatic care). rehabilitation, long-term and other = SOM + HBEDT_REH, HBEDT_LT, HBEDT_OTH. psychiatric = PSY + HBEDT. These add up to TOTAL + HBEDT.
- curative-beds.csv = TOTAL + HBEDT_CUR.

## Changes in counting (from the national notes)

- Sweden: breaks in 1992, 2001 and 2012. In 1992 a reform moved "about 31000 beds in hospitals for long-term care" to the municipalities, and privately financed beds left the count.
- Netherlands: breaks in 1982, 1990, 2001, 2003, 2006, 2015, 2021 (same-day beds excluded in all hospitals) and 2022 (long-term psychiatric beds moved out of hospitals).
- Ireland: private acute hospitals included from 2015.
- Denmark: rehabilitation and long-term beds cannot be separated and sit under acute.
- Latvia: "Reductions in years 2009 and 2010 due to restructuring and health care reforms", so a real fall, not a break.
- Germany: long-term nursing beds excluded; beds in prevention and rehabilitation facilities included, so they count in the total and under rehabilitation, not acute.
- No Eurostat flag: Montenegro falls from 5,285 beds in 1989 to 3,207 in 1990; Albania from 12,136 in 1993 to 9,661 in 1994. Unexplained; left in one series.
