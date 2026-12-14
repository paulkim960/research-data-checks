# Research data checks

Check a CSV of daily digital asset transfers before charting net flows. This small command-line tool reads one series and reports the source lines to review. Both example files use fictional data.

On January 2 in the sample, inflows totaled USD 800,000 and outflows reached USD 1.1 million. A chart using the reported net flow would show a USD 300,000 inflow. The arithmetic gives a USD 300,000 outflow. The file also contains a second row for January 2, skips January 3 and switches units on January 4. Adding up the column would hide all four problems.

## Try it

Run from the repository root with Python 3.10 or later. No packages or network access are required.

```sh
python3 check_flows.py examples/review.csv
```

```text
line 3: net_flow is 300000.00, expected -300000.00
line 4: duplicate 2026-01-02 (first on line 3)
line 5: expected USD, found 'USD_millions'
lines 3 and 5: missing 2026-01-03
```

The tool leaves the input untouched. Check the source before choosing which duplicate to keep or filling a gap. A missing day could have nonzero flows.

```sh
python3 check_flows.py examples/clean.csv
```

```text
No issues found.
```

## Input

Use a UTF-8 CSV with this exact header and one row per UTC calendar day, including weekends. Rows can arrive in any order.

```csv
date,unit,inflows,outflows,net_flow
2026-01-02,USD,800000,1100000,-300000
```

- Dates use `YYYY-MM-DD`. The header counts as line 1.
- Use `USD` throughout. Write amounts in dollars with up to 18 integer digits and two decimal places, without separators.
- Inflows and outflows are nonnegative. Net flow equals inflows minus outflows. The check uses decimal arithmetic and compares the reported amounts exactly.

## Scope

The checker compares dates between the first and last observed days. It cannot detect missing days outside that range, validate an exchange rate or catch a scaling mistake if the unit label still says `USD`. A clean result only establishes internal consistency under these rules.

Exit codes are `0` for a clean file, `1` for review findings and `2` for an unreadable file, invalid CSV syntax, incorrect header or missing data rows.

Run the tests with `python3 -m unittest -v`.
