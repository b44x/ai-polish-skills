#!/usr/bin/env python3
"""Offline regressions for statutory interest: formulas, periods, deadlines, compensation."""

import contextlib
import datetime as dt
import importlib.util
import io
import json
from decimal import Decimal
from pathlib import Path
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("odsetki", ROOT / "skills/odsetki/scripts/odsetki.py")
O = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(O)

# Real NBP reference-rate changes (subset) in both upstream XML layouts.
ARCHIVE = ("\ufeff<?xml version=\"1.0\" encoding=\"utf-8\"?><stopy_procentowe_archiwum>" + "".join(
    '<pozycje obowiazuje_od="%s"><pozycja id="ref" oprocentowanie="%s"/><pozycja id="lom" oprocentowanie="9,99"/></pozycje>' % row
    for row in [("2015-03-05", "1,50"), ("2020-03-18", "1,00"), ("2020-04-09", "0,50"), ("2020-05-29", "0,10"),
                ("2022-09-08", "6,75"), ("2023-09-07", "6,00"), ("2023-10-05", "5,75")]
) + "</stopy_procentowe_archiwum>").encode("utf-8")
CURRENT = ('<?xml version="1.0" encoding="UTF-8"?><stopy_procentowe data_publikacji="2023-10-05"><tabela>'
           '<pozycja id="ref" oprocentowanie="5,75" obowiazuje_od="2023-10-05"/>'
           '<pozycja id="lom" oprocentowanie="6,25" obowiazuje_od="2023-10-05"/></tabela></stopy_procentowe>').encode("utf-8")


def fetch(url):
    return ARCHIVE if url == O.ARCHIVE_URL else CURRENT


HISTORY, PUBLISHED = O.load_reference_history(fetch)


def calc(*argv):
    args = O.build_parser().parse_args(["calc", *argv])
    return O.interest(args, HISTORY, PUBLISHED)


class Rates(unittest.TestCase):
    def test_history_merges_both_files(self):
        self.assertEqual(PUBLISHED, dt.date(2023, 10, 5))
        self.assertEqual(O.reference_on(HISTORY, dt.date(2023, 6, 1))[0], Decimal("6.75"))

    def test_published_values_2023(self):
        args = O.build_parser().parse_args(["rates", "--date", "2023-06-01"])
        rates = O.cmd_rates(args, HISTORY, PUBLISHED)["rates"]
        self.assertEqual(rates, {"ustawowe": 10.25, "ustawowe_maksymalne": 20.5, "za_opoznienie": 12.25,
                                 "za_opoznienie_maksymalne": 24.5, "transakcje_handlowe": 16.75,
                                 "transakcje_handlowe_podmiot_leczniczy": 14.75})

    def test_commercial_rate_fixed_for_half_year(self):
        # Reference rate fell to 1.00 on 2020-03-18, but H1 2020 keeps 1.50 + 10.
        self.assertEqual(O.rate_on("handlowe", HISTORY, dt.date(2020, 4, 1))["rate_percent"], Decimal("11.50"))
        self.assertEqual(O.rate_on("handlowe", HISTORY, dt.date(2020, 7, 1))["rate_percent"], Decimal("10.10"))
        self.assertEqual(O.rate_on("opoznienie", HISTORY, dt.date(2020, 4, 1))["rate_percent"], Decimal("6.50"))

    def test_pre_2020_and_health_debtor_margin(self):
        self.assertEqual(O.rate_on("handlowe", HISTORY, dt.date(2019, 5, 1))["rate_percent"], Decimal("9.50"))
        self.assertEqual(O.rate_on("handlowe", HISTORY, dt.date(2021, 5, 1), contract=dt.date(2019, 12, 1))["margin_pp"], Decimal("8"))
        self.assertEqual(O.rate_on("handlowe", HISTORY, dt.date(2021, 5, 1), health_debtor=True)["margin_pp"], Decimal("8"))

    def test_conflicting_upstream_rows_fail(self):
        bad = CURRENT.replace(b'oprocentowanie="5,75"', b'oprocentowanie="9,00"')
        with self.assertRaises(O.SkillError) as exc:
            O.load_reference_history(lambda url: ARCHIVE if url == O.ARCHIVE_URL else bad)
        self.assertEqual(exc.exception.code, 69)


class Deadlines(unittest.TestCase):
    def test_weekend_and_new_year_shift(self):
        self.assertEqual(O.effective_due(dt.date(2023, 12, 30)), dt.date(2024, 1, 2))

    def test_movable_holidays_and_wigilia(self):
        self.assertTrue(O.is_day_off(dt.date(2024, 5, 30)))   # Boże Ciało
        self.assertTrue(O.is_day_off(dt.date(2024, 4, 1)))    # Easter Monday
        self.assertFalse(O.is_day_off(dt.date(2024, 12, 24)))
        self.assertTrue(O.is_day_off(dt.date(2025, 12, 24)))


class Interest(unittest.TestCase):
    def test_split_on_reference_change_and_sum_of_periods(self):
        result = calc("10000", "--due", "2023-08-31", "--paid", "2023-10-31")
        self.assertEqual([p["rate_percent"] for p in result["periods"]], [12.25, 11.5, 11.25])
        self.assertEqual(sum(p["days"] for p in result["periods"]), result["days_late"])
        self.assertEqual(sum(Decimal(p["interest"]) for p in result["periods"]), Decimal(result["interest"]))
        self.assertEqual(result["periods"][0], dict(result["periods"][0], **{"from": "2023-09-01", "to": "2023-09-06", "days": 6}))

    def test_known_amount(self):
        # 10 000 zł, 30 days at 12.25% / 365 = 100.68 zł
        result = calc("10 000,00", "--due", "2023-06-01", "--paid", "2023-07-01")
        self.assertEqual((result["days_late"], result["interest"], result["total"]), (30, "100.68", "10100.68"))

    def test_shifted_deadline_and_no_shift(self):
        shifted = calc("1000", "--due", "2023-12-30", "--paid", "2024-01-10")
        plain = calc("1000", "--due", "2023-12-30", "--paid", "2024-01-10", "--no-shift")
        self.assertTrue(shifted["due_date_shifted"])
        self.assertEqual((shifted["days_late"], plain["days_late"]), (8, 11))

    def test_paid_on_time_is_zero(self):
        result = calc("1000", "--due", "2023-06-01", "--paid", "2023-06-01")
        self.assertEqual((result["interest"], result["periods"]), ("0.00", []))

    def test_actual_day_basis_uses_366_in_leap_year(self):
        a = calc("36600", "--due", "2023-12-29", "--paid", "2024-01-31", "--day-basis", "actual")
        self.assertEqual([p["from"] for p in a["periods"]], ["2023-12-30", "2024-01-01"])
        self.assertEqual(a["periods"][-1]["interest"], "348.75")   # 36600 * 11.25% * 31 / 366

    def test_compensation_requires_commercial_type(self):
        with self.assertRaises(O.SkillError):
            calc("1000", "--due", "2023-06-01", "--paid", "2023-07-01", "--compensation")


class Compensation(unittest.TestCase):
    def test_tiers(self):
        day = dt.date(2024, 3, 1)
        self.assertEqual([O.compensation_tier(Decimal(v), day, None) for v in ("5000", "5000.01", "49999.99", "50000")],
                         [40, 70, 70, 100])
        self.assertEqual(O.compensation_tier(Decimal("90000"), day, dt.date(2019, 6, 1)), 40)

    def test_rate_from_last_working_day_of_previous_month(self):
        payload = json.dumps({"rates": [{"no": "250/A/NBP/2023", "effectiveDate": "2023-12-28", "mid": 4.35},
                                        {"no": "251/A/NBP/2023", "effectiveDate": "2023-12-29", "mid": 4.348}]}).encode()
        seen = []
        result = O.compensation_for(Decimal("10000"), dt.date(2024, 1, 2), None, fetch=lambda u: seen.append(u) or payload)
        self.assertIn("/2023-12-17/2023-12-31/", seen[0])
        self.assertEqual((result["eur"], result["pln"], result["rate_date"]), (70, "304.36", "2023-12-29"))


class Contract(unittest.TestCase):
    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = O.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_validation_errors_are_json_on_stderr(self):
        for argv in [[], ["calc", "abc", "--due", "2024-01-01"], ["calc", "100", "--due", "01.02.2024"],
                     ["calc", "0", "--due", "2024-01-01"], ["calc", "100", "--due", "2014-01-01"]]:
            with mock.patch.object(O, "http_get", fetch):
                code, out, err = self.run_main(argv)
            self.assertEqual((code, out), (64, ""), argv)
            self.assertIn("error", json.loads(err))

    def test_success_is_json_on_stdout(self):
        with mock.patch.object(O, "http_get", fetch):
            code, out, err = self.run_main(["calc", "100", "--due", "2023-06-01", "--paid", "2023-07-01"])
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(json.loads(out)["interest"], "1.01")


if __name__ == "__main__":
    unittest.main()
