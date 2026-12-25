#!/usr/bin/env python3
"""Keep docs/security.md's network table in step with the hosts scripts request."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "security.md"

# Hosts that appear only as documentation links, output links or User-Agent text.
LINK_ONLY = {
    "github.com", "www.google.com", "inpost.pl", "fwcdn.pl", "www.gov.pl", "prs.ms.gov.pl",
    "isap.sejm.gov.pl", "www.geoportal.gov.pl", "www.w3.org", "www.opengis.net",
    "mapserver.gis.umn.edu", "schemas.opengis.net", "eli.gov.pl", "dziennikustaw.gov.pl",
    "nbp.pl", "www.nbp.pl", "schemas.openxmlformats.org",
}
HOST = re.compile(r"https?://([a-z0-9.-]+\.[a-z]{2,})", re.I)


def documented():
    text = DOC.read_text(encoding="utf-8")
    block = text.split("<!-- network-hosts:start -->", 1)[1].split("<!-- network-hosts:end -->", 1)[0]
    table = {}
    for line in block.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] not in ("Skill", "---"):
            table[cells[0]] = set(re.findall(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", cells[1]))
    return table


class SecurityDoc(unittest.TestCase):
    def test_every_skill_has_a_row(self):
        skills = {p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file()}
        self.assertEqual(skills, set(documented()))

    def test_requested_hosts_are_documented(self):
        table = documented()
        for skill, hosts in table.items():
            found = set()
            for script in (ROOT / "skills" / skill / "scripts").glob("*.py"):
                found |= {h.lower() for h in HOST.findall(script.read_text(encoding="utf-8"))}
            missing = found - hosts - LINK_ONLY
            self.assertFalse(missing, "%s requests undocumented hosts: %s" % (skill, sorted(missing)))


if __name__ == "__main__":
    unittest.main()
