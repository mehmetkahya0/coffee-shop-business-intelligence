"""
Comprehensive Coffee Sales Analysis Script
Run this script to perform complete analysis of coffee sales data.
"""
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent / 'src'))

from preprocess import load_coffee_data, combine_datasets, clean_data, create_aggregations
from visualization import (
    setup_plotting, plot_daily_revenue, plot_product_performance, 
    plot_hourly_patterns, plot_payment_methods, create_summary_dashboard
)


def main():
    """Run complete coffee sales analysis."""
    print("🔍 Starting Coffee Sales Analysis...")
    
    # Setup
    data_dir = Path(__file__).parent / 'archive-datas'
    output_dir = Path(__file__).parent / 'outputs'
    output_dir.mkdir(exist_ok=True)
    
    # Load data
    print("\n📊 Loading datasets...")
    datasets = load_coffee_data(data_dir)
    print(f"Found {len(datasets)} datasets:")
    for name, df in datasets.items():
        print(f"  - {name}: {len(df)} rows")
    
    # Combine and clean
    print("\n🧹 Combining and cleaning data...")
    combined_df = combine_datasets(datasets)
    clean_df = clean_data(combined_df)
    
    print(f"Final dataset: {len(clean_df)} rows, {len(clean_df.columns)} columns")
    print(f"Date range: {clean_df['date'].min()} to {clean_df['date'].max()}")
    print(f"Total revenue: ${clean_df['money'].sum():,.2f}")
    
    # Create aggregations
    print("\n📈 Creating aggregations...")
    aggregations = create_aggregations(clean_df)
    
    # Basic stats
    print("\n📋 Key Statistics:")
    print(f"  • Total Revenue: ${clean_df['money'].sum():,.2f}")
    print(f"  • Average Transaction: ${clean_df['money'].mean():.2f}")
    print(f"  • Total Transactions: {len(clean_df):,}")
    print(f"  • Unique Products: {clean_df['coffee_name'].nunique()}")
    print(f"  • Date Range: {(clean_df['date'].max() - clean_df['date'].min()).days} days")
    
    # Top products
    print("\n🏆 Top 5 Products by Revenue:")
    top_products = aggregations['product_sales'].head()
    for product, row in top_products.iterrows():
        print(f"  • {product}: ${row['total_revenue']:,.2f} ({row['num_transactions']} sales)")
    
    # Payment method breakdown
    print("\n💳 Payment Method Analysis:")
    for method, row in aggregations['payment_analysis'].iterrows():
        pct = (row['total_revenue'] / clean_df['money'].sum()) * 100
        print(f"  • {method.title()}: ${row['total_revenue']:,.2f} ({pct:.1f}%)")
    
    # Create visualizations
    print("\n📊 Creating visualizations...")
    setup_plotting()
    
    try:
        # Summary dashboard
        create_summary_dashboard(
            clean_df, 
            aggregations, 
            save_path=output_dir / 'summary_dashboard.png'
        )
        
        # Individual plots
        plot_daily_revenue(
            aggregations['daily_sales'], 
            save_path=output_dir / 'daily_revenue.png'
        )
        
        plot_product_performance(
            aggregations['product_sales'], 
            save_path=output_dir / 'product_performance.png'
        )
        
        plot_hourly_patterns(
            clean_df, 
            save_path=output_dir / 'hourly_patterns.png'
        )
        
        plot_payment_methods(
            aggregations['payment_analysis'], 
            save_path=output_dir / 'payment_methods.png'
        )
        
        print(f"📁 All visualizations saved to: {output_dir}")
        
    except Exception as e:
        print(f"⚠️  Warning: Could not create plots (display issue): {e}")
        print("   This is normal when running without a display. Plots would work in Jupyter.")
    
    # Save processed data
    print("\n💾 Saving processed data...")
    clean_df.to_csv(output_dir / 'cleaned_coffee_sales.csv', index=False)
    
    # Save aggregations
    for name, df in aggregations.items():
        df.to_csv(output_dir / f'{name}.csv')
    
    print(f"\n✅ Analysis complete! Check the '{output_dir}' folder for results.")
    
    return clean_df, aggregations


if __name__ == '__main__':
    df, agg = main()
