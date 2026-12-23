Just three flags, Liberia, Panama and the Marshall Islands, have 44% of the world's shipping capacity. This dataset gives the size of each country's registered merchant fleet since 1980, by kind of ship.

Updated annually, when UNCTAD (the UN's trade and development body) publishes new figures. The latest are for the start of 2026.

A flag is where a ship is registered, not who owns it or where it sails. Capacity is in dead-weight tonnes: the weight a ship can carry, including its cargo, fuel, water, stores and crew.

## What stands out

- **The leading flags have changed.** In 1980 the three largest were Liberia, Japan and Greece, and they also had about 43%. Japan, Greece, the United Kingdom and Norway went from 32% of the world total to 5%.
- **Liberia is back on top.** It had the largest fleet from 1980 to 1994, Panama led from 1995 to 2022, and Liberia passed it in 2023. In 2026 Liberia had 18% of the world's capacity, Panama 14% and the Marshall Islands 13%.
- **Singapore overtook Hong Kong in 2026,** for the first time since 2004. In a year Singapore's fleet grew by 22% and Hong Kong's shrank by 13%. Panama's shrank by 6%.
- **Oil tankers were half of all capacity in 1980.** They are now just over a quarter. Container ships went from 2% to 15%.
- **Most ships is not most capacity.** Indonesia has the most ships, about 14,600, but only 1.4% of the world's capacity.
- **More capacity has no flag given.** Ships listed without a specified flag could carry about 3 million tonnes in 2019 and 22 million in 2026. That is still under 1% of the world. UNCTAD's table doesn't say why.

The whole fleet can carry 2.5 billion tonnes, almost four times as much as in 1980.

## Data

- `data/merchant-fleet.csv` has one row per flag, year and kind of ship: dead-weight tonnes and share of the world total, plus the number of ships, gross tonnage and average age from 2011.
- `data/world-fleet.csv` has the same for the whole world.
- `data/largest-flags.csv` has yearly totals and ranks for every flag that has been in the top ten.

UNCTAD's groups of countries, such as regions, are left out. Ships without a specified flag have the code `0000u`.

## Caveats

- **The figures before and after 2011 come from different sources:** Lloyd's Register Fairplay up to 2010, then Clarksons Research. Fishing vessels are counted only up to 2010. Some of the change in 2011, above all in general cargo and other ships, may only be a change in counting.
- **The Marshall Islands has figures of its own only from 2002.** The United States' figure fell by 17 million tonnes that year, so its earlier ships were probably counted there.
- **UNCTAD marks other breaks** for the United Kingdom in 1995, when the Isle of Man gets its own figures, the United States in 2002 and 2011, and France in 2011. `break_in_series` shows them.
- **Countries that split or joined keep their own rows:** the Soviet Union to 1991, Yugoslavia to 1991, East and West Germany to 1989. Hong Kong, Macao and Taiwan are separate from China, as in UNCTAD's table. Taiwan's figures start in 1995.
- **The flags don't quite add up to the world from 2011.** UNCTAD's totals include some Caribbean ships whose flag it doesn't list, about 10 million tonnes in 2026.
- **Ships under 100 gross tons are left out,** and so are military ships, yachts and inland vessels. Where a ship's capacity isn't known, UNCTAD estimates it.
- **The United Kingdom's kinds of ship for 2006** add up to 2 million tonnes more than its total.

We shortened some country names. We also joined Panama's 1980 figure, which UNCTAD files under a separate code, to the rest of its series.

## Source and licence

Source: United Nations Trade and Development Data Hub (UNCTADstat), [Merchant fleet by flag of registration and by type of ship](https://unctadstat.unctad.org/datacentre/dataviewer/US.MerchantFleet), retrieved 23 December 2026. UNCTAD explains its method in the [notes to the table](https://unctadstat.unctad.org/datacentre/reportInfo/US.MerchantFleet).

Licence: [Creative Commons Attribution 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/). [UNCTAD's terms](https://unctadstat.unctad.org/EN/About.html#TERMS_OF_USE) say: "All data and metadata provided on the UNCTAD Data Hub may be copied freely, duplicated and further distributed provided that United Nations Trade and Development Data Hub is cited as the source." DataHub reshaped the table, and worked out the ranks and each kind of ship's share of the world fleet. UNCTAD has not endorsed this version.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/merchant-fleet-by-flag/blob/main/.github/workflows/update.yml) checks for new figures on the 9th of March, June, September and December. UNCTAD offers the table as a 7z archive, so the download step needs 7z or bsdtar. The rest is Python's standard library. The build stops if the columns change, years go missing or the flags no longer add up. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py`.
