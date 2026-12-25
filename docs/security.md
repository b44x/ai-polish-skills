# Security, integrity and data flow

This page answers three questions before you install anything: what exactly is
downloaded, how to verify it, and which servers each skill talks to.

## Review the code before installing

- Installer bootstrap: [`install.sh`](../install.sh) (download, digest check, safe unpack)
- Installation logic: [`scripts/installer.py`](../scripts/installer.py) and [`scripts/cli.py`](../scripts/cli.py)
- Each skill: `skills/<name>/SKILL.md` (agent instructions) and `skills/<name>/scripts/*.py`

All scripts use only the Python 3.8+ standard library: there is no `pip install`
and no third-party code is fetched at install or run time.

You do not have to pipe anything into Bash. Download, read, then run:

```bash
curl -fsSLo install.sh https://raw.githubusercontent.com/b44x/ai-polish-skills/v0.13.0/install.sh
less install.sh
bash install.sh --ref v0.13.0 --sha256 <digest> nbp
```

## Reproducible, verified installs

Without options the remote installer downloads the moving `main` branch and
prints the archive's SHA-256 on stderr. For a reproducible install pin a release
tag (or a full commit SHA) and the digest you expect:

```bash
curl -fsSL https://raw.githubusercontent.com/b44x/ai-polish-skills/v0.13.0/install.sh \
  | bash -s -- --ref v0.13.0 --sha256 <digest> install biala-lista krs
```

| Option | Environment variable | Effect |
|---|---|---|
| `--ref <tag or commit>` | `AI_POLISH_SKILLS_REF` | Downloads `github.com/b44x/ai-polish-skills/archive/<ref>.tar.gz` instead of `main` |
| `--sha256 <hex>` | `AI_POLISH_SKILLS_SHA256` | Refuses to unpack (exit 69, nothing installed) unless the archive digest matches |

To obtain a digest independently of the installer:

```bash
curl -fsSL https://github.com/b44x/ai-polish-skills/archive/v0.13.0.tar.gz | sha256sum
```

Archive validation additionally rejects absolute paths, `..`, links, special
files, more than 10 000 entries or more than 512 MiB, and archives with other
than one top-level directory. The options apply only to remote installs; a
local checkout installs its own files (use `git checkout <tag>` there).

## What leaves your computer

The installer contacts only `raw.githubusercontent.com` (the bootstrap script, if
you use the one-liner) and `github.com` (the source archive). It sends no
telemetry.

When a skill runs it sends **only the parameters of that query** (for example a
NIP, a station name or coordinates) to the public source listed below, over HTTPS.
Nothing is sent to the authors of this project. A `User-Agent` such as
`ai-polish-skills-nbp/1.0.0 (+https://github.com/b44x/ai-polish-skills)`
identifies the tool, not you. Links in the output (for example Google Maps or
tracking pages) are returned as text and are not opened by the script.

<!-- network-hosts:start -->
| Skill | Hosts contacted |
|---|---|
| adresy | services.gugik.gov.pl |
| apteki | rejestry.ezdrowie.gov.pl |
| biala-lista | wykazpodatnikowvat.mf.gov.pl |
| ceny-deweloperow | api.dane.gov.pl and the publisher file URLs it lists |
| cert-pl | hole.cert.pl |
| dzialki | uldk.gugik.gov.pl |
| energia | api.raporty.pse.pl |
| filmweb | www.filmweb.pl |
| imgw | danepubliczne.imgw.pl |
| inpost | api-shipx-pl.easypack24.net |
| kontrahent | wykazpodatnikowvat.mf.gov.pl, api-krs.ms.gov.pl |
| krs | api-krs.ms.gov.pl |
| leki | rejestry.ezdrowie.gov.pl |
| moja-gmina | bdl.stat.gov.pl |
| nbp | api.nbp.pl |
| nfz | apinfz.nfz.gov.pl |
| nieruchomosci | mapy.geoportal.gov.pl |
| odjazdy | ckan.multimediagdansk.pl, ckan2.multimediagdansk.pl, www.peka.poznan.pl, www.zditm.szczecin.pl |
| odsetki | static.nbp.pl, api.nbp.pl |
| ostrzezenia-gis | www.gov.pl |
| otwarte-dane | api.dane.gov.pl |
| prawo | api.sejm.gov.pl |
| produkty | world.openfoodfacts.org, world.openfoodfacts.net, search.openfoodfacts.org |
| przetargi | ezamowienia.gov.pl |
| sejm | api.sejm.gov.pl |
| smog | api.gios.gov.pl |
| solid-jobs | solid.jobs |
| terminy | none (offline) |
<!-- network-hosts:end -->

`scripts/test_security_doc.py` checks that every host a script requests is listed
here, so this table cannot silently fall behind the code.

## Reporting a vulnerability

Please open a private security advisory on GitHub
(`Security` → `Report a vulnerability`) rather than a public issue.
