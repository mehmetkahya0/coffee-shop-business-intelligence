"""
Coffee Shop Business Problems - Demo Solutions
Real-world business challenges solved with data analysis
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path


def run_business_analysis():
    """Coffee shop business problems analysis."""
    
    # Load data
    output_dir = Path('outputs')
    
    try:
        df = pd.read_csv(output_dir / 'processed_coffee_sales.csv')
        df['datetime'] = pd.to_datetime(df['datetime'])
        df['date'] = pd.to_datetime(df['date'])
        print(f"✅ Data loaded: {len(df)} transactions")
    except Exception as e:
        print(f"❌ Data could not be loaded: {e}")
        return
    
    print("\n" + "="*70)
    print("☕ COFFEE SHOP BUSINESS PROBLEMS & SOLUTIONS")
    print("="*70)
    
    # PROBLEM 1: STAFF SCHEDULING
    print("\n🕐 PROBLEM 1: STAFF SCHEDULING OPTIMIZATION")
    print("-" * 50)
    
    hourly_transactions = df.groupby('hour').size()
    peak_hour = hourly_transactions.idxmax()
    peak_count = hourly_transactions[peak_hour]
    
    # Staff requirements (1 staff = 15 transactions/hour)
    staff_needed = np.ceil(hourly_transactions / 15).apply(lambda x: max(1, x))
    total_staff_hours = staff_needed.sum()
    
    print(f"📊 Analysis Results:")
    print(f"   • Peak hour: {peak_hour}:00 ({peak_count} transactions)")
    print(f"   • Daily staff requirement: {total_staff_hours} person-hours")
    print(f"   • Busy hours: {hourly_transactions[hourly_transactions > 150].index.tolist()}")
    
    print(f"💡 Solution:")
    print(f"   • Extra staff during {peak_hour-1}:00-{peak_hour+2}:00")
    print(f"   • Morning shift: 2 people, Midday: 3 people, Evening: 2 people")
    
    # PROBLEM 2: INVENTORY MANAGEMENT
    print(f"\n📦 PROBLEM 2: INVENTORY OPTIMIZATION")
    print("-" * 50)
    
    product_sales = df.groupby('coffee_name').agg({
        'money': ['sum', 'count'],
        'date': 'nunique'
    })
    product_sales.columns = ['total_revenue', 'total_sales', 'days_sold']
    product_sales['daily_avg'] = product_sales['total_sales'] / product_sales['days_sold']
    
    # ABC analysis
    product_sales = product_sales.sort_values('total_revenue', ascending=False)
    product_sales['revenue_share'] = product_sales['total_revenue'].cumsum() / product_sales['total_revenue'].sum() * 100
    
    a_products = product_sales[product_sales['revenue_share'] <= 80]
    critical_products = a_products.head(5)
    
    print(f"📊 Analysis Results:")
    print(f"   • Critical products (Category A): {len(a_products)}")
    print(f"   • Top 3 products: {', '.join(critical_products.head(3).index)}")
    
    print(f"💡 Solution:")
    for product, row in critical_products.head(3).iterrows():
        daily_need = row['daily_avg']
        safety_stock = daily_need * 1.5
        print(f"   • {product}: {daily_need:.1f} units/day → {safety_stock:.0f} units recommended stock")
    
    # PROBLEM 3: REVENUE FORECASTING
    print(f"\n📈 PROBLEM 3: REVENUE FORECASTING")
    print("-" * 50)
    
    daily_revenue = df.groupby('date')['money'].sum()
    recent_30_days = daily_revenue.tail(30)
    avg_daily = recent_30_days.mean()
    monthly_forecast = avg_daily * 30
    
    # Calculate trend
    trend = recent_30_days.pct_change().mean() * 100
    
    print(f"📊 Analysis Results:")
    print(f"   • Last 30 days average: {avg_daily:,.2f} TL/day")
    print(f"   • Monthly forecast: {monthly_forecast:,.2f} TL")
    print(f"   • Trend: {'📈 Growth' if trend > 0 else '📉 Decline'} {abs(trend):.2f}%")
    
    print(f"💡 Solution:")
    if trend > 2:
        print(f"   • Positive trend: Add new products/services")
        print(f"   • Plan capacity expansion")
    elif trend < -2:
        print(f"   • Negative trend: Launch promotional campaigns")
        print(f"   • Conduct customer satisfaction survey")
    else:
        print(f"   • Stable situation: Maintain current quality")
    
    # PROBLEM 4: CUSTOMER BEHAVIOR
    print(f"\n👥 PROBLEM 4: CUSTOMER BEHAVIOR ANALYSIS")
    print("-" * 50)
    
    # Payment preferences
    payment_dist = df['cash_type'].value_counts(normalize=True) * 100
    
    # Time-based preferences
    morning_products = df[df['hour'] <= 11]['coffee_name'].value_counts().head(1)
    evening_products = df[df['hour'] >= 18]['coffee_name'].value_counts().head(1)
    
    # Spending segments
    df['spending_category'] = pd.cut(df['money'], bins=[0, 25, 35, float('inf')], labels=['Budget', 'Standard', 'Premium'])
    segment_dist = df['spending_category'].value_counts(normalize=True) * 100
    
    print(f"📊 Analysis Results:")
    print(f"   • Card usage: {payment_dist['card']:.1f}%")
    print(f"   • Morning favorite: {morning_products.index[0]}")
    print(f"   • Evening favorite: {evening_products.index[0]}")
    print(f"   • Premium customer ratio: {segment_dist['Premium']:.1f}%")
    
    print(f"💡 Solution:")
    print(f"   • Launch digital loyalty program")
    print(f"   • Feature {morning_products.index[0]} in morning menu")
    print(f"   • Special coffee varieties for premium customers")
    
    # PROBLEM 5: PRICING OPTIMIZATION
    print(f"\n💰 PROBLEM 5: PRICING OPTIMIZATION")
    print("-" * 50)
    
    price_analysis = df.groupby('coffee_name').agg({
        'money': ['mean', 'count', 'sum']
    })
    price_analysis.columns = ['avg_price', 'sales_count', 'total_revenue']
    
    # Price-sales relationship
    high_price_low_sales = price_analysis[
        (price_analysis['avg_price'] > price_analysis['avg_price'].median()) & 
        (price_analysis['sales_count'] < price_analysis['sales_count'].median())
    ].head(3)
    
    high_sales_low_price = price_analysis[
        (price_analysis['avg_price'] < price_analysis['avg_price'].median()) & 
        (price_analysis['sales_count'] > price_analysis['sales_count'].median())
    ].head(3)
    
    print(f"📊 Analysis Results:")
    print(f"   • Price reduction candidates: {len(high_price_low_sales)} products")
    print(f"   • Price increase candidates: {len(high_sales_low_price)} products")
    
    print(f"💡 Solution:")
    if len(high_price_low_sales) > 0:
        for product in high_price_low_sales.head(2).index:
            current = high_price_low_sales.loc[product, 'avg_price']
            suggested = current * 0.9
            print(f"   • {product}: {current:.2f} TL → {suggested:.2f} TL (10% discount)")
    
    if len(high_sales_low_price) > 0:
        for product in high_sales_low_price.head(2).index:
            current = high_sales_low_price.loc[product, 'avg_price']
            suggested = current * 1.1
            print(f"   • {product}: {current:.2f} TL → {suggested:.2f} TL (10% increase)")
    
    # EXECUTIVE SUMMARY
    print(f"\n" + "="*70)
    print("📋 EXECUTIVE SUMMARY REPORT")
    print("="*70)
    
    print(f"💼 IMMEDIATE ACTION ITEMS:")
    print(f"   1. Call extra staff at {peak_hour}:00")
    print(f"   2. Check {critical_products.index[0]} inventory")
    print(f"   3. Strengthen card payment system")
    print(f"   4. Highlight {morning_products.index[0]} in morning menu")
    print(f"   5. Plan monthly budget as {monthly_forecast:,.0f} TL")
    
    print(f"\n📊 CRITICAL METRICS:")
    print(f"   • Daily average revenue: {avg_daily:,.2f} TL")
    print(f"   • Most profitable product: {critical_products.index[0]}")
    print(f"   • Staff cost: ~{total_staff_hours * 50 * 30:,.0f} TL/month")
    print(f"   • Revenue trend: {'Positive' if trend > 0 else 'Negative'}")
    
    print(f"\n✅ Analysis completed! These recommendations can be implemented immediately.")
    
    return {
        'daily_revenue': avg_daily,
        'monthly_forecast': monthly_forecast,
        'peak_hour': peak_hour,
        'staff_hours': total_staff_hours,
        'top_product': critical_products.index[0],
        'trend': trend
    }


if __name__ == "__main__":
    print("☕ COFFEE SHOP BUSINESS PROBLEMS SOLUTION TOOL")
    print("="*55)
    print("Solving real business problems with real data...")
    print()
    
    results = run_business_analysis()
    
    if results:
        print(f"\n🎯 Using these analysis results, you can increase your coffee shop's")
        print(f"   profitability and optimize operations!")
