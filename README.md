# Instagram DMs Sender Automation

[👷‍♂️️ Are You struggling with webscraping and need Data scraped? Click Here!](https://docs.google.com/forms/d/e/1FAIpQLSf5ynXLO0JLZwaONaUULgN2VGWX71mjrTwPGNtPvQSRYL-wIQ/viewform)

[✨ Support Me :-](https://buymeacoffee.com/kevdigishop)

[📌 Join Webscraping Community :-](https://t.me/scrapesgen)


This script automates sending direct messages (DMs) on Instagram using Playwright for browser automation.

## Features

- Automatically logs into Instagram using session cookies or credentials
- Follows users before sending DMs
- Sends randomized messages from a predefined list
- Tracks sent messages to avoid duplicates
- Handles Instagram's UI changes and popups

## Prerequisites

- Python 3.7+
- Playwright browsers

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers:
```bash
playwright install
```

## Setup

1. Create a `.env` file with your Instagram credentials:
```
Insta_Username=your_username
Insta_Password=your_password
```

2. Create two text files:
   - `usernames.txt` - List of Instagram usernames to message (one per line)
   - `messages.txt` - List of messages to send (one per line, will be randomized)

## Usage

Run the script:
```bash
python send_dms.py
```

## Important Notes

- Use responsibly and comply with Instagram's terms of service
- The script includes delays to mimic human behavior
- Sent messages are tracked in `sent_dms.json`
- Failed users are removed from `usernames.txt`
- Login session is saved for future use

## Disclaimer

This tool is for educational purposes only. Use at your own risk and respect Instagram's guidelines on automation.