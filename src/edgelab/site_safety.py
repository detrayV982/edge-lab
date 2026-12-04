"""Scans the published web folder for secrets, raw data and anything that came from The Odds API."""
import hashlib
import re
from pathlib import Path

ALLOWED_SUFFIXES = {".html", ".css", ".js"}
ALLOWED_NAMES = {".nojekyll"}
LARGEST_BYTES = 200_000  # the real page files are a few kilobytes; a bigger file is probably raw data
FORBIDDEN_PATTERNS = {
    "key setting name": r"ODDS_API_KEY|api[_-]?key",
    "32 character hex key": r"\b[0-9a-f]{32}\b",
    "secret token": r"\b(sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16})",
    "web token": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.",
    "private key": r"BEGIN [A-Z ]*PRIVATE KEY",
    "odds service data": r"the-odds-api|commence_time|\"bookmakers\"",
    "raw data columns": r"home_moneyline|passing_epa",
}


# Short fingerprint of a file's exact contents.
def fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# Problems with one file's name, type or size.
def file_problems(path: Path) -> list[str]:
    problems = []
    if path.name.startswith(".env"):
        problems.append(f"{path.name}: environment file")
    if path.suffix not in ALLOWED_SUFFIXES and path.name not in ALLOWED_NAMES:
        problems.append(f"{path.name}: file type is not allowed")
    if path.stat().st_size > LARGEST_BYTES:
        problems.append(f"{path.name}: file is too large")
    return problems


# Problems found in one file's text.
def content_problems(path: Path) -> list[str]:
    text = path.read_bytes().decode("utf-8", errors="replace")
    return [f"{path.name}: {label}" for label, pattern in FORBIDDEN_PATTERNS.items()
            if re.search(pattern, text, re.IGNORECASE)]


# Every problem in the folder, including copies of any file in the raw data folder.
def scan_folder(folder: Path, raw_folder: Path) -> list[str]:
    raw_prints = {fingerprint(path) for path in raw_folder.rglob("*") if path.is_file()}
    problems = []
    for path in sorted(item for item in folder.rglob("*") if item.is_file()):
        problems += file_problems(path) + content_problems(path)
        if path.stat().st_size > 0 and fingerprint(path) in raw_prints:
            problems.append(f"{path.name}: copy of a raw data file")
    return problems
