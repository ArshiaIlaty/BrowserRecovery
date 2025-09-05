# BrowserRecovery

A Python toolkit for recovering and restoring browser sessions from Brave Browser on macOS. This project helps you extract URLs from browser history and session files, then rebuild them into organized browser windows.

## Features

- **Extract URLs from Brave History**: Export browsing history from Brave's SQLite database with flexible time filtering
- **Extract URLs from Session Files**: Parse Brave's binary session files to recover lost tabs and windows
- **Rebuild Browser Windows**: Automatically organize recovered URLs into logical browser windows using AppleScript
- **Batch URL Opening**: Open multiple URLs in batches to avoid overwhelming the browser

## Requirements

- macOS (for AppleScript integration)
- Python 3.6+
- Brave Browser
- Standard Python libraries (sqlite3, csv, pathlib, etc.)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/BrowserRecovery.git
cd BrowserRecovery
```

2. No additional dependencies required - uses only Python standard library.

## Usage

### 1. Extract URLs from Brave History

Export your browsing history with flexible time filtering:

```bash
# Export all history
python3 export_history_urls.py

# Export history since a specific date
python3 export_history_urls.py --since "2025-01-01"

# Export history around a specific time (useful for recovering lost sessions)
python3 export_history_urls.py --around "2025-01-05T13:50" --hours 6

# Export with custom output file
python3 export_history_urls.py --out my_history.csv
```

### 2. Extract URLs from Session Files

Recover URLs from Brave's session files (useful when tabs are lost):

```bash
# Extract from default Brave sessions directory
python3 extract_brave_session_urls.py

# Extract from custom directory
python3 extract_brave_session_urls.py --sessions-dir "/path/to/sessions"

# Limit number of files processed
python3 extract_brave_session_urls.py --limit 10
```

### 3. Rebuild Browser Windows

Organize extracted URLs into logical browser windows:

```bash
# Process all CSV files in current directory
python3 rebuild_windows_from_csvs.py
```

This will:
- Read all CSV files in the current directory
- Group URLs by time gaps (12+ minute gaps create new windows)
- Generate AppleScript files for each window
- Create a master launcher script

### 4. Open URLs in Batches

Open URLs from a CSV file in controlled batches:

```bash
# Open URLs in batches of 25 (default)
python3 open_urls_in_brave.py history_export.csv

# Open URLs in batches of 50
python3 open_urls_in_brave.py history_export.csv 50
```

## File Structure

```
BrowserRecovery/
├── export_history_urls.py      # Export URLs from Brave history database
├── extract_brave_session_urls.py # Extract URLs from session files
├── rebuild_windows_from_csvs.py  # Rebuild browser windows from CSVs
├── open_urls_in_brave.py       # Batch open URLs in Brave
├── .gitignore                  # Git ignore file
└── README.md                   # This file
```

## Output Files

- **CSV Files**: Exported URLs with metadata (time, title, etc.)
- **AppleScript Files**: Generated scripts to open organized browser windows
- **Launcher Script**: `open_all_windows.command` - double-click to restore all windows

## Privacy & Security

⚠️ **Important**: This tool accesses your browser history and session data, which may contain sensitive information.

- All scripts are read-only and won't modify your browser data
- Generated CSV files contain your browsing history - keep them secure
- The `.gitignore` file excludes personal data files from version control
- Consider the privacy implications before sharing exported data

## Troubleshooting

### Database Locked Error
If you get "database is locked" errors:
1. Close Brave Browser completely
2. Wait a few seconds
3. Run the script again

### No Session Files Found
- Ensure Brave Browser is installed in the default location
- Check that you have session files in the Sessions directory
- Use `--sessions-dir` to specify a custom path

### AppleScript Permission Issues
On macOS, you may need to grant Terminal/your terminal app permission to control other applications:
1. System Preferences → Security & Privacy → Privacy → Automation
2. Add your terminal app and allow it to control Brave Browser

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source. Please ensure you comply with Brave Browser's terms of service when using this tool.

## Disclaimer

This tool is provided as-is for educational and recovery purposes. Use at your own risk. The authors are not responsible for any data loss or privacy issues that may arise from using this software.
