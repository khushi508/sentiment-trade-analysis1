# %% [markdown]
# # Bitcoin Market Sentiment vs Trader Performance
# Run each cell below in VS Code using the "Run Cell" button (needs the
# Python extension — you already have this set up).
#
# BEFORE RUNNING: put your two files inside a `data/` folder next to this
# script, named exactly:
#   data/fear_greed_index.csv
#   data/historical_data.csv

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
pd.set_option("display.max_columns", None)

# %% [markdown]
# ## 1. Load the data

# %%
sentiment = pd.read_csv("data/fear_greed_index.csv")
trades = pd.read_csv("data/historical_data.csv")

print("Sentiment shape:", sentiment.shape)
print(sentiment.head())
print("\nTrades shape:", trades.shape)
print(trades.head())

# %% [markdown]
# ## 2. Clean & standardize
# Column names differ slightly between exports, so this cell auto-detects
# the date and PnL columns instead of assuming exact names.

# %%
# --- Sentiment file ---
sentiment.columns = [c.strip() for c in sentiment.columns]
date_col_sent = [c for c in sentiment.columns if "date" in c.lower()][0]
class_col = [c for c in sentiment.columns if "class" in c.lower()][0]

sentiment[date_col_sent] = pd.to_datetime(sentiment[date_col_sent])
sentiment = sentiment.rename(columns={date_col_sent: "date", class_col: "sentiment"})
sentiment["date"] = sentiment["date"].dt.date

# --- Trades file ---
trades.columns = [c.strip() for c in trades.columns]
time_col = [c for c in trades.columns if c.lower() in ("time", "timestamp") or "time" in c.lower()][0]

# Hyperliquid timestamps are usually milliseconds since epoch; fall back to
# normal datetime parsing if that fails.
try:
    trades["date"] = pd.to_datetime(trades[time_col], unit="ms").dt.date
except (ValueError, TypeError):
    trades["date"] = pd.to_datetime(
        trades[time_col], dayfirst=True, infer_datetime_format=True
    ).dt.date

pnl_col = [c for c in trades.columns if "pnl" in c.lower()][0]
trades = trades.rename(columns={pnl_col: "closedPnL"})
trades["closedPnL"] = pd.to_numeric(trades["closedPnL"], errors="coerce")

leverage_col = next((c for c in trades.columns if "leverage" in c.lower()), None)
size_col = next((c for c in trades.columns if c.lower() == "size"), None)

print("Detected date column (trades):", time_col)
print("Detected PnL column:", pnl_col)
print("Detected leverage column:", leverage_col)

# %% [markdown]
# ## 3. Merge trades with the sentiment on that date

# %%
merged = trades.merge(sentiment[["date", "sentiment"]], on="date", how="left")
print("Rows with no matching sentiment:", merged["sentiment"].isna().sum())
merged = merged.dropna(subset=["sentiment"])
merged.head()

# %% [markdown]
# ## 4. Overall performance by sentiment

# %%
merged["win"] = merged["closedPnL"] > 0

summary = merged.groupby("sentiment").agg(
    total_trades=("closedPnL", "count"),
    total_pnl=("closedPnL", "sum"),
    avg_pnl=("closedPnL", "mean"),
    win_rate=("win", "mean"),
).round(3)

if leverage_col:
    summary["avg_leverage"] = merged.groupby("sentiment")[leverage_col].mean().round(2)
if size_col:
    summary["avg_size"] = merged.groupby("sentiment")[size_col].mean().round(2)

summary["win_rate"] = (summary["win_rate"] * 100).round(1)
print(summary)

# %% [markdown]
# ## 5. Visualizations

# %%
fig, axes = plt.subplots(2, 2, figsize=(13, 9))

# Avg PnL by sentiment
summary["avg_pnl"].sort_values().plot(kind="barh", ax=axes[0, 0], color="teal")
axes[0, 0].set_title("Average PnL per Trade by Sentiment")
axes[0, 0].set_xlabel("Avg Closed PnL")

# Win rate by sentiment
summary["win_rate"].sort_values().plot(kind="barh", ax=axes[0, 1], color="coral")
axes[0, 1].set_title("Win Rate (%) by Sentiment")
axes[0, 1].set_xlabel("Win Rate %")

# PnL distribution (boxplot, capped for readability)
capped = merged.copy()
lo, hi = capped["closedPnL"].quantile([0.02, 0.98])
capped["closedPnL"] = capped["closedPnL"].clip(lo, hi)
sns.boxplot(data=capped, x="sentiment", y="closedPnL", ax=axes[1, 0])
axes[1, 0].set_title("PnL Distribution by Sentiment (outliers capped)")
axes[1, 0].tick_params(axis="x", rotation=30)

# Trade volume by sentiment
summary["total_trades"].sort_values().plot(kind="barh", ax=axes[1, 1], color="slateblue")
axes[1, 1].set_title("Number of Trades by Sentiment")

plt.tight_layout()
plt.savefig("sentiment_vs_performance.png", dpi=150)
plt.show()

# %% [markdown]
# ## 6. Daily cumulative PnL vs sentiment over time

# %%
daily = merged.groupby("date").agg(
    daily_pnl=("closedPnL", "sum"),
    sentiment=("sentiment", "first"),
).reset_index()
daily["cum_pnl"] = daily["daily_pnl"].cumsum()

fig, ax1 = plt.subplots(figsize=(13, 5))
ax1.plot(daily["date"], daily["cum_pnl"], color="black", linewidth=1.5)
ax1.set_ylabel("Cumulative PnL")
ax1.set_xlabel("Date")
ax1.set_title("Cumulative PnL Over Time (line) with Sentiment (background)")

# Shade background by sentiment (Fear = red tint, Greed = green tint)
colors = {"Fear": "#ffcccc", "Extreme Fear": "#ff9999",
          "Greed": "#ccffcc", "Extreme Greed": "#99ff99", "Neutral": "#eeeeee"}
for i in range(len(daily) - 1):
    c = colors.get(daily["sentiment"].iloc[i], "#ffffff")
    ax1.axvspan(daily["date"].iloc[i], daily["date"].iloc[i + 1], color=c, alpha=0.4)

plt.tight_layout()
plt.savefig("cumulative_pnl_timeline.png", dpi=150)
plt.show()

# %% [markdown]
# ## 7. Auto-generated written insights
# This prints out plain-English takeaways based on your actual numbers —
# copy these into your report/slide deck.

# %%
best_sentiment = summary["avg_pnl"].idxmax()
worst_sentiment = summary["avg_pnl"].idxmin()
highest_winrate = summary["win_rate"].idxmax()

print("KEY INSIGHTS")
print("=" * 50)
print(f"1. Traders were most profitable per trade during '{best_sentiment}' "
      f"periods (avg PnL: {summary.loc[best_sentiment, 'avg_pnl']}).")
print(f"2. Traders performed worst during '{worst_sentiment}' periods "
      f"(avg PnL: {summary.loc[worst_sentiment, 'avg_pnl']}).")
print(f"3. Highest win rate was during '{highest_winrate}' "
      f"({summary.loc[highest_winrate, 'win_rate']}%).")
if leverage_col:
    lev_corr_sentiment = summary["avg_leverage"].idxmax()
    print(f"4. Leverage usage was highest during '{lev_corr_sentiment}' "
          f"periods — worth checking if that adds risk without better returns.")
print("\nFull summary table:")
print(summary)
