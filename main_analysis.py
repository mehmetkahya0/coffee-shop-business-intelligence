"""
Coffee Sales Analysis - Main Script
A comprehensive EDA and analysis tool for coffee sales data.
"""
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


def setup_analysis():
    """Setup for analysis."""
    sns.set_style('whitegrid')
    plt.rcParams['figure.figsize'] = (12, 6)
    

def load_and_analyze():
    """Load and perform comprehensive analysis."""
    # Find data directory
    base_dir = Path.cwd()
    data_dir = base_dir / 'archive-datas'
    output_dir = base_dir / 'outputs'
    output_dir.mkdir(exist_ok=True)
    
    print(f"🔍 Coffee Sales Analysis")
    print(f"Data directory: {data_dir}")
    print(f"Output directory: {output_dir}")
    
    # Load all CSV files
    csv_files = sorted(data_dir.glob('*.csv'))
    if not csv_files:
        print("❌ No CSV files found!")
        return
    
    print(f"\n📊 Found {len(csv_files)} datasets:")
    datasets = {}
    
    for path in csv_files:
        df = pd.read_csv(path)
        # Convert datetime columns
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        if 'datetime' in df.columns:
            df['datetime'] = pd.to_datetime(df['datetime'])
        
        datasets[path.stem] = df
        print(f"  • {path.name}: {len(df)} rows, {len(df.columns)} columns")
    
    # Combine datasets
    print(f"\n🔄 Combining datasets...")
    combined_df = pd.concat(datasets.values(), ignore_index=True)
    
    # Basic cleaning
    initial_size = len(combined_df)
    combined_df = combined_df.drop_duplicates()
    print(f"Removed {initial_size - len(combined_df)} duplicates")
    
    # Handle missing values
    if 'card' in combined_df.columns:
        combined_df.loc[combined_df['cash_type'] == 'cash', 'card'] = 'N/A'
    
    # Add time features
    combined_df['year'] = combined_df['datetime'].dt.year
    combined_df['month'] = combined_df['datetime'].dt.month
    combined_df['hour'] = combined_df['datetime'].dt.hour
    combined_df['weekday'] = combined_df['datetime'].dt.day_name()
    
    print(f"\n📈 Final dataset: {len(combined_df)} rows")
    print(f"Date range: {combined_df['date'].min().date()} to {combined_df['date'].max().date()}")
    
    # Key statistics
    total_revenue = combined_df['money'].sum()
    avg_transaction = combined_df['money'].mean()
    unique_products = combined_df['coffee_name'].nunique()
    
    print(f"\n📊 Key Statistics:")
    print(f"  💰 Total Revenue: ${total_revenue:,.2f}")
    print(f"  🧾 Average Transaction: ${avg_transaction:.2f}")
    print(f"  🔢 Total Transactions: {len(combined_df):,}")
    print(f"  ☕ Unique Products: {unique_products}")
    
    # Product analysis
    print(f"\n🏆 Top 5 Products by Revenue:")
    product_revenue = combined_df.groupby('coffee_name')['money'].agg(['sum', 'count', 'mean']).round(2)
    product_revenue.columns = ['total_revenue', 'transactions', 'avg_price']
    top_products = product_revenue.sort_values('total_revenue', ascending=False).head()
    
    for product, row in top_products.iterrows():
        print(f"  • {product}: ${row['total_revenue']:,.2f} ({row['transactions']} sales, avg ${row['avg_price']:.2f})")
    
    # Payment method analysis
    print(f"\n💳 Payment Methods:")
    payment_analysis = combined_df.groupby('cash_type')['money'].agg(['sum', 'count']).round(2)
    payment_analysis.columns = ['total_revenue', 'transactions']
    
    for method, row in payment_analysis.iterrows():
        pct = (row['total_revenue'] / total_revenue) * 100
        print(f"  • {method.title()}: ${row['total_revenue']:,.2f} ({pct:.1f}%) - {row['transactions']} transactions")
    
    # Time analysis
    print(f"\n⏰ Peak Hours:")
    hourly_revenue = combined_df.groupby('hour')['money'].sum().sort_values(ascending=False)
    for hour, revenue in hourly_revenue.head(3).items():
        print(f"  • {hour:02d}:00 - ${revenue:,.2f}")
    
    print(f"\n📅 Best Days:")
    daily_revenue = combined_df.groupby('weekday')['money'].sum().sort_values(ascending=False)
    for day, revenue in daily_revenue.head(3).items():
        print(f"  • {day}: ${revenue:,.2f}")
    
    # Save processed data
    output_file = output_dir / 'processed_coffee_sales.csv'
    combined_df.to_csv(output_file, index=False)
    print(f"\n💾 Processed data saved to: {output_file}")
    
    # Save summary reports
    top_products.to_csv(output_dir / 'top_products.csv')
    payment_analysis.to_csv(output_dir / 'payment_analysis.csv')
    hourly_revenue.to_csv(output_dir / 'hourly_revenue.csv')
    daily_revenue.to_csv(output_dir / 'daily_revenue.csv')
    
    # Basic visualizations (if display available)
    try:
        print(f"\n📊 Creating basic visualizations...")
        
        # Daily revenue trend
        daily_sales = combined_df.groupby('date')['money'].sum()
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Coffee Sales Analysis Dashboard', fontsize=16, fontweight='bold')
        
        # Daily revenue
        daily_sales.plot(ax=ax1, linewidth=2, color='blue')
        ax1.set_title('Daily Revenue Trend')
        ax1.grid(True, alpha=0.3)
        
        # Top products
        top_products['total_revenue'].head().plot(kind='bar', ax=ax2, color='green')
        ax2.set_title('Top 5 Products by Revenue')
        ax2.tick_params(axis='x', rotation=45)
        
        # Hourly patterns
        hourly_revenue.plot(kind='bar', ax=ax3, color='orange')
        ax3.set_title('Revenue by Hour')
        
        # Payment methods
        payment_analysis['total_revenue'].plot(kind='pie', ax=ax4, autopct='%1.1f%%')
        ax4.set_title('Revenue by Payment Method')
        
        plt.tight_layout()
        viz_file = output_dir / 'coffee_sales_dashboard.png'
        plt.savefig(viz_file, dpi=300, bbox_inches='tight')
        print(f"📈 Dashboard saved to: {viz_file}")
        
        # Show plot if in interactive environment
        plt.show()
        
    except Exception as e:
        print(f"⚠️  Could not create visualizations: {e}")
        print(f"   (This is normal when running without display)")
    
    print(f"\n✅ Analysis complete! Check the 'outputs' folder for all results.")
    return combined_df


def main():
    """Main function."""
    setup_analysis()
    return load_and_analyze()


if __name__ == '__main__':
    df = main()
