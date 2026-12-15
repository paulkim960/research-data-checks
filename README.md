# Research data checks

**[Open the example report](https://paulkim960.github.io/research-data-checks/)** · [Review CSV](examples/review.csv) · [Clean CSV](examples/clean.csv)

Check a CSV of daily digital asset transfers before charting net flows. The tool flags arithmetic errors, duplicate dates, gaps and mixed units, then points to the lines to review.

**A missing minus sign reverses the conclusion.** On line 3 of the [fictional sample](examples/review.csv), more money went out than came in. The reported figure would show an inflow.

[![Four sample rows and the output of two checks. The first file has a reversed sign, a duplicate date, a unit change and a missing day. The clean file passes.](docs/example-report.jpg)](https://paulkim960.github.io/research-data-checks/)

*This static example pairs the annotated CSV with actual terminal output. The Python script prints the findings shown in the lower panel.*

<details>
<summary>Check the arithmetic on line 3</summary>

![January 2 example. The CSV reports a $300,000 inflow. Subtracting $1.1 million in outflows from $800,000 in inflows gives a $300,000 outflow.](docs/flow-check.svg)

</details>

## Reproduce the check

Run from the repository root with Python 3.10 or later. No dependencies or network access required.

```sh
python3 check_flows.py examples/review.csv
```

```text
line 3: net_flow is 300000.00, expected -300000.00
line 4: duplicate 2026-01-02 (first on line 3)
line 5: expected USD, found 'USD_millions'
lines 3 and 5: missing 2026-01-03
```

Lines 3 and 4 both cover January 2. Only line 4 balances, but the checker leaves both rows intact. Verify the source before keeping either row, filling January 3 or converting January 4 to dollars.

The [clean example](examples/clean.csv) should print `No issues found.` The second command runs the test suite.

```sh
python3 check_flows.py examples/clean.csv
python3 -m unittest -v
```

Run `python3 build_report.py` to regenerate [the static example](index.html) from the two bundled CSVs. The script runs both checks and adds annotations specific to these examples. The public page does not upload files or run Python.

## Input

Use a UTF-8 CSV with this exact header and one row per UTC calendar day, including weekends. Rows can arrive in any order.

```csv
date,unit,inflows,outflows,net_flow
2026-01-02,USD,800000,1100000,-300000
```

- Dates use `YYYY-MM-DD`. The header counts as line 1.
- Use `USD` throughout. Write amounts in dollars with up to 18 integer digits and two decimal places, without separators.
- Inflows and outflows are nonnegative. The checker verifies `net_flow = inflows - outflows` using exact decimal arithmetic.

## Scope

The checker compares dates between the first and last observed days. It cannot detect missing days outside that range, validate an exchange rate or catch a scaling mistake if the unit label still says `USD`. A clean result only establishes internal consistency under these rules.

Exit codes are `0` for a clean file, `1` for review findings and `2` for an unreadable file, invalid CSV syntax, incorrect header or missing data rows.
