#!/usr/bin/env python3
"""
Extract URLs from Brave Chromium 'Sessions' files (Tabs_* / Session_*)
and save them to CSV for easy restoration.

Tested on macOS with Brave 2025 builds (Chromium-based).
This script is read-only and won't modify your session files.
"""

import argparse
import csv
import os
import re
import sys
from datetime import datetime
from pathlib import Path

# Regex to find URL-like byte sequences inside the binary session files.
# We focus on http/https for research tabs; add others if needed.
URL_BYTES_RE = re.compile(
    rb'(https?://[^\s\'"<>\\\x00]+)',
    flags=re.IGNORECASE
)

# Characters occasionally stuck to the end of URLs in the binary stream
TRAILING_TRIM = b').,;]}>'

def extract_urls_from_file(p: Path):
    """Return a list of decoded URLs found in a binary session file."""
    try:
        data = p.read_bytes()
    except Exception as e:
        print(f"[WARN] Could not read {p}: {e}", file=sys.stderr)
        return []

    found = []
    for m in URL_BYTES_RE.finditer(data):
        u = m.group(0)
        # Trim occasional trailing punctuation
        while len(u) > 0 and u[-1:] in TRAILING_TRIM:
            u = u[:-1]

        # Filter obviously broken tails (common in protobuf blobs)
        # e.g., cut at first embedded quote/bracket/space if present
        cutpoints = []
        for bad in (b'"', b"'", b"<", b">", b"[", b"]", b"{", b"}", b"|", b"\\", b" ", b"\t", b"\r", b"\n"):
            i = u.find(bad)
            if i != -1:
                cutpoints.append(i)
        if cutpoints:
            u = u[:min(cutpoints)]

        # Decode to text, safely
        try:
            url = u.decode("utf-8", errors="ignore")
        except Exception:
            continue

        # Skip obviously malformed or too-short matches
        if len(url) < 10:
            continue

        # Occasionally protobuf strings repeat; de-dupe later preserving order
        found.append(url)

    # De-duplicate while preserving order
    seen = set()
    deduped = []
    for url in found:
        if url not in seen:
            seen.add(url)
            deduped.append(url)
    return deduped

def write_csv(out_path: Path, urls, source_file: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["index", "url", "source_file"])
        for i, url in enumerate(urls, 1):
            w.writerow([i, url, source_file.name])

def main():
    parser = argparse.ArgumentParser(
        description="Extract http(s) URLs from Brave 'Sessions' (Tabs_*/Session_*) files."
    )
    parser.add_argument(
        "--sessions-dir",
        required=False,
        default=str(Path.home() / "Library/Application Support/BraveSoftware/Brave-Browser/Default/Sessions"),
        help="Path to Brave Sessions directory. Default is macOS path."
    )
    parser.add_argument(
        "--pattern",
        default="Tabs_,Session_",
        help="Comma-separated filename prefixes to parse (default: Tabs_,Session_)"
    )
    parser.add_argument(
        "--output-dir",
        default="brave_session_url_exports",
        help="Directory to write CSV outputs."
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Optionally limit the number of files processed (0 = no limit)."
    )
    args = parser.parse_args()

    sessions_dir = Path(args.sessions_dir).expanduser()
    if not sessions_dir.exists():
        print(f"[ERROR] Sessions directory not found: {sessions_dir}", file=sys.stderr)
        sys.exit(1)

    prefixes = [p.strip() for p in args.pattern.split(",") if p.strip()]
    files = [p for p in sessions_dir.iterdir()
             if p.is_file() and any(p.name.startswith(pref) for pref in prefixes)]
    if not files:
        print(f"[ERROR] No session files matching {prefixes} in {sessions_dir}", file=sys.stderr)
        sys.exit(2)

    # Process newest first (often most relevant)
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    if args.limit and args.limit > 0:
        files = files[:args.limit]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_base = Path(args.output_dir) / f"export_{timestamp}"
    out_base.mkdir(parents=True, exist_ok=True)

    total_urls = 0
    for p in files:
        print(f"[INFO] Parsing: {p.name}")
        urls = extract_urls_from_file(p)
        total_urls += len(urls)
        out_csv = out_base / f"{p.name}.urls.csv"
        write_csv(out_csv, urls, p)
        print(f"       → {len(urls)} URLs → {out_csv}")

    print(f"\n[DONE] Extracted {total_urls} total URLs from {len(files)} files.")
    print(f"CSV files are in: {out_base.resolve()}")
    print("\nTip: Open a CSV in a spreadsheet or use a small script to open batches of URLs in Brave.")

if __name__ == "__main__":
    main()