"""Create a static illustration from the two bundled examples."""

import csv
from decimal import Decimal
from html import escape
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE


def capture(sample, expected):
    command = ['python3', 'check_flows.py', f'examples/{sample}.csv']
    run = subprocess.run([sys.executable, *command[1:]], cwd=ROOT, text=True, capture_output=True)
    if run.returncode != expected or run.stderr:
        raise RuntimeError(f'Unexpected output for {sample}.csv')
    return ' '.join(command), run.stdout


review, findings = capture('review', 1)
clean, success = capture('clean', 0)
with (ROOT / 'examples' / 'review.csv').open(encoding='utf-8-sig', newline='') as f:
    header, *rows = csv.reader(f)

with (ROOT / 'examples' / 'clean.csv').open(encoding='utf-8-sig', newline='') as f:
    clean_header, *clean_rows = csv.reader(f)

if clean_header != header or len(clean_rows) != 4 or success.strip() != 'No issues found.':
    raise ValueError('Unexpected clean example')

if (len(rows) != 4 or rows[1][0] != rows[2][0] or rows[-1][1] != 'USD_millions'
        or len(findings.splitlines()) != 4 or 'missing 2026-01-03' not in findings):
    raise ValueError('The sample changed. Recheck the annotations.')

reported = Decimal(rows[1][4])
actual = Decimal(rows[1][2]) - Decimal(rows[1][3])
assert actual < 0 < reported and reported == -actual
annotations = {
    3: (4, 'Reversed sign'),
    4: (0, 'Duplicate date'),
    5: (1, 'Unit change'),
}


def render_row(line, row, annotated=True):
    column, flag = annotations.get(line, (-1, '')) if annotated else (-1, '')
    cells = ''.join(
        '<td>' + ('<mark>' + escape(value) + '</mark>' if i == column else escape(value)) + '</td>'
        for i, value in enumerate(row)
    )
    notes = f'<td class="flag">{flag}</td>' if annotated else ''
    return f'<tr><th scope="row">{line}</th>{cells}{notes}</tr>'


def transcript(command, stdout):
    return (
        '<div class="run"><div class="command"><span aria-hidden="true">$</span> '
        f'<code>{escape(command)}</code></div><pre>{escape(stdout)}</pre></div>'
    )


styles = """
* { box-sizing: border-box }
:root {
  --deep: #113d37;
  --accent: #086e5d;
  --rule: #cee1da;
  --mono: "SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace;
  color-scheme: light;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
  background: #ebf6f1;
  color: var(--deep);
}
body { margin: 0 }
main { max-width: 960px; margin: auto; padding: 26px 24px }
header, .label, .caption { display: flex; align-items: center; justify-content: space-between; gap: 10px }
header { margin-bottom: 18px }
.label { color: var(--accent); font-size: 13px; font-weight: 750; letter-spacing: .1em; text-transform: uppercase }
.mark { display: flex; align-items: end; gap: 3px; height: 19px }
.mark i { display: block; width: 5px; height: 10px; background: #11917a }
.mark i:nth-child(2) { height: 19px }
.mark i:last-child { height: 14px }
.note { color: #3c635b; font-size: 14px; font-weight: 500 }
h1 { margin: 0 0 6px; font-size: clamp(26px, 4vw, 36px); letter-spacing: -.035em; line-height: 1.14; font-weight: 700 }
p { margin: 0; font-size: 17px; line-height: 1.45; color: #325c54 }
p b { color: #923b20 }
p strong { color: #00654f }
section { margin-top: 19px; border-radius: 12px; overflow: hidden }
#source { border: 1px solid #bfd9ce; background: white }
.caption { font-size: 15px; font-weight: 650; padding: 13px 20px }
.caption span { font-size: 14px; font-weight: 500 }
code, pre, table, .command { font-family: var(--mono); font-variant-numeric: tabular-nums }
.scroll { overflow-x: auto }
table { width: 100%; border-collapse: collapse; font-size: 15px; line-height: 20px; white-space: nowrap }
td, th { text-align: left; padding: 9px 12px; border-top: 1px solid #e0ebe6 }
th:first-child { width: 6%; font-weight: 500; color: #618078; text-align: center; padding-left: 16px }
tr > :nth-child(n+4):nth-child(-n+6) { text-align: right }
thead { background: #e8f3ee; color: #365f55 }
thead th { font-size: 14px; font-weight: 650 }
#source tr > :last-child { width: 20%; padding-left: 22px; border-left: 1px solid #e0ebe6; font-family: -apple-system, "Segoe UI", Arial, sans-serif }
tr > :nth-child(6) { padding-right: 22px }
mark { background: #ffeadc; color: #912f13; font-weight: 650; border-radius: 4px; padding: 3px 5px; margin: 0 -5px }
.flag { color: #913a1e; font-weight: 600; font-size: 14px }
.gap { padding: 11px 20px; border-top: 1px solid var(--rule); color: #425e57; font-size: 15px }
.gap b { color: #913a1e; margin-right: 12px }
#output { background: #112631; color: #f0f5f7 }
#output .caption { background: #1b3641; color: #ecf8f5 }
#output .caption span { color: #c7dfdc }
.run { margin: 0 21px; padding: 14px 0 15px }
.run + .run { border-top: 1px solid #36515a }
.command, pre { font-size: 16px; line-height: 1.45 }
.command { color: #9af1d5; font-weight: 600; overflow-wrap: anywhere }
.command span { color: #70c2ab }
pre { white-space: pre-wrap; margin: 5px 0 0; overflow-wrap: anywhere }
details { background: white; border: 1px solid #bfd9ce; border-radius: 12px; margin-top: 18px }
summary { cursor: pointer; font-size: 16px; font-weight: 650; padding: 13px 20px }
details p { font-size: 15px; padding: 2px 20px 15px }
footer { display:flex; gap: 13px 20px; flex-wrap:wrap; padding:20px 2px 0; font-size:14px }
a { color: var(--accent); text-underline-offset: 3px; font-weight: 600 }
footer a:last-child { margin-left: auto }
:focus-visible { outline: 3px solid #16745d; outline-offset: 2px }
.hint { display:none }
@media (max-width: 820px) {
  .hint { display:block; padding: 0 18px 9px; font-size: 13px; color: #425e57 }
  footer a:last-child { margin: 0 }
  main { padding: 18px 12px }
  header, .caption { flex-wrap: wrap }
  td, th { padding: 8px }
  table, .command, pre { font-size: 14px }
  .run { margin: 0 13px }
}
"""

page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Research data checks | Sample run</title>
  <link rel="icon" type="image/svg+xml" href="icon.svg">
  <style>{styles}</style>
</head>
<body>
  <main>
    <header>
      <div class="label"><span class="mark" aria-hidden="true"><i></i><i></i><i></i></span>Research data checks</div>
      <div class="note">Sample report · Fictional data</div>
    </header>
    <h1>When an outflow looks like an inflow</h1>
    <p>Line 3 reports <b>+${reported:,.0f}</b>. Subtracting outflows from inflows gives <strong>−${-actual:,.0f}</strong>.</p>
    <section id="source" aria-label="Input with annotations">
      <div class="caption"><code>examples/review.csv</code><span>4 rows · 4 findings</span></div>
      <p class="hint">Scroll across to see the net flow and review notes.</p>
      <div class="scroll" tabindex="0" role="region" aria-label="Review dataset">
        <table aria-label="Original CSV fields with line numbers and annotations">
          <thead><tr><th>1</th>{''.join('<th>' + escape(h) + '</th>' for h in header)}<th>Review notes</th></tr></thead>
          <tbody>{''.join(render_row(n, row) for n, row in enumerate(rows, 2))}</tbody>
        </table>
      </div>
      <div class="gap"><b>Missing day</b> The series jumps from January 2 to January 4. January 3 has no row.</div>
    </section>
    <section id="output" aria-label="Recorded terminal output">
      <div class="caption">Actual CLI output<span>Two runs · Unedited results</span></div>
      {transcript(review, findings)}
      {transcript(clean, success)}
    </section>
    <details>
      <summary>Compare with the clean example</summary>
      <p>This second file has one row for each day and uses dollars throughout. It illustrates a consistent dataset. The checker never edits the original.</p>
      <div class="scroll" tabindex="0" role="region" aria-label="Clean dataset">
        <table aria-label="Clean CSV fields">
          <thead><tr><th>1</th>{''.join('<th>' + escape(h) + '</th>' for h in clean_header)}</tr></thead>
          <tbody>{''.join(render_row(n, row, False) for n, row in enumerate(clean_rows, 2))}</tbody>
        </table>
      </div>
    </details>
    <footer>
      <a download href="examples/review.csv">Download review.csv</a>
      <a download href="examples/clean.csv">Download clean.csv</a>
      <a href="https://github.com/paulkim960/research-data-checks#reproduce-the-check">View code on GitHub ↗</a>
    </footer>
  </main>
</body>
</html>
"""

(HERE / 'index.html').write_text(page, encoding='utf-8')
