"""
Data preprocessing utilities for coffee sales analysis.
"""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple


def load_coffee_data(data_dir: Path) -> Dict[str, pd.DataFrame]:
    """Load all CSV files from data directory and return as dict."""
    csv_files = sorted(data_dir.glob('*.csv'))
    datasets = {}
    
    for path in csv_files:
        df = pd.read_csv(path)
        # Standardize datetime columns
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        if 'datetime' in df.columns:
            df['datetime'] = pd.to_datetime(df['datetime'])
        
        datasets[path.stem] = df
    
    return datasets


def combine_datasets(datasets: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Combine multiple datasets into a single DataFrame."""
    combined = pd.concat(datasets.values(), ignore_index=True)
    
    # Ensure consistent columns
    required_cols = ['date', 'datetime', 'cash_type', 'money', 'coffee_name']
    missing_cols = set(required_cols) - set(combined.columns)
    
    if missing_cols:
        print(f"Warning: Missing columns: {missing_cols}")
    
    return combined


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the combined dataset."""
    df_clean = df.copy()
    
    # Remove duplicates
    initial_size = len(df_clean)
    df_clean = df_clean.drop_duplicates()
    print(f"Removed {initial_size - len(df_clean)} duplicate rows")
    
    # Handle missing values
    print(f"Missing values before cleaning:\n{df_clean.isnull().sum()}")
    
    # For card column, fill NaN with 'cash' if cash_type is 'cash'
    if 'card' in df_clean.columns:
        df_clean.loc[df_clean['cash_type'] == 'cash', 'card'] = 'N/A'
    
    # Extract date features
    df_clean['year'] = df_clean['datetime'].dt.year
    df_clean['month'] = df_clean['datetime'].dt.month
    df_clean['day'] = df_clean['datetime'].dt.day
    df_clean['hour'] = df_clean['datetime'].dt.hour
    df_clean['weekday'] = df_clean['datetime'].dt.dayofweek
    df_clean['weekday_name'] = df_clean['datetime'].dt.day_name()
    
    return df_clean


def create_aggregations(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Create various aggregations for analysis."""
    aggregations = {}
    
    # Daily sales summary
    daily_sales = df.groupby('date').agg({
        'money': ['sum', 'mean', 'count'],
        'coffee_name': 'nunique'
    }).round(2)
    daily_sales.columns = ['total_revenue', 'avg_price', 'num_transactions', 'unique_products']
    aggregations['daily_sales'] = daily_sales
    
    # Monthly sales summary
    monthly_sales = df.groupby(['year', 'month']).agg({
        'money': ['sum', 'mean', 'count']
    }).round(2)
    monthly_sales.columns = ['total_revenue', 'avg_price', 'num_transactions']
    aggregations['monthly_sales'] = monthly_sales
    
    # Product performance
    product_sales = df.groupby('coffee_name').agg({
        'money': ['sum', 'mean', 'count']
    }).round(2)
    product_sales.columns = ['total_revenue', 'avg_price', 'num_transactions']
    product_sales = product_sales.sort_values('total_revenue', ascending=False)
    aggregations['product_sales'] = product_sales
    
    # Payment type analysis
    payment_analysis = df.groupby('cash_type').agg({
        'money': ['sum', 'mean', 'count']
    }).round(2)
    payment_analysis.columns = ['total_revenue', 'avg_price', 'num_transactions']
    aggregations['payment_analysis'] = payment_analysis
    
    return aggregations
