"""Validate the public repository: allowlisted files only, approved records only.

This repository is a controlled publication target. Anything outside the
allowlist, any record field beyond id/title/summary, any secret or personal
data pattern, or a release hash mismatch fails the check.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE_FILES = {"index.html", "style.css", "public-records.json"}
ALLOWED_FILES = SITE_FILES | {
    "README.md", "AGENTS.md", "CLAUDE.md", ".nojekyll", "release-hashes.json",
}
ALLOWED_DIRS = {".github", "scripts", "tests"}
RECORD_FIELDS = {"id", "title", "summary"}
ID_PATTERN = re.compile(r"[a-z0-9][a-z0-9-]*")
PATTERNS = [
    (r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "private key"),
    (r"gh[pousr]_[A-Za-z0-9_]{30,}", "GitHub token"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "email address"),
    (r"(?:\+84|0)(?:3|5|7|8|9)\d{8}\b", "Vietnamese mobile number"),
]


def check_files(root):
    errors = []
    for path in sorted(Path(root).rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if rel.parts[0] in ALLOWED_DIRS or ".git" in rel.parts:
            continue
        if len(rel.parts) > 1 or rel.name not in ALLOWED_FILES:
            errors.append(f"file outside the public allowlist: {rel.as_posix()}")
    for name in sorted(SITE_FILES):
        if not (Path(root) / name).is_file():
            errors.append(f"missing site file: {name}")
    return errors


def check_records(root):
    path = Path(root) / "public-records.json"
    if not path.is_file():
        return []
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"public-records.json is not valid JSON: {error}"]
    if not isinstance(records, list):
        return ["public-records.json must be a list"]
    errors, seen = [], set()
    for i, record in enumerate(records, 1):
        if not isinstance(record, dict) or set(record) != RECORD_FIELDS:
            errors.append(f"record {i}: fields must be exactly id, title, summary")
            continue
        if not ID_PATTERN.fullmatch(str(record["id"])):
            errors.append(f"record {i}: invalid id")
        if record["id"] in seen:
            errors.append(f"record {i}: duplicate id {record['id']}")
        seen.add(record["id"])
        for field in ("title", "summary"):
            if not str(record[field]).strip():
                errors.append(f"record {i}: {field} must be non-empty")
    return errors


def check_hashes(root):
    path = Path(root) / "release-hashes.json"
    if not path.is_file():
        return []
    try:
        hashes = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"release-hashes.json is not valid JSON: {error}"]
    if not isinstance(hashes, dict) or set(hashes) != SITE_FILES:
        return ["release-hashes.json must list exactly the three site files"]
    errors = []
    for name, expected in sorted(hashes.items()):
        actual = hashlib.sha256((Path(root) / name).read_bytes()).hexdigest()
        if actual != expected:
            errors.append(f"{name}: sha256 does not match release-hashes.json")
    return errors


def check_patterns(root):
    errors = []
    for name in sorted(SITE_FILES):
        path = Path(root) / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern, label in PATTERNS:
            if re.search(pattern, text):
                errors.append(f"{name}: possible {label}")
    return errors


def check(root=ROOT):
    return check_files(root) + check_records(root) + check_hashes(root) + check_patterns(root)


if __name__ == "__main__":
    failures = check()
    if failures:
        print("\n".join(failures), file=sys.stderr)
        raise SystemExit(1)
    print("Public repository contains only approved, allowlisted content.")
