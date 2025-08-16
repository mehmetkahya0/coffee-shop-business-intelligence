# EDA setup: load libraries and helper functions
import os
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

try:
    from IPython.display import display
except ImportError:
    # fallback for plain python execution
    def display(x):
        print(x)

sns.set(style='whitegrid', rc={'figure.figsize':(10,5)})

BASE = Path.cwd().parent / 'archive-datas' if Path.cwd().name == 'notebooks' else Path.cwd() / 'archive-datas'
print('archive-datas directory:', BASE)

csv_files = sorted([p for p in BASE.glob('*.csv')])
print('\nFound CSVs:', [p.name for p in csv_files])


def load_and_preview(path: Path):
    print('\n' + '='*80)
    print('File:', path.name)
    df = pd.read_csv(path, low_memory=False)
    display(df.head())
    print('Shape:', df.shape)
    print('\nData types:')
    display(df.dtypes)
    print('\nMissing values (top 20):')
    display(df.isna().sum().sort_values(ascending=False).head(20))

    # try to detect a datetime column
    datetime_cols = [c for c in df.columns if 'date' in c.lower() or 'time' in c.lower()]
    for c in datetime_cols:
        try:
            df[c] = pd.to_datetime(df[c], errors='coerce')
        except Exception:
            pass
    if not datetime_cols:
        # fallback: try to find any column parseable as date
        for c in df.columns:
            if df[c].dtype == object:
                parsed = pd.to_datetime(df[c], errors='coerce')
                if parsed.notna().sum() > 0.5 * len(df):
                    df[c] = parsed
                    datetime_cols.append(c)
                    break

    print('\nDetected datetime columns:', datetime_cols)

    # quick numeric summary
    num_cols = df.select_dtypes(include=['number']).columns.tolist()
    print('\nNumeric columns:', num_cols)
    if num_cols:
        display(df[num_cols].describe().T)

    # basic plots
    if datetime_cols:
        dt = datetime_cols[0]
        # ensure datetime index
        df = df.set_index(pd.DatetimeIndex(df[dt]))
        # pick a numeric col for timeseries
        if num_cols:
            col = num_cols[0]
            ts = df[col].resample('D').sum()
            fig, ax = plt.subplots()
            ts.plot(ax=ax)
            ax.set_title(f'Daily sum of {col} from {path.name}')
            ax.set_xlabel('Date')
            ax.set_ylabel(col)
            plt.show()
    else:
        print('No datetime column detected; skipping time-series plots')

    # histograms for up to 4 numeric cols
    if num_cols:
        display(df[num_cols].hist(bins=30, figsize=(10, 3 * len(num_cols))))

    return df

# load each file
frames = {}
for p in csv_files:
    try:
        frames[p.name] = load_and_preview(p)
    except Exception as e:
        print('Failed to load', p.name, 'error:', e)

print('\nFinished EDA preview. Save interesting slices to `data/` or continue cleaning.')
