#!/usr/bin/env bash
# Thin bootstrap: all catalogue and installation behavior lives in scripts/cli.py.
# Works from a checkout and via: curl -fsSL <install.sh URL> | bash -s -- [args]
set -euo pipefail

fail() { printf 'Error: %s\n' "$1" >&2; exit "$2"; }
command -v python3 >/dev/null 2>&1 || fail 'Python 3.8+ is required.' 69
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' || fail 'Python 3.8+ is required.' 69

# Bootstrap-only options for reproducible remote installs; everything else goes to the CLI.
#   --ref <tag|commit>   download that release tag or commit instead of the moving `main`
#   --sha256 <hex>       refuse to unpack unless the downloaded archive has this SHA-256
# Environment equivalents: AI_POLISH_SKILLS_REF, AI_POLISH_SKILLS_SHA256.
REF="${AI_POLISH_SKILLS_REF:-}"
EXPECTED_SHA256="${AI_POLISH_SKILLS_SHA256:-}"
PASS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --ref) [[ $# -ge 2 ]] || fail '--ref requires a tag or commit.' 64; REF="$2"; shift 2 ;;
    --ref=*) REF="${1#--ref=}"; shift ;;
    --sha256) [[ $# -ge 2 ]] || fail '--sha256 requires a hex digest.' 64; EXPECTED_SHA256="$2"; shift 2 ;;
    --sha256=*) EXPECTED_SHA256="${1#--sha256=}"; shift ;;
    *) PASS+=("$1"); shift ;;
  esac
done
set -- ${PASS[@]+"${PASS[@]}"}
if [[ -n "$REF" ]] && { [[ ! "$REF" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$ ]] || [[ "$REF" == *..* ]]; }; then
  fail '--ref must be a release tag (e.g. v0.13.0) or a commit SHA.' 64
fi
EXPECTED_SHA256="$(printf '%s' "$EXPECTED_SHA256" | tr 'A-F' 'a-f')"
if [[ -n "$EXPECTED_SHA256" && ! "$EXPECTED_SHA256" =~ ^[0-9a-f]{64}$ ]]; then
  fail '--sha256 must be 64 hexadecimal characters.' 64
fi

# Preserve the original shorthand: no command means install (all or named skills).
case "${1:-}" in
  list|ls|search|find|info|show|install|update|validate|test|--help|-h) ;;
  *) set -- install "$@" ;;
esac

# A piped script has no BASH_SOURCE; never guess that cwd is its source.
SCRIPT_DIR=""
if [[ -n "${BASH_SOURCE[0]:-}" ]]; then
  SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
fi
if [[ -n "$SCRIPT_DIR" && -f "$SCRIPT_DIR/scripts/cli.py" && -d "$SCRIPT_DIR/skills" ]]; then
  if [[ -n "$REF" || -n "$EXPECTED_SHA256" ]]; then
    fail '--ref/--sha256 apply to remote installs; a checkout installs its own files (use git checkout <tag>).' 64
  fi
  exec python3 "$SCRIPT_DIR/scripts/cli.py" "$@"
fi

command -v curl >/dev/null 2>&1 || fail 'curl is required for remote installation.' 69
TEMP_DIR="$(mktemp -d)" || fail 'Cannot create a temporary directory.' 73
trap 'rm -rf -- "$TEMP_DIR"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
if [[ -n "$REF" ]]; then
  TARBALL_URL="https://github.com/b44x/ai-polish-skills/archive/${REF}.tar.gz"
else
  TARBALL_URL='https://github.com/b44x/ai-polish-skills/archive/refs/heads/main.tar.gz'
fi
curl --fail --silent --show-error --location --connect-timeout 15 --max-time 180 \
  --retry 2 --output "$TEMP_DIR/source.tar.gz" "$TARBALL_URL" || fail 'Could not download the skill catalogue.' 69

# Verify the digest, then validate archive paths/types before extraction (also works on Python 3.8).
# Prints the single top-level directory name on stdout.
SOURCE_NAME="$(python3 - "$TEMP_DIR" "$EXPECTED_SHA256" "${REF:-main}" <<'PY'
import hashlib
import pathlib
import sys
import tarfile

root, expected, ref = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
archive_path = root / "source.tar.gz"
digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
if expected and digest != expected:
    print("Error: Archive SHA-256 mismatch for %s: expected %s, got %s. Nothing was installed."
          % (ref, expected, digest), file=sys.stderr)
    sys.exit(69)
if not expected:
    print("Note: installing unverified %s (archive SHA-256 %s). For a reproducible install pass "
          "--ref <release tag> --sha256 <digest>." % (ref, digest), file=sys.stderr)
try:
    with tarfile.open(str(archive_path), "r:gz") as archive:
        members = archive.getmembers()
        if not members or len(members) > 10000 or sum(m.size for m in members) > 512 * 1024 * 1024:
            raise ValueError("Invalid archive size")
        tops = set()
        for member in members:
            path = pathlib.PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts or not path.parts:
                raise ValueError("Invalid archive path")
            if member.name == "pax_global_header" and member.type in (tarfile.XGLTYPE, tarfile.XHDTYPE):
                continue
            if not path.parts[0].startswith("ai-polish-skills-"):
                raise ValueError("Invalid archive path")
            if not (member.isfile() or member.isdir()):
                raise ValueError("Archive links and special files are not supported")
            tops.add(path.parts[0])
        if len(tops) != 1:
            raise ValueError("Archive must contain exactly one top-level directory")
        top = tops.pop()
        selected = [m for m in members if m.name.startswith(top)]
        # Python 3.12+ warns without an explicit filter; "data" also blocks unsafe entries.
        if hasattr(tarfile, "data_filter"):
            archive.extractall(str(root), members=selected, filter="data")
        else:
            archive.extractall(str(root), members=selected)
    if not (root / top / "scripts" / "cli.py").is_file():
        raise ValueError("Missing catalogue CLI")
except (OSError, tarfile.TarError, ValueError) as exc:
    print("Error: Cannot unpack the skill catalogue: " + str(exc), file=sys.stderr)
    sys.exit(69)
print(top)
PY
)" || exit $?
# Do not exec: the EXIT trap must clean the downloaded source after the CLI exits.
python3 "$TEMP_DIR/$SOURCE_NAME/scripts/cli.py" "$@"
