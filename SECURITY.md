# Security Policy

## Supported versions

Security fixes are made on `main` and shipped in the next release. Only the
[latest release](https://github.com/b44x/ai-polish-skills/releases/latest) and
`main` are supported; please update before reporting.

## Reporting a vulnerability

**Please do not open a public issue, discussion or pull request for a security problem.**

Report it privately through GitHub:
[**Report a vulnerability**](https://github.com/b44x/ai-polish-skills/security/advisories/new)
(repository → *Security* → *Report a vulnerability*).

Please include:

- the affected skill, script or installer file and version (tag or commit);
- steps to reproduce, with the exact command and input;
- the impact you observed or expect;
- a suggested fix, if you have one.

## What to expect

- Acknowledgement within 7 days.
- An assessment and, if confirmed, a fix and a release as soon as practical.
- A published GitHub Security Advisory crediting you, unless you prefer to stay anonymous.

Please give us a reasonable chance to release a fix before disclosing the issue publicly.

## Scope

In scope:

- skill scripts in `skills/*/scripts/` and their instructions in `skills/*/SKILL.md`;
- the installer and catalogue tools: `install.sh` and `scripts/`;
- the published registry files in `registry/`.

Out of scope (report these to the operator of the service):

- vulnerabilities in the public APIs and websites that skills query (for example NBP,
  the Ministry of Finance, KRS, GUGiK);
- incorrect or outdated data returned by those sources.

## Installation integrity and data flow

How to review the code before installing, verify a pinned release with
`--ref` / `--sha256`, and which hosts each skill contacts:
[docs/security.md](docs/security.md).
