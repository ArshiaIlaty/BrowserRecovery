#!/usr/bin/env python3
# Extract and open LinkedIn URLs from browser history

import argparse
import csv
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse
import time

def extract_linkedin_urls(history_file, output_file=None, unique_only=True, latest_only=None):
    """Extract LinkedIn URLs from history CSV file"""
    linkedin_entries = []
    seen_urls = set()
    
    print(f"Reading history from: {history_file}")
    
    with open(history_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # Skip header
        
        for row in reader:
            if len(row) >= 4:
                idx, time_iso, url, title = row[0], row[1], row[2], row[3]
                try:
                    parsed = urlparse(url)
                    if 'linkedin.com' in parsed.netloc.lower():
                        if unique_only:
                            if url not in seen_urls:
                                linkedin_entries.append((time_iso, url, title))
                                seen_urls.add(url)
                        else:
                            linkedin_entries.append((time_iso, url, title))
                except:
                    continue
    
    # Sort by date (most recent first)
    linkedin_entries.sort(key=lambda x: x[0], reverse=True)
    
    # Get latest entries if requested
    if latest_only:
        linkedin_entries = linkedin_entries[:latest_only]
        print(f"Found {len(linkedin_entries)} latest LinkedIn URLs")
    else:
        print(f"Found {len(linkedin_entries)} LinkedIn URLs")
    
    # Extract just URLs for backward compatibility
    linkedin_urls = [entry[1] for entry in linkedin_entries]
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            for time_iso, url, title in linkedin_entries:
                f.write(f"{time_iso},{url},{title}\n")
        print(f"Saved URLs to: {output_file}")
    
    return linkedin_urls, linkedin_entries

def open_urls_in_brave(urls, delay=1, max_urls=None, entries=None):
    """Open URLs in Brave browser with optional delay"""
    if max_urls:
        urls = urls[:max_urls]
        print(f"Opening first {max_urls} URLs...")
    
    print(f"Opening {len(urls)} URLs in Brave browser...")
    print("Press Ctrl+C to stop")
    
    try:
        for i, url in enumerate(urls, 1):
            if entries and i <= len(entries):
                time_iso, _, title = entries[i-1]
                print(f"[{i}/{len(urls)}] {time_iso} - {title[:50]}...")
            else:
                print(f"[{i}/{len(urls)}] Opening: {url[:80]}...")
            
            # Open in Brave
            subprocess.run([
                'open', '-a', 'Brave Browser', url
            ], check=False)
            
            if delay > 0 and i < len(urls):
                time.sleep(delay)
                
    except KeyboardInterrupt:
        print(f"\nStopped after opening {i} URLs")

def main():
    parser = argparse.ArgumentParser(description='Extract and open LinkedIn URLs from browser history')
    parser.add_argument('--history', default='complete_history.csv', 
                       help='History CSV file (default: complete_history.csv)')
    parser.add_argument('--output', help='Output file to save LinkedIn URLs')
    parser.add_argument('--open', action='store_true', 
                       help='Open URLs in Brave browser')
    parser.add_argument('--delay', type=float, default=1.0,
                       help='Delay between opening URLs in seconds (default: 1.0)')
    parser.add_argument('--max', type=int, 
                       help='Maximum number of URLs to open')
    parser.add_argument('--all', action='store_true',
                       help='Include duplicate URLs (default: unique only)')
    parser.add_argument('--latest', type=int,
                       help='Get only the latest N LinkedIn URLs')
    
    args = parser.parse_args()
    
    history_file = Path(args.history)
    if not history_file.exists():
        print(f"Error: History file not found: {history_file}", file=sys.stderr)
        sys.exit(1)
    
    # Extract LinkedIn URLs
    linkedin_urls, linkedin_entries = extract_linkedin_urls(
        history_file, 
        args.output, 
        unique_only=not args.all,
        latest_only=args.latest
    )
    
    if not linkedin_urls:
        print("No LinkedIn URLs found in history")
        return
    
    # Show some statistics
    print(f"\nLinkedIn URL Statistics:")
    print(f"Total URLs: {len(linkedin_urls)}")
    
    # Show domain breakdown
    domains = {}
    for url in linkedin_urls:
        try:
            domain = urlparse(url).netloc.lower()
            domains[domain] = domains.get(domain, 0) + 1
        except:
            pass
    
    print(f"Domain breakdown:")
    for domain, count in sorted(domains.items(), key=lambda x: x[1], reverse=True):
        print(f"  {domain}: {count}")
    
    # Open URLs if requested
    if args.open:
        print(f"\nOpening URLs with {args.delay}s delay...")
        open_urls_in_brave(linkedin_urls, args.delay, args.max, linkedin_entries)
    else:
        print(f"\nTo open these URLs in Brave, run:")
        if args.latest:
            print(f"python3 {sys.argv[0]} --open --latest {args.latest} --delay 2")
        else:
            print(f"python3 {sys.argv[0]} --open --delay 2 --max 50")

if __name__ == "__main__":
    main()
