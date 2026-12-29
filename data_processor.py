from datetime import timedelta
import pandas as pd


def validate_data(raw):
    df = raw.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    if df.columns.duplicated().any():
        raise ValueError('Duplicate column names.')
    required = {'date', 'category', 'amount'}
    if not required.issubset(df.columns):
        raise ValueError(f'Missing columns: {sorted(required - set(df.columns))}')
    df['date'] = pd.to_datetime(df['date'], format='%Y-%m-%d', errors='coerce')
    df['category'] = df['category'].astype('string').str.strip()
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    invalid = (df['date'].isna() | df['category'].isna() | df['category'].eq('') |
               df['amount'].isna() | ~df['amount'].between(0, 1e15))
    if invalid.any():
        raise ValueError(f'Invalid date, category or amount in {int(invalid.sum())} row(s); correct source data before sending.')
    if df.empty:
        raise ValueError('Dataset is empty.')
    return df[['date', 'category', 'amount']]


def period_bounds(period, today):
    # Completed calendar periods, with exclusive end date.
    if period == 'daily':
        end = today
        start = end - timedelta(days=1)
    elif period == 'weekly':
        end = today - timedelta(days=today.weekday())
        start = end - timedelta(days=7)
    elif period == 'monthly':
        end = today.replace(day=1)
        start = (end - timedelta(days=1)).replace(day=1)
    else:
        raise ValueError('Period must be daily, weekly or monthly.')
    return start, end


def analyze(df, period, today):
    start, end = period_bounds(period, today)
    selected = df.loc[(df['date'].dt.date >= start) & (df['date'].dt.date < end)].copy()
    if selected.empty:
        raise ValueError(f'No records for {start} to {end - timedelta(days=1)}; report not sent.')
    total = float(selected['amount'].sum())
    categories = selected.groupby('category', as_index=False)['amount'].sum().sort_values('amount', ascending=False)
    categories['share'] = categories['amount'] / total * 100 if total else 0.0
    top = categories.iloc[0]
    insight = (f"{top['category']} leads with {top['share']:.1f}% of the total."
               if total else 'All recorded amounts are zero.')
    return dict(start=start, end=end, total=total, average=float(selected['amount'].mean()),
                count=len(selected), categories=categories, records=selected, insight=insight)
