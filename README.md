# YouTube Data API v3: Video Data Extraction & Analysis

A Python portfolio project that retrieves public video metadata from a YouTube channel with the YouTube Data API v3, stores the results in CSV, and explores video performance with Pandas.

## What this project does

- Retrieves channel metadata and its uploads playlist.
- Paginates through the uploads playlist to collect video IDs.
- Fetches video metadata in batches of up to 50 IDs per `videos.list` request.
- Captures titles, descriptions, publish dates, ISO-8601 durations, views, likes, comments, and privacy status when returned by the API.
- Converts video durations into seconds.
- Exports the extracted records to CSV.
- Uses the saved dataset for exploratory data analysis (EDA).

## Repository contents

| File | Purpose |
|---|---|
| `youtube_data_scraping.py` | Reusable command-line extraction script |
| `youtube_data_scraping.ipynb` | Clean notebook for analysis of the saved CSV |
| `youtube_video_data.csv` | Dataset snapshot used in the notebook |
| `requirements.txt` | Python dependencies |
| `.env.example` | Example environment-variable name; contains no real key |

## Dataset snapshot

The supplied CSV contains **300 rows and 11 columns**.

Checks performed on this snapshot:
- 300 unique video IDs; 0 duplicate video IDs.
- All 300 rows have `public` as the recorded privacy status.
- `dislike_count` is empty for all 300 rows in this snapshot. It is intentionally not used in the analysis; the extraction script does not create a misleading zero-filled dislike field.
- The CSV is a point-in-time snapshot. Counts such as views, likes, and comments can change after collection.

## Setup

Use Python 3.10 or later (recommended).

```bash
git clone <your-repository-url>
cd youtube-data-api-v3-analysis
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## API key security

1. Create a new YouTube Data API v3 key in Google Cloud Console after revoking any key that was previously exposed.
2. Set the new key as an environment variable named `YOUTUBE_API_KEY`.
3. Never paste the key into the notebook, Python file, README, screenshots, or Git history.
4. Restrict the key in Google Cloud Console according to Google's API key security guidance.

**Windows PowerShell**
```powershell
$env:YOUTUBE_API_KEY="YOUR_NEW_KEY"
```

**macOS / Linux**
```bash
export YOUTUBE_API_KEY="YOUR_NEW_KEY"
```

## Run the extraction

The original assignment used this channel ID:

```bash
python youtube_data_scraping.py --channel-id UCtYLUTtgS3k1Fg4y5tAhLbw
```

Optional limit for a smaller test:

```bash
python youtube_data_scraping.py --channel-id UCtYLUTtgS3k1Fg4y5tAhLbw --limit 100
```

By default, the output is `youtube_video_data.csv` in the current directory. Use `--output path/to/file.csv` to choose another path.

## Run the analysis notebook

```bash
jupyter notebook youtube_data_scraping.ipynb
```

The notebook reads the included CSV and performs:
- data shape, data types, missing-value and duplicate checks;
- descriptive statistics;
- top and bottom videos by views;
- average and total views, likes, and comments;
- correlations between numeric engagement measures;
- duration analysis.

The notebook uses the included CSV and does not need an API key to run.

## Limitations and interpretation

- Only data returned by the YouTube API for the requested channel and accessible videos can be collected.
- Some statistics may be absent depending on video availability or API response; missing values are kept missing rather than replaced with zero.
- Correlation is descriptive and does not establish causation.
- The included CSV is a snapshot and should not be presented as live channel analytics.

## Technologies

Python · YouTube Data API v3 · Pandas · Jupyter Notebook · CSV · Exploratory Data Analysis
