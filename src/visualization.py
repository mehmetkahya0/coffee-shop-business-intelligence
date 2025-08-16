"""
Visualization utilities for coffee sales analysis.
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from typing import Dict


def setup_plotting():
    """Set up plotting style."""
    plt.style.use('seaborn-v0_8')
    sns.set_palette("husl")
    plt.rcParams['figure.figsize'] = (12, 8)


def plot_daily_revenue(daily_sales: pd.DataFrame, save_path: str = None):
    """Plot daily revenue over time."""
    fig, ax = plt.subplots(figsize=(15, 6))
    daily_sales['total_revenue'].plot(ax=ax, linewidth=2)
    ax.set_title('Daily Revenue Over Time', fontsize=16, fontweight='bold')
    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Revenue', fontsize=12)
    ax.grid(True, alpha=0.3)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def plot_product_performance(product_sales: pd.DataFrame, top_n: int = 10, save_path: str = None):
    """Plot top performing products."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Top products by revenue
    top_products = product_sales.head(top_n)
    top_products['total_revenue'].plot(kind='bar', ax=ax1, color='skyblue')
    ax1.set_title(f'Top {top_n} Products by Revenue', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Product', fontsize=12)
    ax1.set_ylabel('Total Revenue', fontsize=12)
    ax1.tick_params(axis='x', rotation=45)
    
    # Average price comparison
    top_products['avg_price'].plot(kind='bar', ax=ax2, color='red')
    ax2.set_title(f'Average Price - Top {top_n} Products', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Product', fontsize=12)
    ax2.set_ylabel('Average Price', fontsize=12)
    ax2.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def plot_hourly_patterns(df: pd.DataFrame, save_path: str = None):
    """Plot sales patterns by hour of day."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Sales by hour
    hourly_sales = df.groupby('hour')['money'].sum()
    hourly_sales.plot(kind='bar', ax=ax1, color='green', alpha=0.7)
    ax1.set_title('Revenue by Hour of Day', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Hour', fontsize=12)
    ax1.set_ylabel('Total Revenue', fontsize=12)
    
    # Transaction count by hour
    hourly_count = df.groupby('hour').size()
    hourly_count.plot(kind='bar', ax=ax2, color='orange', alpha=0.7)
    ax2.set_title('Transaction Count by Hour', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Hour', fontsize=12)
    ax2.set_ylabel('Number of Transactions', fontsize=12)
    
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def plot_payment_methods(payment_analysis: pd.DataFrame, save_path: str = None):
    """Plot payment method analysis."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Revenue by payment method
    payment_analysis['total_revenue'].plot(kind='pie', ax=ax1, autopct='%1.1f%%')
    ax1.set_title('Revenue Share by Payment Method', fontsize=14, fontweight='bold')
    ax1.set_ylabel('')
    
    # Transaction count by payment method
    payment_analysis['num_transactions'].plot(kind='pie', ax=ax2, autopct='%1.1f%%')
    ax2.set_title('Transaction Share by Payment Method', fontsize=14, fontweight='bold')
    ax2.set_ylabel('')
    
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()


def create_summary_dashboard(df: pd.DataFrame, aggregations: Dict, save_path: str = None):
    """Create a comprehensive summary dashboard."""
    setup_plotting()
    
    fig = plt.figure(figsize=(20, 12))
    
    # Overall stats
    total_revenue = df['money'].sum()
    avg_transaction = df['money'].mean()
    total_transactions = len(df)
    unique_products = df['coffee_name'].nunique()
    
    fig.suptitle(f'Coffee Sales Analytics Dashboard\n'
                f'Total Revenue: ${total_revenue:,.2f} | '
                f'Avg Transaction: ${avg_transaction:.2f} | '
                f'Total Transactions: {total_transactions:,} | '
                f'Unique Products: {unique_products}',
                fontsize=16, fontweight='bold')
    
    # Daily revenue trend
    ax1 = plt.subplot(2, 3, 1)
    aggregations['daily_sales']['total_revenue'].plot(ax=ax1, linewidth=2)
    ax1.set_title('Daily Revenue Trend')
    ax1.grid(True, alpha=0.3)
    
    # Top products
    ax2 = plt.subplot(2, 3, 2)
    top_5_products = aggregations['product_sales'].head(5)['total_revenue']
    top_5_products.plot(kind='bar', ax=ax2)
    ax2.set_title('Top 5 Products by Revenue')
    ax2.tick_params(axis='x', rotation=45)
    
    # Payment methods
    ax3 = plt.subplot(2, 3, 3)
    aggregations['payment_analysis']['total_revenue'].plot(kind='pie', ax=ax3, autopct='%1.1f%%')
    ax3.set_title('Revenue by Payment Method')
    ax3.set_ylabel('')
    
    # Hourly patterns
    ax4 = plt.subplot(2, 3, 4)
    hourly_revenue = df.groupby('hour')['money'].sum()
    hourly_revenue.plot(kind='bar', ax=ax4)
    ax4.set_title('Revenue by Hour')
    
    # Weekly patterns
    ax5 = plt.subplot(2, 3, 5)
    weekly_revenue = df.groupby('weekday_name')['money'].sum()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    weekly_revenue = weekly_revenue.reindex(day_order)
    weekly_revenue.plot(kind='bar', ax=ax5)
    ax5.set_title('Revenue by Day of Week')
    ax5.tick_params(axis='x', rotation=45)
    
    # Price distribution
    ax6 = plt.subplot(2, 3, 6)
    df['money'].hist(bins=20, ax=ax6, alpha=0.7)
    ax6.set_title('Price Distribution')
    ax6.set_xlabel('Price')
    ax6.set_ylabel('Frequency')
    
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.show()
