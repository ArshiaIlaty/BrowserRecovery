#!/usr/bin/env python3
# Export Brave History URLs since a given date, optionally around a focus timestamp

import argparse, sqlite3, os, sys, csv, datetime, math
from pathlib import Path

EPOCH = datetime.datetime(1601, 1, 1)  # Chromium epoch

def chrome_to_dt(us):
    # Chrome stores microseconds since 1601-01-01 UTC
    return EPOCH + datetime.timedelta(microseconds=us)

def dt_to_chrome(dt):
    return int((dt - EPOCH).total_seconds() * 1_000_000)

def parse_iso(s):
    # Accept 'YYYY-MM-DD' or 'YYYY-MM-DDTHH:MM'
    fmts = ("%Y-%m-%d", "%Y-%m-%dT%H:%M")
    for f in fmts:
        try:
            return datetime.datetime.strptime(s, f)
        except ValueError:
            pass
    raise ValueError("Use YYYY-MM-DD or YYYY-MM-DDTHH:MM")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--history", default=str(Path.home() / "Library/Application Support/BraveSoftware/Brave-Browser/Default/History"),
                   help="Path to Brave History SQLite file.")
    p.add_argument("--since", required=False, help="Only include visits since this date (YYYY-MM-DD or YYYY-MM-DDTHH:MM).")
    p.add_argument("--until", required=False, help="Only include visits up to this date/time.")
    p.add_argument("--around", required=False, help="Focus timestamp (YYYY-MM-DDTHH:MM); will include +/- hours window.")
    p.add_argument("--hours", type=float, default=6.0, help="+/- hours window if using --around (default 6).")
    p.add_argument("--limit", type=int, default=0, help="Max rows (0=no limit).")
    p.add_argument("--out", default="history_export.csv", help="Output CSV path.")
    args = p.parse_args()

    hist = Path(args.history).expanduser()
    if not hist.exists():
        print(f"[ERROR] History not found: {hist}", file=sys.stderr); sys.exit(1)

    # Build time filters
    since_ts = until_ts = None
    if args.around:
        center = parse_iso(args.around)
        since_ts = dt_to_chrome(center - datetime.datetime.resolution * 0)  # placeholder
        since_ts = dt_to_chrome(center - datetime.timedelta(hours=args.hours))
        until_ts = dt_to_chrome(center + datetime.timedelta(hours=args.hours))
    if args.since:
        since_ts = dt_to_chrome(parse_iso(args.since))
    if args.until:
        until_ts = dt_to_chrome(parse_iso(args.until))

    q = """
    SELECT
      v.id,
      v.url,
      u.title,
      v.visit_time,
      v.transition,
      v.from_visit
    FROM visits v
    JOIN urls u ON v.url = u.id
    """
    where = []
    params = []
    if since_ts is not None:
        where.append("v.visit_time >= ?"); params.append(since_ts)
    if until_ts is not None:
        where.append("v.visit_time <= ?"); params.append(until_ts)
    if where:
        q += " WHERE " + " AND ".join(where)
    q += " ORDER BY v.visit_time ASC"
    if args.limit and args.limit > 0:
        q += f" LIMIT {int(args.limit)}"

    # Open DB read-only with timeout and retry logic
    # Try WAL mode first for better concurrent access, fallback to regular mode
    uri_wal = f"file:{hist}?mode=ro&journal_mode=WAL"
    uri_regular = f"file:{hist}?mode=ro"
    max_retries = 3
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            # Try WAL mode first
            try:
                con = sqlite3.connect(uri_wal, uri=True, timeout=30.0)
            except sqlite3.OperationalError:
                # Fallback to regular mode if WAL not supported
                con = sqlite3.connect(uri_regular, uri=True, timeout=30.0)
            
            cur = con.cursor()
            rows = list(cur.execute(q, params))
            break
        except sqlite3.OperationalError as e:
            if "database is locked" in str(e) and attempt < max_retries - 1:
                print(f"[WARNING] Database locked (attempt {attempt + 1}/{max_retries}). Retrying in {retry_delay}s...", file=sys.stderr)
                if 'con' in locals():
                    con.close()
                import time
                time.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
            else:
                print(f"[ERROR] Database error: {e}", file=sys.stderr)
                print("[TIP] Try closing Brave browser completely and run again.", file=sys.stderr)
                sys.exit(1)

    out = Path(args.out)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["idx","time_iso","url","title","transition","from_visit"])
        for i,(vid, url_id, title, vt, trans, fromv) in enumerate(rows,1):
            t = chrome_to_dt(vt).isoformat(sep=" ", timespec="seconds")
            # Fetch URL from urls table
            url = cur.execute("SELECT url FROM urls WHERE id = ?", (url_id,)).fetchone()[0]
            w.writerow([i, t, url, title or "", trans, fromv])

    con.close()
    print(f"[DONE] Wrote {len(rows)} rows to {out.resolve()}")
    print("Tip: Use --around '2025-09-05T13:50' --hours 8 to focus on your lost session window.")

if __name__ == "__main__":
    main()