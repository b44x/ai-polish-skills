<p align="center">
  🇬🇧 <b>English</b> | 🇵🇱 <a href="README.md">Polski</a>
</p>

# ai-polish-skills 🇵🇱

Official open-source registry and catalog of AI agent skills tailored for the **Polish market, public registers, services, and APIs**.

> 🌐 Discovery layer & web catalog: **[polskieskille.pl](https://polskieskille.pl)**  
> 📦 Open-source core & registry: **[github.com/b44x/ai-polish-skills](https://github.com/b44x/ai-polish-skills)**

---

## Demo

**See Polskie Skille in action** — 26 Polish questions, 26 skills and readable results from public services, registries and commercial providers. Every value comes from real skill runs; scenes identify their sources and observation dates.

<p align="center">
  <a href="docs/demo/demo.mp4"><img src="docs/demo/demo.gif" alt="Polskie Skille demo: an AI agent using Polish APIs and public data" width="960"></a>
</p>

<p align="center">
  ▶️ <a href="docs/demo/demo.mp4"><b>Watch the full demo (MP4, 1080p, ≈3 min 15 s)</b></a> · 🌐 <a href="https://polskieskille.pl">polskieskille.pl</a> · 🛠 <a href="docs/demo/README.md">how to regenerate the demo</a>
</p>

---

## 💡 What are Polish Skills?

**ai-polish-skills** is an ecosystem of modular extensions for AI agents that provide models with direct, real-time access to Polish services. Rather than hallucinating information about VAT numbers, exchange rates, or parcel tracking, the agent executes a deterministic script and parses structured JSON output.

### Key Principles:
- **Zero dependencies (pip-free):** All scripts use Python 3.8+ standard library only.
- **Deterministic output:** Clean JSON on `stdout`, errors on `stderr`, standardized exit codes.
- **Single source of truth:** All skill metadata is stored directly in the `SKILL.md` YAML frontmatter.
- **Verified sources:** Explicit declaration whether the data source is an official API (`official_api`), public API, or unofficial API.

---

## 📄 What is the `SKILL.md` standard?

`SKILL.md` is an open instruction format for AI agents. Each directory in `skills/<name>` contains a `SKILL.md` file featuring:
1. **YAML Frontmatter (Manifest):** Skill metadata (`name`, `version`, `category`, `source`, `network`, `tags`, etc.). The agent inspects this header to determine whether the skill fits the user's intent (*Progressive Disclosure*).
2. **Markdown Body:** Detailed instructions for the model, parameters, workflows, and command reference tables for Linux, macOS, and Windows.
3. **Scripts in `scripts/`:** CLI utilities executed directly by the agent.

---

## 📦 Available Skills in Registry

| Skill | Name & Category | Description | Data Source |
|---|---|---|---|
| [`adresy`](skills/adresy/SKILL.md) | **Addresses and GPS** `[public_data]` | Polish address geocoding and nearby address lookup; preserves ambiguous matches | GUGiK UUG — official API |
| [`apteki`](skills/apteki/SKILL.md) | **Pharmacies** `[health]` | Addresses, contacts, registry status and reported hours; active community pharmacies and pharmacy points by default. | CeZ / WIF — official CSV export |
| [`biala-lista`](skills/biala-lista/SKILL.md) | **Biała Lista VAT** `[finance]` | Verify Polish VAT status, NIP, REGON, KRS, and registered bank accounts before B2B transfers (split payment). | Ministry of Finance (🏛 official API) |
| [`ceny-deweloperow`](skills/ceny-deweloperow/SKILL.md) | **Developer price history** `[public_data]` | Observed asking-price changes for one unit; source dates, gaps and limited supported file schemas | dane.gov.pl / developer-published files |
| [`cert-pl`](skills/cert-pl/SKILL.md) | **CERT Polska — suspicious links** `[utilities]` | Check domains and SMS links against the official warning list, including subdomains and IDN. Does not visit submitted URLs; absence is not proof of safety. | CERT Polska (🏛 official feed) |
| [`dzialki`](skills/dzialki/SKILL.md) | **Cadastral Parcels** `[public_data]` | Locate a parcel by identifier, district and number, or a GPS point. Read boundaries and administrative location with explicit coordinate reference systems. | GUGiK ULDK (🏛 official service) |
| [`energia`](skills/energia/SKILL.md) | **PSE Market Energy Prices** `[finance]` | Quarter-hour RCE prices, summaries and cheapest contiguous windows. Checks completeness and daylight-saving changes; RCE excludes the full retail bill cost. | Polish Power System Operator (🏛 official API) |
| [`filmweb`](skills/filmweb/SKILL.md) | **Filmweb** `[entertainment]` | Polish film and series database, ratings, cast, premiere dates, and VOD streaming providers with prices in PLN. | Filmweb.pl (🔗 reverse-engineered API) |
| [`imgw`](skills/imgw/SKILL.md) | **IMGW-PIB Weather & Alerts** `[public_data]` | Official Polish weather observations (temp, pressure, wind, rain) from 62 synoptic stations, meteo/hydro alerts, and river levels. | IMGW-PIB (🏛 official API) |
| [`inpost`](skills/inpost/SKILL.md) | **InPost & Paczkomaty** `[logistics]` | Parcel tracking by 24-digit tracking number, locker locator by code, address, city, or GPS coordinates with distance. | InPost ShipX (🔗 public API) |
| [`kontrahent`](skills/kontrahent/SKILL.md) | **Contractor check before a transfer** `[finance]` | Dated VAT status, current KRS extract, identifier comparison and optional bank account check. | MF / KRS — official APIs |
| [`krs`](skills/krs/SKILL.md) | **Krajowy Rejestr Sądowy** `[legal]` | Court register extracts for companies and foundations, board members, share capital, and signing authority rules. | Ministry of Justice (🏛 official API) |
| [`leki`](skills/leki/SKILL.md) | **Medicines and official leaflets** `[health]` | Names, active substances, package GTINs and official leaflet/SmPC links, with the registry date | RPL — URPL / Centrum e-Zdrowia (official XML export) |
| [`moja-gmina`](skills/moja-gmina/SKILL.md) | **GUS Local Statistics** `[public_data]` | Search territorial units and indicators, compare a common year and geographic level, preserving measurement units and missing-data attributes. | Statistics Poland (🏛 official BDL API) |
| [`nbp`](skills/nbp/SKILL.md) | **Narodowy Bank Polski** `[finance]` | Average exchange rates (Tables A & B), gold prices, and tax invoice calculation according to Art. 31a Polish VAT Act. | Narodowy Bank Polski (🏛 official API) |
| [`nfz`](skills/nfz/SKILL.md) | **NFZ Healthcare Queues (PCUŚ)** `[health]` | Official data on estimated waiting times (MRI, CT, clinics), awaiting patients count, urgent/stable cases, and radius clinic search. | National Health Fund (NFZ) (🏛 official API) |
| [`nieruchomosci`](skills/nieruchomosci/SKILL.md) | **Property Transaction Prices** `[public_data]` | Recorded RCN sales around a location, with property types, prices, areas and ownership shares. Comparisons expose data limitations. | GUGiK / Geoportal RCN (🏛 official WFS) |
| [`odsetki`](skills/odsetki/SKILL.md) | **Statutory & Commercial Late-Payment Interest** `[finance]` | KC late-payment, capital and B2B commercial interest from NBP reference-rate history, split into rate periods, with the art. 115 KC deadline shift and EUR 40/70/100 compensation at the NBP rate. | National Bank of Poland (🏛 official data) |
| [`odjazdy`](skills/odjazdy/SKILL.md) | **Urban Departures** `[utilities]` | Stops and departures in Gdańsk, Poznań and Szczecin. Distinguishes real-time estimates from schedules; available features depend on the city. | ZTM Gdańsk, ZTM Poznań / PEKA, ZDiTM Szczecin (🏛 operator sources) |
| [`ostrzezenia-gis`](skills/ostrzezenia-gis/SKILL.md) | **GIS Product Warnings** `[health]` | Browse and search published warnings and read notice text with batch details. Reports search coverage; no match is not evidence that a product is safe. | Chief Sanitary Inspectorate / gov.pl (🏛 official HTML notices) |
| [`otwarte-dane`](skills/otwarte-dane/SKILL.md) | **Open data discovery** `[public_data]` | Datasets, resources, update dates and reuse conditions | dane.gov.pl — official API |
| [`prawo`](skills/prawo/SKILL.md) | **Prawo (ISAP / Dziennik Ustaw)** `[legal]` | Wording of articles of Polish codes and statutes with the source date and a warning about later amendments, act status, consolidated texts and upcoming changes. | Chancellery of the Sejm — ISAP/ELI (🏛 official API) |
| [`produkty`](skills/produkty/SKILL.md) | **Food Labels and Nutrition** `[utilities]` | Search foods and look up labels by barcode: product names, ingredients, allergen data and nutrients with units. Makes gaps in the community-maintained database explicit. | Open Food Facts (🔗 public API, community data) |
| [`przetargi`](skills/przetargi/SKILL.md) | **BZP Procurement Notices** `[public_data]` | Search contract notices by subject, CPV, buyer province and publication dates; read notice details with source links. | Public Procurement Office (🏛 official API) |
| [`sejm`](skills/sejm/SKILL.md) | **Sejm RP** `[legal]` | Polish parliamentary open data: MPs, committees, roll-call and club voting results, prints, and legislative stages. | Chancellery of the Sejm (🏛 official API) |
| [`smog`](skills/smog/SKILL.md) | **GIOŚ Air Quality** `[public_data]` | Stations by city or GPS, the Polish air quality index and latest available pollutant measurements with units and timestamps. | GIOŚ (🏛 official API) |
| [`solid-jobs`](skills/solid-jobs/SKILL.md) | **SOLID.Jobs offers and salary ranges** `[general]` | SOLID.Jobs offers, remote filtering, separate contract pay and provider statistics | SOLID.Jobs — official API |
| [`terminy`](skills/terminy/SKILL.md) | **Terminy, dni robocze i święta** `[utilities]` | Working days, public holidays (incl. Wigilia), working-time norm (art. 130 Labour Code), payment terms and ZUS, PIT, CIT, VAT and PPK deadlines moved off weekends and holidays. Works offline. | Polish law (📚 static data with legal citations) |

The video covers the 26 skills in v0.13.0 with one real captured example per skill. Source dates remain explicit, including historical developer prices and offline calendar calculations.

[New skill prompts and launch storyboards (Polish)](docs/demo/new-skills-launch.md) · [captured live outputs](docs/demo/demo_data.json).

The video contains 26 examples from v0.13.0.


## New workflows: jobs, addresses and data

- **“Find remote Python jobs in Poland and show B2B and employment-contract pay separately.”** `solid-jobs` returns source links and the scanned page range; it never sends a CV.
- **“Geocode Marki, Andersa 1.”** `adresy` retrieves official GUGiK coordinates for subsequent nearby-service searches and preserves ambiguous matches.
- **“Find Polish transport datasets and check their dates and reuse conditions.”** `otwarte-dane` finds datasets and resource metadata.

From a checkout containing these skills: `bash install.sh solid-jobs adresy otwarte-dane`.



---

## Developer asking-price history

**“How has the asking price of the apartment I want to buy changed?”** The `ceny-deweloperow` skill helps buyers prepare for a conversation with a developer: it shows published unit prices, changes in PLN and percent, source dates and missing observations. It reads publisher price files on dane.gov.pl. For completed transaction prices, use [`nieruchomosci`](skills/nieruchomosci/SKILL.md).

From a checkout containing the skill, install it with `bash install.sh ceny-deweloperow`. Give your agent the investment or developer name and the unit and building identifiers. Or follow this terminal example from investment discovery to one apartment's history:

```bash
python3 skills/ceny-deweloperow/scripts/ceny_deweloperow.py search "Pogonowskiego" --limit 5
python3 skills/ceny-deweloperow/scripts/ceny_deweloperow.py resources 4863 --limit 5
python3 skills/ceny-deweloperow/scripts/ceny_deweloperow.py units 67625 --query "POGO2/A" --limit 5
python3 skills/ceny-deweloperow/scripts/ceny_deweloperow.py history 67625 "POGO2/A/2C"
```

For your investment, use IDs returned by each command. **Coverage is partial:** only recognized file schemas are supported, and a price file may contain just one date. That cannot establish whether the price changed; you can compare up to three explicitly selected files. A quoted price does not establish present-day availability or the total including additional charges. [Instructions and data coverage](skills/ceny-deweloperow/SKILL.md) explain dates, formats and comparisons. Example resources may change.

## Find the leaflet for the right medicine

**“Find my medicine's leaflet — match the name, strength and package.”** The `leki` skill searches Poland's official Rejestr Produktów Leczniczych. It keeps product variants separate and returns active substances and official document links; a barcode identifies matching package records.

From a checkout containing the skill: `bash install.sh leki`. Terminal examples:

```bash
python3 skills/leki/scripts/leki.py search "Apap" --exact
python3 skills/leki/scripts/leki.py product 100006494
python3 skills/leki/scripts/leki.py barcode 5909990296026
```

The first lookup downloads the full registry (about 74 MB); subsequent queries reuse a local index for 24 hours. Results expose the source date, distinguish strengths and forms, and preserve missing leaflets and deleted-package flags. The registry does not establish pharmacy stock or which treatment to use. [Instructions, offline mode and data coverage](skills/leki/SKILL.md).

## 🔍 How to Find Skills?

Browse and query the registry using the built-in CLI or installer:

```bash
# List all available skills
./install.sh list
# or
python3 scripts/cli.py list

# Search skills by keyword
./install.sh search faktury
python3 scripts/cli.py search paczkomat

# Detailed skill info, source, and contract
./install.sh info biala-lista
python3 scripts/cli.py info krs
```

---

## ⚡ How to Install Skills?

### 1. Automatic Installer (Recommended)

Install all or selected skills with a single command:

```bash
# Install all skills into your current AI project
curl -fsSL https://raw.githubusercontent.com/b44x/ai-polish-skills/main/install.sh | bash

# Install specific skills only (e.g. inpost, biala-lista)
curl -fsSL https://raw.githubusercontent.com/b44x/ai-polish-skills/main/install.sh | bash -s inpost biala-lista

# Pinned release with SHA-256 verification of the downloaded archive
curl -fsSL https://raw.githubusercontent.com/b44x/ai-polish-skills/v0.13.0/install.sh \
  | bash -s -- --ref v0.13.0 --sha256 <sha256> biala-lista

# Global install (for Google Antigravity: ~/.gemini/config/skills)
curl -fsSL https://raw.githubusercontent.com/b44x/ai-polish-skills/main/install.sh | bash -s -- --global
```

**Security:** [read the installer](install.sh) first, or download it and run it locally instead of piping into Bash. Without `--ref` the installer fetches `main` and prints the archive SHA-256 on stderr; with `--sha256` a mismatch installs nothing. Skills send no telemetry: each contacts only its public data source with the query parameters. [Per-skill host list and details](docs/security.md).

Requirements: Bash, Python 3.8+ and curl (for remote downloads). The default target is `.claude/skills` when `.claude` exists in the current project, otherwise `.agents/skills`. Select `--claude`, `--agents` or `--dir <path>` explicitly if needed. Legacy `--global` still targets `~/.gemini/config/skills`.

```bash
# Preview without writing files
./install.sh nbp --agents --dry-run --json

# Machine-readable output through the same entry point
./install.sh list --json
```

Management help, diagnostics and agent-facing `SKILL.md` instructions use English. Polish catalogue copy, user examples and source data retain their original language. `update` replaces only known installed skills from the current checkout; it does not run `git pull`. Installation replaces local edits inside selected skills. [Installer and CLI contract](docs/cli.md).

### 2. Install by Prompting your AI Agent

Paste this prompt into your agent's chat:

```text
Install the inpost and biala-lista skills from https://github.com/b44x/ai-polish-skills into our project's skills directory.
```

Your agent will fetch the required directories and gain immediate access.

### 3. Using the Built-in CLI

If you have cloned the repository locally:

```bash
python3 scripts/cli.py install inpost biala-lista
python3 scripts/cli.py update
```

### 4. Claude Code — Plugin Marketplace

```bash
/plugin marketplace add b44x/ai-polish-skills
/plugin install polskie-skille@polskie-skille   # every skill
/plugin install nbp@polskie-skille              # or a single skill
```

### 5. Gemini CLI — Extension

```bash
gemini extensions install https://github.com/b44x/ai-polish-skills
```

---

## 🚀 How to Run Skills?

### Via AI Agent (Natural Language)
Once installed, your agent automatically executes the appropriate script based on your question:
- *"Check if contractor with NIP 5260250274 is an active VAT payer on the White List"*
- *"Who can sign contracts on behalf of company KRS 0000006865?"*
- *"Calculate PLN tax amount for a 1500 EUR invoice dated 2026-09-25 using official NBP rates"*
- *"Find the nearest Paczkomat in Warsaw near Chmielna street"*

### Standalone CLI Execution
Every skill can be executed directly from terminal:

```bash
# Verify NIP in Polish VAT White List
python3 skills/biala-lista/scripts/biala_lista.py nip 5260250274

# Verify signing authority in court register (KRS)
python3 skills/krs/scripts/krs.py repr 0000006865

# Convert foreign currency invoice according to Art. 31a VAT law
python3 skills/nbp/scripts/nbp.py invoice 1500 EUR 2026-09-25

# Locate parcel lockers near GPS coordinates
python3 skills/inpost/scripts/inpost.py near 52.2297 21.0122 --limit 3
```

---

## 🤖 Supported Agents and IDEs

| Environment | `SKILL.md` Support | Installation Directory |
|---|:---:|---|
| **Claude Code** | Native | plugin marketplace or `.claude/skills/<skill>/` |
| **Gemini CLI** | Native (extension) | `gemini extensions install …` |
| **GitHub Copilot (VS Code, CLI)** | Native | `.agents/skills/<skill>/`, `.github/skills/<skill>/` or `.claude/skills/<skill>/` |
| **Google Antigravity (AGY)** | Native | `.agents/skills/<skill>/` or `~/.gemini/config/skills/` |
| **Cursor** | Via `.cursorrules` / context | `.agents/skills/<skill>/` |
| **Windsurf** | Via `.windsurfrules` | `.agents/skills/<skill>/` |
| **OpenAI Codex** | Native | `.agents/skills/<skill>/` or `~/.agents/skills/<skill>/` |
| **Other agents** | Standard CLI & JSON | Any directory with Python scripts |

---

## 🛠 How to Add a New Skill?

Contributing a skill follows a simple, 8-step Pull Request process:

1. Select a Polish service or public register.
2. Verify source authenticity and usage terms.
3. Copy `templates/skill/` to `skills/<your-skill>/`.
4. Write instructions in `SKILL.md`.
5. Populate metadata in the YAML frontmatter header (manifest).
6. Implement Python script in `scripts/<your-skill>.py` (Python 3.8+ stdlib, clean JSON on stdout).
7. Run the validator (`python3 scripts/validate_skills.py`) and test harness (`python3 scripts/test_skills.py`).
8. Open a Pull Request to branch `dev`.

See **[CONTRIBUTING.md](CONTRIBUTING.md)** for detailed instructions and the PR checklist.

---

## 🌐 polskieskille.pl & Registry Layer

The repository generates deterministic, static registry files:
- `registry/registry.json` — Complete index of skills, metadata, categories, and file lists.
- `registry/registry.min.json` — Minified version for fast web fetching.
- `registry/schema.json` — Official JSON Schema for validation.

The **polskieskille.pl** platform directly consumes this registry to serve an interactive web catalog and discovery layer.

## Author & License

Created and maintained by: **Michell Hoduń** ([@b44x](https://github.com/b44x)).  
Repository: [github.com/b44x/ai-polish-skills](https://github.com/b44x/ai-polish-skills).  
License: [MIT License](LICENSE).
