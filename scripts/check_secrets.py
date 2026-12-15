#!/usr/bin/env python3
"""Check the Git index or working tree without printing matched values."""
import argparse
from fnmatch import fnmatchcase
import os
from pathlib import Path
import re
import subprocess
import sys

PRIVATE = (
    ".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "id_rsa", "id_ed25519",
    ".netrc", ".npmrc", ".pypirc", "rclone.conf*", "credentials*.json",
    "client_secret*.json", "service-account*.json", "token*.json", "cookies*.txt",
    "cookies*.json", "*.log", "*.log.*",
)
RULES = {
    "private key": rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----",
    "provider credential": rb"\b(?:AKIA[A-Z0-9]{16}|ASIA[A-Z0-9]{16}|gh[pousr]_[\w-]{20,}|github_pat_[\w-]{30,}|sk-[\w-]{20,}|AIza[\w-]{35}|ya29\.[\w.-]{15,}|xox[baprs]-[\w-]{12,})",
    "authorization": rb"(?i)\b(?:bearer|basic)\s+[a-z0-9._~+/=-]{10,}",
    "URL password": rb"(?i)\b[a-z][\w+.-]*://[^\s/:@]+:[^\s/@]+@",
    "credential assignment": (
        rb"""(?i)(?:^|[^a-z0-9])(?:api[_-]?key|token|password|passwd|secret|secret[_-]?(?:access[_-]?)?key|cookie|authorization|accessToken|refreshToken|clientSecret|apiToken|x-amz-signature)"""
        rb"""["']?\s*[:=]\s*["']?(?!\$|<|\{|os\.getenv|os\.environ|process\.env)[a-z0-9_+./%~=-]{8,}"""
    ),
}
PATTERNS = {name: re.compile(rule) for name, rule in RULES.items()}


def git(*args):
    return subprocess.check_output(["git", *args])


def files(worktree):
    if worktree:
        for name in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split(b"\0"):
            if name:
                path = Path(os.fsdecode(name))
                if path.is_symlink() or path.is_file():
                    yield path, None
    else:
        for record in git("ls-files", "--stage", "-z").split(b"\0"):
            if record:
                meta, name = record.split(b"\t", 1)
                mode, oid, stage = meta.split()
                if stage != b"0":
                    raise ValueError("Resolve merge conflicts before scanning")
                if mode != b"160000":
                    yield Path(os.fsdecode(name)), oid.decode()


def check(path, oid):
    name = path.name.lower()
    if (name != ".env.example" and any(fnmatchcase(name, p) for p in PRIVATE)
            or any(p.lower() in ("secrets", ".secrets") for p in path.parts[:-1])):
        return "private filename"
    if oid:
        data = git("cat-file", "blob", oid)
    elif path.is_symlink():
        data = os.fsencode(os.readlink(path))
    else:
        data = path.read_bytes()
    for number, line in enumerate(data.splitlines(), 1):
        for label, pattern in PATTERNS.items():
            if pattern.search(line):
                return f"line {number} ({label})"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worktree", action="store_true", help="Include untracked, non-ignored files")
    args = parser.parse_args()
    os.chdir(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n")))
    blocked = False
    for path, oid in files(args.worktree):
        finding = check(path, oid)
        if finding:
            print(f"Review {str(path)!r}, {finding}", file=sys.stderr)
            blocked = True
    if blocked:
        sys.exit("Secret check failed. Remove sensitive data and stage the corrected files.")
    print("Secret check passed.")


if __name__ == "__main__":
    main()
