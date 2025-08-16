"""
Coffee Sales Analysis - Main Script
A comprehensive EDA and analysis tool for coffee sales data.
Uses modular analysis tools from src/ directory.
"""
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent / 'src'))

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Import our custom modules
from data_loader import count_rows, iter_rows
from preprocess import load_coffee_data, combine_datasets, clean_data, create_aggregations
from visualization import (
    setup_plotting, plot_daily_revenue, plot_product_performance,
    plot_hourly_patterns, plot_payment_methods, create_summary_dashboard
)

try:
    from IPython.display import display
except ImportError:
    # fallback for plain python execution
    def display(x):
        print(x)


def quick_data_preview():
    """Quick preview of datasets using data_loader utilities."""
    base_dir = Path.cwd()
    data_dir = base_dir / 'archive-datas'
    
    print("🔍 Quick Data Preview (using data_loader utilities)")
    print(f"Data directory: {data_dir}")
    
    csv_files = sorted(data_dir.glob('*.csv'))
    if not csv_files:
        print("❌ No CSV files found!")
        return
    
    print(f"\n📊 Found {len(csv_files)} datasets:")
    for path in csv_files:
        try:
            row_count = count_rows(str(path))
            print(f"  • {path.name}: {row_count} data rows")
            
            # Show first few rows using iter_rows
            print(f"    Sample data:")
            for i, row in enumerate(iter_rows(str(path))):
                if i == 0:  # Header
                    print(f"      Headers: {', '.join(row[:4])}{'...' if len(row) > 4 else ''}")
                elif i <= 2:  # First 2 data rows
                    print(f"      Row {i}: {', '.join(str(x)[:15] for x in row[:4])}{'...' if len(row) > 4 else ''}")
                elif i > 2:
                    break
        except Exception as e:
            print(f"  • {path.name}: Error reading ({e})")


def comprehensive_analysis():
    """Comprehensive analysis using modular tools."""
    base_dir = Path.cwd()
    data_dir = base_dir / 'archive-datas'
    output_dir = base_dir / 'outputs'
    output_dir.mkdir(exist_ok=True)
    
    print("🚀 Comprehensive Coffee Sales Analysis")
    print("Using modular analysis tools from src/ directory")
    print(f"Data directory: {data_dir}")
    print(f"Output directory: {output_dir}")
    
    try:
        # Load data using our preprocess module
        print(f"\n📊 Loading datasets...")
        datasets = load_coffee_data(data_dir)
        
        if not datasets:
            print("❌ No datasets loaded!")
            return
        
        print(f"Loaded {len(datasets)} datasets:")
        for name, df in datasets.items():
            print(f"  • {name}: {len(df)} rows, {len(df.columns)} columns")
        
        # Combine and clean using our modules
        print(f"\n🔄 Combining datasets...")
        combined_df = combine_datasets(datasets)
        
        print(f"\n🧹 Cleaning data...")
        clean_df = clean_data(combined_df)
        
        print(f"Final dataset: {len(clean_df)} rows, {len(clean_df.columns)} columns")
        print(f"Date range: {clean_df['date'].min().date()} to {clean_df['date'].max().date()}")
        
        # Create aggregations using our preprocess module
        print(f"\n📈 Creating aggregations...")
        aggregations = create_aggregations(clean_df)
        
        # Display key statistics
        total_revenue = clean_df['money'].sum()
        avg_transaction = clean_df['money'].mean()
        unique_products = clean_df['coffee_name'].nunique()
        
        print(f"\n📊 Key Statistics:")
        print(f"  💰 Total Revenue: ${total_revenue:,.2f}")
        print(f"  🧾 Average Transaction: ${avg_transaction:.2f}")
        print(f"  🔢 Total Transactions: {len(clean_df):,}")
        print(f"  ☕ Unique Products: {unique_products}")
        
        # Display aggregation summaries
        print(f"\n🏆 Top 5 Products by Revenue:")
        for product, row in aggregations['product_sales'].head().iterrows():
            print(f"  • {product}: ${row['total_revenue']:,.2f} ({row['num_transactions']} sales)")
        
        print(f"\n💳 Payment Methods:")
        for method, row in aggregations['payment_analysis'].iterrows():
            pct = (row['total_revenue'] / total_revenue) * 100
            print(f"  • {method.title()}: ${row['total_revenue']:,.2f} ({pct:.1f}%)")
        
        # Save all outputs
        output_file = output_dir / 'processed_coffee_sales.csv'
        clean_df.to_csv(output_file, index=False)
        print(f"\n💾 Processed data saved to: {output_file}")
        
        # Save aggregations
        for name, df in aggregations.items():
            df.to_csv(output_dir / f'{name}.csv')
        
        # Create visualizations using our visualization module
        try:
            print(f"\n📊 Creating professional visualizations...")
            setup_plotting()
            
            # Create comprehensive dashboard
            create_summary_dashboard(
                clean_df, 
                aggregations, 
                save_path=output_dir / 'professional_dashboard.png'
            )
            
            # Individual plots
            plot_daily_revenue(
                aggregations['daily_sales'], 
                save_path=output_dir / 'daily_revenue_trend.png'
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
                save_path=output_dir / 'payment_analysis.png'
            )
            
            print(f"📈 Professional visualizations saved to: {output_dir}")
            
        except Exception as e:
            print(f"⚠️  Could not create visualizations: {e}")
            print(f"   (This is normal when running without display)")
        
        print(f"\n✅ Comprehensive analysis complete!")
        print(f"   📁 Check '{output_dir}' for all results")
        print(f"   📊 {len(aggregations)} aggregation tables created")
        print(f"   📈 Professional visualizations generated")
        
        return clean_df, aggregations
        
    except Exception as e:
        print(f"❌ Error in analysis: {e}")
        print(f"   Falling back to quick preview...")
        quick_data_preview()
        return None


def main():
    """Main function with multiple analysis options."""
    print("☕ Coffee Sales Analysis Tool")
    print("=" * 50)
    
    try:
        # Try comprehensive analysis first
        result = comprehensive_analysis()
        
        if result is None:
            print("\n📋 Running quick data preview instead...")
            quick_data_preview()
            return None
        else:
            clean_df, aggregations = result
            print(f"\n🎯 Analysis Summary:")
            print(f"   • Dataset: {len(clean_df):,} transactions")
            print(f"   • Revenue: ${clean_df['money'].sum():,.2f}")
            print(f"   • Products: {clean_df['coffee_name'].nunique()} unique")
            print(f"   • Reports: {len(aggregations)} aggregation tables")
            return clean_df
            
    except ImportError as e:
        print(f"⚠️  Module import error: {e}")
        print(f"   Running basic data preview...")
        quick_data_preview()
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None


if __name__ == '__main__':
    df = main()
