#!/usr/bin/env python3
"""
Rebuild Brave windows from CSVs exported by:
 - extract_brave_session_urls.py (columns: index,url,source_file)
 - export_history_urls.py (columns: idx,time_iso,url,title,...)

Outputs:
 - windows/window_001.applescript (etc.)
 - open_all_windows.command (double-click to open all)
"""
import csv, os, sys, re
from pathlib import Path
from datetime import datetime

CSV_DIR = Path(".")  # current directory
OUT_DIR = Path("recovered_windows")
OUT_DIR.mkdir(exist_ok=True)
WIN_DIR = OUT_DIR / "windows"
WIN_DIR.mkdir(parents=True, exist_ok=True)

URL_COL_CANDIDATES = ["url", "URL"]
TIME_COL_CANDIDATES = ["time_iso", "time", "visited_at"]

# Heuristics
IDLE_GAP_SECONDS = 12 * 60   # new window if gap > 12 min
MAX_URLS_PER_WINDOW = 200    # safety

def parse_time(s):
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except Exception:
            pass
    return None

def iter_urls_from_csv(path: Path):
    with path.open(encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        # find columns
        url_col = next((c for c in URL_COL_CANDIDATES if c in r.fieldnames), None)
        time_col = next((c for c in TIME_COL_CANDIDATES if c in r.fieldnames), None)
        if not url_col:
            return
        for row in r:
            url = row.get(url_col, "").strip()
            if not url or not url.startswith(("http://","https://")):
                continue
            t = None
            if time_col and row.get(time_col):
                t = parse_time(row[time_col])
            yield (t, url)

def collect_all_urls(csv_paths):
    items = []
    for p in csv_paths:
        for t, url in iter_urls_from_csv(p):
            items.append((t, url))
    # sort by time if present, else keep stable order with None at end
    items.sort(key=lambda x: (x[0] is None, x[0] or datetime.max))
    # dedupe preserving order
    seen = set()
    deduped = []
    for t, url in items:
        if url not in seen:
            seen.add(url)
            deduped.append((t, url))
    return deduped

def cluster_into_windows(items):
    windows = []
    cur = []
    last_t = None
    for t, url in items:
        if last_t and t and (t - last_t).total_seconds() > IDLE_GAP_SECONDS and len(cur) > 0:
            windows.append(cur)
            cur = []
        cur.append((t, url))
        if t:
            last_t = t
    if cur:
        windows.append(cur)

    # Fallback: if no times at all, just put everything into ~6 chunks
    if all(t is None for t, _ in items):
        k = 6
        n = max(1, len(items)//k)
        windows = [items[i:i+n] for i in range(0, len(items), n)]
    # enforce max per window
    fixed = []
    for w in windows:
        for i in range(0, len(w), MAX_URLS_PER_WINDOW):
            fixed.append(w[i:i+MAX_URLS_PER_WINDOW])
    return fixed

def write_applescript_for_window(idx, urls):
    # AppleScript that opens one Brave window and loads all URLs as tabs
    script_path = WIN_DIR / f"window_{idx:03d}.applescript"
    with script_path.open("w", encoding="utf-8") as f:
        f.write('tell application "Brave Browser"\n')
        f.write('  activate\n')
        f.write('  set w to make new window\n')
        first = True
        for _, url in urls:
            if first:
                f.write(f'  set URL of active tab of w to "{url}"\n')
                first = False
            else:
                f.write(f'  tell w to make new tab with properties {{URL:"{url}"}}\n')
        f.write('end tell\n')
    return script_path

def write_master_launcher(n_windows):
    # shell script to run all AppleScripts in order
    sh = OUT_DIR / "open_all_windows.command"
    with sh.open("w", encoding="utf-8") as f:
        f.write("#!/bin/bash\n")
        f.write("set -euo pipefail\n")
        f.write('DIR="$(cd "$(dirname "$0")" && pwd)"\n')
        f.write('cd "$DIR/windows"\n')
        f.write('for s in $(ls window_*.applescript | sort); do\n')
        f.write('  echo "Opening $s"\n')
        f.write('  osascript "$s"\n')
        f.write('  sleep 2\n')
        f.write('done\n')
    os.chmod(sh, 0o755)
    return sh

def main():
    # pick all CSVs in current dir (you can narrow if you want)
    csvs = [p for p in CSV_DIR.iterdir() if p.suffix.lower()==".csv"]
    if not csvs:
        print("No CSV files found here. Put your exported CSVs in this folder and run again.")
        sys.exit(1)

    items = collect_all_urls(csvs)
    print(f"Collected {len(items)} unique URLs from {len(csvs)} CSV files.")
    windows = cluster_into_windows(items)
    print(f"→ Grouped into {len(windows)} window(s).")

    for i, w in enumerate(windows, 1):
        write_applescript_for_window(i, w)
    launcher = write_master_launcher(len(windows))
    print(f"\nCreated AppleScripts in: {WIN_DIR.resolve()}")
    print(f"Double-click to open all windows: {launcher.resolve()}")

if __name__ == "__main__":
    main()