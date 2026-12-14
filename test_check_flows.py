import csv
import unittest
from io import StringIO
from pathlib import Path

from check_flows import check

EXAMPLES = Path(__file__).parent / "examples"
HEADER = "date,unit,inflows,outflows,net_flow\n"


def validate(rows):
    return check(StringIO(HEADER + rows))


class FlowChecks(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(check(StringIO((EXAMPLES / "clean.csv").read_text())), [])
        self.assertEqual(check(StringIO((EXAMPLES / "review.csv").read_text())), [
            "line 3: net_flow is 300000.00, expected -300000.00",
            "line 4: duplicate 2026-01-02 (first on line 3)",
            "line 5: expected USD, found 'USD_millions'",
            "lines 3 and 5: missing 2026-01-03",
        ])

    def test_exact_cents_and_signed_net(self):
        self.assertEqual(validate("2026-01-01,USD,0.10,0.30,-0.20"), [])

    def test_unsorted_rows_and_leap_day(self):
        self.assertEqual(validate(
            "2024-03-02,USD,1,0,1\n"
            "2024-02-28,USD,0,1,-1\n"
        ), ["lines 3 and 2: missing 2024-02-29 through 2024-03-01"])

    def test_invalid_dates(self):
        for value in ["2025-02-29", "20251231", "2025-1-01", ""]:
            with self.subTest(value=value):
                self.assertEqual(validate(f"{value},USD,0,0,0"),
                                 ["line 2: expected a valid YYYY-MM-DD date"])

    def test_invalid_amounts(self):
        for value in ["", "NaN", "Infinity", "1e5", "1.001", '"1,000"']:
            with self.subTest(value=value):
                self.assertEqual(validate(f"2026-01-01,USD,{value},0,0"),
                                 ["line 2: invalid amount in inflows"])

    def test_gross_values_cannot_be_negative(self):
        self.assertEqual(validate("2026-01-01,USD,0,-5,5"),
                         ["line 2: inflows and outflows must be nonnegative"])

    def test_line_numbers_after_quoted_newline(self):
        self.assertEqual(validate('2026-01-01,USD,"1\n2",0,1\n2026-01-02,USD,1,1'),
                         ["line 2: invalid amount in inflows",
                          "line 4: expected 5 fields, found 4"])

    def test_unusable_input(self):
        for data in ["", HEADER, "date,amount\n", HEADER + '"unterminated']:
            with self.subTest(data=data), self.assertRaises((ValueError, csv.Error)):
                check(StringIO(data))


if __name__ == "__main__":
    unittest.main()
