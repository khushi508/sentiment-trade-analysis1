# sentiment-trade-analysis1
 Sentiment Trader Analysis

This repository analyzes Bitcoin trading performance versus market sentiment using two datasets:

- `data/fear_greed_index.csv` — daily market sentiment values
- `data/historical_data.csv` — historical trade records with timestamps and PnL

The main script, `sentiment_trader_analysis.py`, merges these datasets, calculates performance metrics by sentiment category, creates visualizations, and generates quick written insights.

## What it does

- Cleans and standardizes sentiment and trade data
- Detects the correct date and PnL columns automatically
- Merges trades with daily sentiment values
- Computes average PnL, win rate, trade counts, and optional leverage/size summaries
- Generates charts:
  - average PnL by sentiment
  - win rate by sentiment
  - PnL distribution by sentiment
  - cumulative PnL timeline with sentiment background shading
- Prints auto-generated insights to help interpret the results

## Setup

1. Install required Python packages:

```bash
pip install pandas numpy matplotlib seaborn
```

2. Ensure the data files are placed in the `data/` folder:

```text
data/fear_greed_index.csv
data/historical_data.csv
```

## Run

Run the script from the workspace or in VS Code using the Python extension:

```bash
python sentiment_trader_analysis.py
```

## Output

- `sentiment_vs_performance.png`
- `cumulative_pnl_timeline.png`

These files are saved automatically when the script runs.

## Notes

The script is designed to work with common CSV export formats and should adapt to both millisecond epoch timestamps and standard datetime strings.

If you want, I can also add a `.gitignore` and a requirements file for this project.
