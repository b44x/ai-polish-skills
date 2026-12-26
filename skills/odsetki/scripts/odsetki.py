#!/usr/bin/env python3
"""Polish statutory interest calculator built on official NBP reference rates.

Commands:
  rates [--date YYYY-MM-DD]          Reference rate and statutory interest rates on a date
  calc AMOUNT --due YYYY-MM-DD ...   Interest for late payment, split by rate periods
  compensation AMOUNT --due DATE     EUR 40/70/100 recovery-cost compensation in PLN

Rates (Kodeks cywilny and the Act of 8 March 2013 on late payments in commercial
transactions), derived from the NBP reference rate:
  ustawowe (art. 359 §2 KC)                 = ref + 3.5 pp   (max. contractual: 2x)
  za opóźnienie (art. 481 §2 KC)            = ref + 5.5 pp   (max. contractual: 2x)
  w transakcjach handlowych (art. 4 pkt 3)  = ref + 10 pp    (ref + 8 pp if the debtor is a
      public entity that is a healthcare provider; ref + 8 pp for all contracts before 2020);
      the reference rate in force on 1 January / 1 July is fixed for that half-year.

Data: https://static.nbp.pl/dane/stopy/ (rate history) and https://api.nbp.pl (EUR rate).
Python 3.8+ standard library only. JSON on stdout; errors as JSON on stderr.
Exit codes: 0 success, 2 not found, 64 validation error, 69 upstream error.
"""

import argparse
import calendar
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Dict, List, Optional, Tuple

ARCHIVE_URL = "https://static.nbp.pl/dane/stopy/stopy_procentowe_archiwum.xml"
CURRENT_URL = "https://static.nbp.pl/dane/stopy/stopy_procentowe.xml"
NBP_API = "https://api.nbp.pl/api/exchangerates/rates/a/eur/%s/%s/?format=json"
USER_AGENT = "ai-polish-skills-odsetki/1.0.0 (+https://github.com/b44x/ai-polish-skills)"
REGIME_START = dt.date(2016, 1, 1)       # current KC wording of art. 359 and 481
COMMERCIAL_2020 = dt.date(2020, 1, 1)    # ref + 10 pp and tiered compensation
WIGILIA_FROM = dt.date(2025, 2, 1)       # 24 December became a statutory day off
TYPES = ("opoznienie", "handlowe", "ustawowe")
GROSZ = Decimal("0.01")


class SkillError(Exception):
    def __init__(self, message: str, kind: str = "validation_error", code: int = 64):
        super().__init__(message)
        self.kind, self.code = kind, code


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise SkillError(message)


# --------------------------------------------------------------------------- data

def http_get(url: str, timeout: int = 20) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read(4 * 1024 * 1024)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise SkillError("NBP: brak danych (HTTP 404).", "not_found", 2)
        raise SkillError("NBP HTTP %s; spróbuj później." % exc.code, "upstream_error", 69)
    except (urllib.error.URLError, OSError) as exc:
        raise SkillError("Błąd połączenia z NBP: %s" % exc, "network_error", 69)


def parse_reference_rates(raw: bytes) -> List[Tuple[dt.date, Decimal]]:
    """Extract (effective date, reference rate) pairs from either NBP XML file."""
    try:
        root = ET.fromstring(raw.decode("utf-8-sig").encode("utf-8"))
    except (ET.ParseError, UnicodeDecodeError):
        raise SkillError("NBP zwrócił nieprawidłowy XML.", "upstream_format", 69)
    found = []

    def add(date_text, rate_text):
        try:
            found.append((dt.date.fromisoformat(date_text), Decimal(rate_text.replace(",", "."))))
        except (TypeError, ValueError, InvalidOperation):
            raise SkillError("Nieprawidłowy rekord stopy w danych NBP.", "upstream_format", 69)

    for group in root.iter("pozycje"):  # archive: <pozycje obowiazuje_od><pozycja id="ref">
        for item in group.iter("pozycja"):
            if item.get("id") == "ref":
                add(group.get("obowiazuje_od"), item.get("oprocentowanie"))
    for item in root.iter("pozycja"):    # current file: date on the item itself
        if item.get("id") == "ref" and item.get("obowiazuje_od"):
            add(item.get("obowiazuje_od"), item.get("oprocentowanie"))
    return found


def load_reference_history(fetch=None) -> Tuple[List[Tuple[dt.date, Decimal]], dt.date]:
    fetch = fetch or http_get
    merged: Dict[dt.date, Decimal] = {}
    for url in (ARCHIVE_URL, CURRENT_URL):
        for day, rate in parse_reference_rates(fetch(url)):
            if day in merged and merged[day] != rate:
                raise SkillError("Sprzeczne dane NBP dla %s." % day, "upstream_format", 69)
            merged[day] = rate
    history = sorted(merged.items())
    if not history or history[0][0] > REGIME_START:
        raise SkillError("Dane NBP nie obejmują okresu od 2016-01-01.", "upstream_format", 69)
    return history, history[-1][0]


def reference_on(history, day: dt.date) -> Tuple[Decimal, dt.date]:
    current = None
    for since, rate in history:
        if since > day:
            break
        current = (rate, since)
    if current is None:
        raise SkillError("Brak stopy referencyjnej NBP dla %s." % day, "not_found", 2)
    return current


# --------------------------------------------------------------------------- calendar

def easter(year: int) -> dt.date:
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    return dt.date(year, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)


def is_day_off(day: dt.date) -> bool:
    """Saturday, Sunday or a statutory public holiday in Poland."""
    if day.weekday() >= 5:
        return True
    e = easter(day.year)
    fixed = {(1, 1), (1, 6), (5, 1), (5, 3), (8, 15), (11, 1), (11, 11), (12, 25), (12, 26)}
    if (day.month, day.day) in fixed or day in (e + dt.timedelta(days=1), e + dt.timedelta(days=60)):
        return True
    return day.month == 12 and day.day == 24 and day >= WIGILIA_FROM


def effective_due(due: dt.date) -> dt.date:
    """Art. 115 KC: a deadline on a day off moves to the next working day."""
    while is_day_off(due):
        due += dt.timedelta(days=1)
    return due


# --------------------------------------------------------------------------- rules

def margin(kind: str, day: dt.date, health_debtor: bool, contract: Optional[dt.date]) -> Decimal:
    if kind == "ustawowe":
        return Decimal("3.5")
    if kind == "opoznienie":
        return Decimal("5.5")
    new_regime = (contract or day) >= COMMERCIAL_2020 and day >= COMMERCIAL_2020
    return Decimal("8") if (health_debtor or not new_regime) else Decimal("10")


def base_rate(kind: str, history, day: dt.date) -> Tuple[Decimal, dt.date]:
    """Commercial interest fixes the reference rate of 1 January / 1 July per half-year."""
    if kind == "handlowe":
        anchor = dt.date(day.year, 1 if day.month <= 6 else 7, 1)
        rate, _ = reference_on(history, anchor)
        return rate, anchor
    return reference_on(history, day)


def rate_on(kind, history, day, health_debtor=False, contract=None) -> Dict[str, object]:
    ref, since = base_rate(kind, history, day)
    m = margin(kind, day, health_debtor, contract)
    return {"rate_percent": ref + m, "reference_rate_percent": ref, "margin_pp": m,
            "reference_effective_from": since}


def boundaries(kind: str, history, start: dt.date, end: dt.date, split_years: bool = False) -> List[dt.date]:
    """Dates within (start, end] on which the applicable rate (or year length) may change."""
    points = {since for since, _ in history if start < since <= end}
    if kind == "handlowe":
        points = set()
        for year in range(start.year, end.year + 1):
            for month in (1, 7):
                point = dt.date(year, month, 1)
                if start < point <= end:
                    points.add(point)
    if start < COMMERCIAL_2020 <= end:
        points.add(COMMERCIAL_2020)
    if split_years:
        points |= {dt.date(y, 1, 1) for y in range(start.year + 1, end.year + 1)}
    return sorted(points)


def money(value: Decimal) -> str:
    return str(value.quantize(GROSZ, rounding=ROUND_HALF_UP))


def percent(value: Decimal) -> float:
    return float(value)


def interest(args, history, published: dt.date) -> Dict[str, object]:
    amount = parse_amount(args.amount)
    due = parse_date(args.due, "--due")
    paid = parse_date(args.paid, "--paid") if args.paid else dt.date.today()
    contract = parse_date(args.contract_date, "--contract-date") if args.contract_date else None
    if due < REGIME_START - dt.timedelta(days=1):
        raise SkillError("Obsługiwane są terminy od 2015-12-31 (obecne brzmienie KC od 2016-01-01).")
    deadline = due if args.no_shift else effective_due(due)
    first = deadline + dt.timedelta(days=1)
    result: Dict[str, object] = {
        "source": "NBP — stopa referencyjna; przepisy: art. 359, 481 KC, ustawa z 8.03.2013 (art. 4 pkt 3, art. 10)",
        "source_url": ARCHIVE_URL,
        "type": args.type,
        "amount": money(amount),
        "due_date": due.isoformat(),
        "effective_due_date": deadline.isoformat(),
        "due_date_shifted": deadline != due,
        "paid_date": paid.isoformat(),
        "day_basis": args.day_basis,
        "rates_known_until": published.isoformat(),
        "periods": [],
    }
    if paid <= deadline:
        result.update(days_late=0, interest="0.00", total="%s" % money(amount))
        return result
    split = args.day_basis == "actual"
    cuts = [first] + boundaries(args.type, history, first, paid, split) + [paid + dt.timedelta(days=1)]
    total = Decimal(0)
    for start, stop in zip(cuts, cuts[1:]):
        last = stop - dt.timedelta(days=1)
        if last < start:
            continue
        info = rate_on(args.type, history, start, args.public_health_debtor, contract)
        days = (last - start).days + 1
        year_days = 366 if split and calendar.isleap(start.year) else 365
        value = (amount * info["rate_percent"] / Decimal(100) * Decimal(days) / Decimal(year_days)).quantize(
            GROSZ, rounding=ROUND_HALF_UP)
        total += value
        result["periods"].append({
            "from": start.isoformat(), "to": last.isoformat(), "days": days,
            "rate_percent": percent(info["rate_percent"]),
            "reference_rate_percent": percent(info["reference_rate_percent"]),
            "margin_pp": percent(info["margin_pp"]),
            "reference_rate_as_of": info["reference_effective_from"].isoformat(),
            "interest": money(value),
        })
    result["days_late"] = (paid - deadline).days
    result["interest"] = money(total)
    result["total"] = money(amount + total)
    notes = []
    if args.day_basis == "365":
        notes.append("Rok liczony jako 365 dni (powszechna praktyka); użyj --day-basis actual dla 366 dni w latach przestępnych.")
    notes.append("Odsetki zaokrąglane do grosza w każdym okresie; suma to suma okresów.")
    if paid > published and args.type != "handlowe":
        notes.append("Po %s przyjęto ostatnią znaną stopę NBP." % published.isoformat())
    if args.type == "handlowe" and contract is None and due >= COMMERCIAL_2020:
        notes.append("Do umów zawartych przed 2020-01-01 stosuje się ref + 8 pp; podaj --contract-date, jeśli umowa jest starsza.")
    notes.append("Bez wpłat częściowych i bez kapitalizacji; odsetki od kwoty głównej.")
    result["notes"] = notes
    if args.compensation:
        if args.type != "handlowe":
            raise SkillError("--compensation dotyczy tylko transakcji handlowych (--type handlowe).")
        result["compensation"] = compensation_for(amount, deadline, contract)
    return result


def compensation_tier(amount: Decimal, due: dt.date, contract: Optional[dt.date]) -> int:
    if (contract or due) < COMMERCIAL_2020 or due < COMMERCIAL_2020:
        return 40
    if amount <= 5000:
        return 40
    return 70 if amount < 50000 else 100


def last_working_day_of_previous_month(day: dt.date) -> Tuple[dt.date, dt.date]:
    end = day.replace(day=1) - dt.timedelta(days=1)
    return end - dt.timedelta(days=14), end


def compensation_for(amount: Decimal, due: dt.date, contract: Optional[dt.date], fetch=None) -> Dict[str, object]:
    fetch = fetch or http_get
    eur = compensation_tier(amount, due, contract)
    start, end = last_working_day_of_previous_month(due)
    try:
        payload = json.loads(fetch(NBP_API % (start.isoformat(), end.isoformat())))
        last = payload["rates"][-1]
        mid, table, effective = Decimal(str(last["mid"])), last["no"], last["effectiveDate"]
    except (ValueError, KeyError, IndexError, TypeError, InvalidOperation):
        raise SkillError("Nieoczekiwany format kursu EUR z NBP.", "upstream_format", 69)
    return {
        "eur": eur,
        "eur_pln_mid": float(mid),
        "nbp_table": table,
        "rate_date": effective,
        "pln": money(Decimal(eur) * mid),
        "basis": "art. 10 ust. 1 ustawy z 8.03.2013: kurs średni NBP z ostatniego dnia roboczego miesiąca "
                 "poprzedzającego miesiąc, w którym świadczenie stało się wymagalne",
        "source_url": NBP_API % (start.isoformat(), end.isoformat()),
    }


# --------------------------------------------------------------------------- CLI

def parse_date(text: str, label: str) -> dt.date:
    try:
        return dt.date.fromisoformat(text)
    except (TypeError, ValueError):
        raise SkillError("%s: oczekiwano daty RRRR-MM-DD." % label)


def parse_amount(text: str) -> Decimal:
    cleaned = re.sub(r"[\s_]", "", str(text)).replace(",", ".")
    try:
        value = Decimal(cleaned)
    except InvalidOperation:
        raise SkillError("Kwota musi być liczbą, np. 12500,00.")
    if not value.is_finite() or value <= 0 or value > Decimal("1e12"):
        raise SkillError("Kwota musi być dodatnia i mniejsza niż 1 bln zł.")
    return value


def cmd_rates(args, history, published):
    day = parse_date(args.date, "--date") if args.date else dt.date.today()
    if day < REGIME_START:
        raise SkillError("Obsługiwane są daty od 2016-01-01.")
    ref, since = reference_on(history, day)
    commercial = rate_on("handlowe", history, day)
    commercial_health = rate_on("handlowe", history, day, health_debtor=True)
    statutory = ref + Decimal("3.5")
    late = ref + Decimal("5.5")
    return {
        "source": "NBP — podstawowe stopy procentowe",
        "source_url": ARCHIVE_URL,
        "date": day.isoformat(),
        "reference_rate_percent": percent(ref),
        "reference_rate_effective_from": since.isoformat(),
        "rates_known_until": published.isoformat(),
        "rates": {
            "ustawowe": percent(statutory),
            "ustawowe_maksymalne": percent(statutory * 2),
            "za_opoznienie": percent(late),
            "za_opoznienie_maksymalne": percent(late * 2),
            "transakcje_handlowe": percent(commercial["rate_percent"]),
            "transakcje_handlowe_podmiot_leczniczy": percent(commercial_health["rate_percent"]),
        },
        "transakcje_handlowe_reference_as_of": commercial["reference_effective_from"].isoformat(),
        "notes": ["Odsetki w transakcjach handlowych: stopa referencyjna z 1 stycznia/1 lipca obowiązuje przez całe półrocze."],
    }


def cmd_compensation(args):
    amount = parse_amount(args.amount)
    due = parse_date(args.due, "--due")
    contract = parse_date(args.contract_date, "--contract-date") if args.contract_date else None
    deadline = due if args.no_shift else effective_due(due)
    result = compensation_for(amount, deadline, contract)
    result.update(amount=money(amount), due_date=due.isoformat(), effective_due_date=deadline.isoformat())
    return result


def build_parser() -> Parser:
    parser = Parser(prog="odsetki.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", parser_class=Parser)
    rates = sub.add_parser("rates", help="Statutory interest rates on a date")
    rates.add_argument("--date", help="YYYY-MM-DD (default: today)")
    calc = sub.add_parser("calc", help="Interest on a late payment")
    calc.add_argument("amount", help="Principal in PLN, e.g. 12500,00")
    calc.add_argument("--due", required=True, help="Payment deadline YYYY-MM-DD")
    calc.add_argument("--paid", help="Payment date YYYY-MM-DD (default: today)")
    calc.add_argument("--type", choices=TYPES, default="opoznienie",
                      help="opoznienie (KC, default), handlowe (B2B late payments act), ustawowe (capital)")
    calc.add_argument("--public-health-debtor", action="store_true",
                      help="handlowe: debtor is a public entity that is a healthcare provider (ref + 8 pp)")
    calc.add_argument("--contract-date", help="handlowe: contract date, for pre-2020 rules")
    calc.add_argument("--compensation", action="store_true", help="handlowe: add EUR 40/70/100 compensation")
    calc.add_argument("--day-basis", choices=("365", "actual"), default="365")
    calc.add_argument("--no-shift", action="store_true", help="Do not move a deadline falling on a day off")
    comp = sub.add_parser("compensation", help="Recovery-cost compensation (art. 10)")
    comp.add_argument("amount")
    comp.add_argument("--due", required=True)
    comp.add_argument("--contract-date")
    comp.add_argument("--no-shift", action="store_true")
    return parser


def main(argv=None) -> int:
    try:
        args = build_parser().parse_args(argv)
        if not args.command:
            raise SkillError("Podaj komendę: rates, calc albo compensation (zob. --help).")
        if args.command == "compensation":
            result = cmd_compensation(args)
        else:
            history, published = load_reference_history()
            result = cmd_rates(args, history, published) if args.command == "rates" else interest(args, history, published)
    except SkillError as exc:
        print(json.dumps({"error": str(exc), "type": exc.kind}, ensure_ascii=False), file=sys.stderr)
        return exc.code
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
