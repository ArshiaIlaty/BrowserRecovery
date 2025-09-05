# save as open_urls_in_brave.py and run: python3 open_urls_in_brave.py myfile.csv 50
import csv, subprocess, sys, time

if len(sys.argv) < 2:
    print("Usage: python3 open_urls_in_brave.py <csv_path> [batch_size]")
    sys.exit(1)

csv_path = sys.argv[1]
batch = int(sys.argv[2]) if len(sys.argv) > 2 else 25

urls = []
with open(csv_path, encoding="utf-8") as f:
    r = csv.DictReader(f)
    for row in r:
        urls.append(row["url"])

print(f"Opening {len(urls)} URLs in batches of {batch}…")
for i in range(0, len(urls), batch):
    chunk = urls[i:i+batch]
    # On macOS, "open -a 'Brave Browser' <url>"
    for u in chunk:
        subprocess.Popen(["open", "-a", "Brave Browser", u])
    time.sleep(3)  # brief pause between batches