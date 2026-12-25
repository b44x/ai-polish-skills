---
name: odsetki
display_name: Odsetki ustawowe, za opóźnienie i w transakcjach handlowych
version: 1.0.0
description: >-
  Calculate Polish statutory interest on a late payment from official NBP reference-rate history:
  KC late-payment interest (ref + 5.5 pp), capital interest (ref + 3.5 pp) and B2B commercial
  late-payment interest (ref + 10 pp, half-year rule), split into rate periods, with the art. 115 KC
  deadline shift and the EUR 40/70/100 recovery compensation converted at the NBP rate. Use for
  "ile odsetek za fakturę", "odsetki za opóźnienie", "odsetki w transakcjach handlowych",
  "rekompensata 40 euro", "stopa odsetek ustawowych".
category: finance
language: pl
country: PL
license: MIT
author: Michell Hoduń (https://github.com/b44x)
repository: https://github.com/b44x/ai-polish-skills
network: true
authentication: none
source: Narodowy Bank Polski (stopy procentowe, kursy walut)
source_type: official_api
official: true
homepage: https://nbp.pl/polityka-pieniezna/decyzje-rpp/podstawowe-stopy-procentowe-archiwum/
documentation: https://api.nbp.pl/
rate_limit: fair use
last_verified: 2026-12-25
tags:
  - odsetki
  - opóźnienie
  - faktura
  - windykacja
  - stopa referencyjna
  - rekompensata
  - transakcje handlowe
compatibility: Python 3.8+ (standard library only).
---

# Statutory interest (odsetki)

Computes interest owed on a late payment from the official NBP reference-rate history
(fetched on every run) and the statutory formulas. Answer in the user's language and keep
the legal terms in Polish.

## When to use

- "Ile odsetek należy się za fakturę 12 300 zł z terminem 15.09, zapłaconą 20.11?"
- "Jaka jest dziś stopa odsetek ustawowych za opóźnienie / w transakcjach handlowych?"
- "Czy mogę doliczyć 40 euro rekompensaty i ile to złotych?"

## When NOT to use

- Contractual interest at a rate set in the contract, partial payments, capitalisation
  (art. 482 KC), tax arrears (odsetki podatkowe — a different rate) or court costs.
  Explain the limitation instead of approximating.
- Due dates before 2015-12-31: the current KC wording applies from 2016-01-01.

## Running the script

From this skill's directory (`py` on Windows):

```bash
python3 scripts/odsetki.py rates --date 2026-12-01
python3 scripts/odsetki.py calc 12300 --due 2026-09-15 --paid 2026-11-20
python3 scripts/odsetki.py calc 12300 --due 2026-09-15 --paid 2026-11-20 --type handlowe --compensation
python3 scripts/odsetki.py compensation 60000 --due 2026-11-10
```

## Choosing `--type`

| Situation | `--type` | Rate |
|---|---|---|
| Late payment, at least one party is a consumer or the parties are not businesses | `opoznienie` (default) | ref + 5.5 pp (art. 481 §2 KC), changes on the day the reference rate changes |
| Both parties are businesses (or a business and a public entity), payment for goods/services | `handlowe` | ref + 10 pp; ref + 8 pp with `--public-health-debtor` or for contracts before 2020 (`--contract-date`). The reference rate of 1 January / 1 July is fixed for the half-year |
| Capital interest not for delay (e.g. on a loan without an agreed rate) | `ustawowe` | ref + 3.5 pp (art. 359 §2 KC) |

If the user does not say whether the deal was B2B, ask, or show both `opoznienie` and `handlowe`.

## Interpreting the result

- `effective_due_date`: a deadline on a Saturday, Sunday or public holiday moves to the next
  working day (art. 115 KC); interest runs from the day after it to `paid_date` inclusive.
  `--no-shift` disables the move. Mention it when `due_date_shifted` is true.
- `periods`: one row per rate period with `rate_percent`, `days` and `interest` (rounded to the
  grosz). `interest` is the sum of periods; `total` adds the principal.
- `day_basis`: `365` (default, common practice) or `actual` (366 in leap years).
- `rates_known_until`: last NBP rate change in the data. For future dates the last known rate is
  assumed — say so.
- `compensation` (commercial only): EUR 40 / 70 / 100 for amounts ≤ 5 000 zł / below 50 000 zł /
  from 50 000 zł (contracts from 2020; flat EUR 40 before), converted at the NBP mid rate of the
  last working day of the month before the payment became due (`rate_date`, `nbp_table`).
- `notes` lists assumptions to repeat to the user. This is an estimate, not legal advice.

Exit codes: 0 success, 2 data not found, 64 invalid input, 69 NBP unavailable; errors are JSON on stderr.
