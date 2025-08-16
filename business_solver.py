"""
Coffee Shop Business Problem Solver
Real-world business challenges solved with data analysis

This module uses data analysis to solve real coffee shop business problems.
Practical solutions for coffee shop operations and optimization.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime, timedelta
import sys

# Add src to path for imports
sys.path.append(str(Path(__file__).parent / 'src'))
from preprocess import load_coffee_data, clean_data


class CoffeeShopBusinessSolver:
    """Coffee shop business problem solver class."""
    
    def __init__(self, data_dir='archive-datas', output_dir='outputs'):
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load and clean data."""
        try:
            datasets = load_coffee_data(self.data_dir)
            combined = pd.concat(datasets.values(), ignore_index=True)
            self.df = clean_data(combined)
            print(f"✅ Data loaded: {len(self.df)} transactions")
        except Exception as e:
            print(f"❌ Data loading error: {e}")
    
    def problem_1_staff_scheduling(self):
        """
        PROBLEM 1: STAFF SCHEDULING OPTIMIZATION
        Problem: How many staff members should work at different hours?
        Solution: Calculate staff requirements based on hourly sales volume
        """
        print("\n" + "="*60)
        print("🕐 PROBLEM 1: STAFF SCHEDULING OPTIMIZATION")
        print("="*60)
        
        # Hourly transaction count and revenue analysis
        hourly_analysis = self.df.groupby('hour').agg({
            'money': ['sum', 'count', 'mean'],
            'coffee_name': 'nunique'
        }).round(2)
        
        hourly_analysis.columns = ['total_revenue', 'transaction_count', 'avg_transaction', 'unique_products']
        hourly_analysis['revenue_per_hour'] = hourly_analysis['total_revenue']
        hourly_analysis['transactions_per_hour'] = hourly_analysis['transaction_count']
        
        # Calculate staff requirements (1 staff = 15 transactions/hour maximum)
        hourly_analysis['required_staff'] = np.ceil(hourly_analysis['transaction_count'] / 15)
        hourly_analysis['required_staff'] = hourly_analysis['required_staff'].apply(lambda x: max(1, x))  # Minimum 1 staff
        
        # Intensity category
        hourly_analysis['intensity'] = pd.cut(
            hourly_analysis['transaction_count'], 
            bins=[0, 50, 150, 300, float('inf')], 
            labels=['Low', 'Medium', 'High', 'Very High']
        )
        
        print("📊 HOURLY STAFF REQUIREMENT ANALYSIS:")
        print(hourly_analysis[['transaction_count', 'total_revenue', 'required_staff', 'intensity']].sort_values('hour'))
        
        # Shift recommendations
        peak_hours = hourly_analysis[hourly_analysis['required_staff'] >= 3].index.tolist()
        medium_hours = hourly_analysis[hourly_analysis['required_staff'] == 2].index.tolist()
        low_hours = hourly_analysis[hourly_analysis['required_staff'] == 1].index.tolist()
        
        print(f"\n🚨 PEAK HOURS ({len(peak_hours)} hours): {peak_hours}")
        print(f"⚠️  MEDIUM INTENSITY ({len(medium_hours)} hours): {medium_hours}")
        print(f"✅ LOW INTENSITY ({len(low_hours)} hours): {low_hours}")
        
        # Shift plan recommendation
        print(f"\n📋 RECOMMENDED SHIFT PLAN:")
        print(f"   🌅 Morning Shift (06:00-14:00): 1-2 staff")
        print(f"   ☀️  Day Shift (10:00-18:00): 2-3 staff")
        print(f"   🌆 Evening Shift (16:00-23:00): 1-2 staff")
        
        # Cost analysis
        total_staff_hours = hourly_analysis['required_staff'].sum()
        monthly_cost = total_staff_hours * 30 * 50  # 50 TL/hour assumption
        
        print(f"\n💰 COST ANALYSIS:")
        print(f"   📈 Daily person-hour requirement: {total_staff_hours}")
        print(f"   💸 Estimated monthly personnel cost: {monthly_cost:,.0f} TL")
        print(f"   📊 Personnel cost/revenue ratio: {(monthly_cost / (self.df['money'].sum() * 30 / len(self.df['date'].unique())) * 100):.1f}%")
        
        # Create charts
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Saatlik işlem sayısı
        hourly_analysis['transaction_count'].plot(kind='bar', ax=ax1, color='skyblue')
        ax1.set_title('Saatlik İşlem Sayısı')
        ax1.set_xlabel('Saat')
        ax1.set_ylabel('İşlem Sayısı')
        
        # Personel ihtiyacı
        hourly_analysis['required_staff'].plot(kind='bar', ax=ax2, color='orange')
        ax2.set_title('Saatlik Personel İhtiyacı')
        ax2.set_xlabel('Saat')
        ax2.set_ylabel('Personel Sayısı')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'staff_scheduling_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Sonuçları kaydet
        hourly_analysis.to_csv(self.output_dir / 'staff_scheduling_plan.csv')
        return hourly_analysis
    
    def problem_2_inventory_optimization(self):
        """
        PROBLEM 2: STOK OPTİMİZASYONU
        Problem: Hangi ürünlerden ne kadar stok bulundurmalı?
        Çözüm: Satış hızına göre stok seviyesi hesapla
        """
        print("\n" + "="*60)
        print("📦 PROBLEM 2: STOK OPTİMİZASYONU")
        print("="*60)
        
        # Ürün satış analizi
        product_analysis = self.df.groupby('coffee_name').agg({
            'money': ['sum', 'count', 'mean'],
            'date': ['nunique']
        }).round(2)
        
        product_analysis.columns = ['total_revenue', 'total_sales', 'avg_price', 'days_sold']
        product_analysis['daily_avg_sales'] = (product_analysis['total_sales'] / product_analysis['days_sold']).round(2)
        product_analysis['revenue_share'] = (product_analysis['total_revenue'] / product_analysis['total_revenue'].sum() * 100).round(1)
        
        # ABC analizi (Pareto prensibi)
        product_analysis = product_analysis.sort_values('total_revenue', ascending=False)
        product_analysis['cumulative_revenue_share'] = product_analysis['revenue_share'].cumsum()
        
        def categorize_abc(cumulative_share):
            if cumulative_share <= 80:
                return 'A (Kritik)'
            elif cumulative_share <= 95:
                return 'B (Önemli)'
            else:
                return 'C (Normal)'
        
        product_analysis['ABC_category'] = product_analysis['cumulative_revenue_share'].apply(categorize_abc)
        
        # Stok önerisi hesapla
        product_analysis['recommended_daily_stock'] = product_analysis['daily_avg_sales'] * 1.5  # %50 güvenlik stoku
        product_analysis['weekly_stock_need'] = product_analysis['recommended_daily_stock'] * 7
        
        print("📊 ÜRÜN STOK ANALİZİ:")
        print(product_analysis[['total_sales', 'daily_avg_sales', 'revenue_share', 'ABC_category', 'recommended_daily_stock']].head(15))
        
        # Kategori bazında öneriler
        a_products = product_analysis[product_analysis['ABC_category'] == 'A (Kritik)']
        b_products = product_analysis[product_analysis['ABC_category'] == 'B (Önemli)']
        c_products = product_analysis[product_analysis['ABC_category'] == 'C (Normal)']
        
        print(f"\n🎯 STOK STRATEJİSİ:")
        print(f"   🔴 A Kategorisi ({len(a_products)} ürün): Gelirin %80'i - Hiç stok bitmemeli!")
        print(f"   🟡 B Kategorisi ({len(b_products)} ürün): Gelirin %15'i - 2-3 günlük stok")
        print(f"   🟢 C Kategorisi ({len(c_products)} ürün): Gelirin %5'i - 1 günlük stok yeter")
        
        print(f"\n📋 ÖNCELİKLİ ÜRÜNLER (A KATEGORİSİ):")
        for product, row in a_products.iterrows():
            print(f"   • {product}: Günde {row['daily_avg_sales']:.1f} adet - Önerilen stok: {row['recommended_daily_stock']:.0f} adet")
        
        # Grafik oluştur
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Top 10 ürün satış miktarı
        top_products = product_analysis.head(10)
        top_products['total_sales'].plot(kind='bar', ax=ax1, color='green')
        ax1.set_title('En Çok Satan 10 Ürün')
        ax1.set_xlabel('Ürün')
        ax1.set_ylabel('Toplam Satış')
        ax1.tick_params(axis='x', rotation=45)
        
        # ABC analizi pasta grafiği
        abc_counts = product_analysis['ABC_category'].value_counts()
        abc_counts.plot(kind='pie', ax=ax2, autopct='%1.1f%%')
        ax2.set_title('ABC Analizi - Ürün Dağılımı')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'inventory_optimization.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Sonuçları kaydet
        product_analysis.to_csv(self.output_dir / 'inventory_optimization_plan.csv')
        return product_analysis
    
    def problem_3_revenue_forecasting(self):
        """
        PROBLEM 3: GELİR TAHMİNİ
        Problem: Gelecek ay ne kadar gelir bekleyebilirim?
        Çözüm: Trend analizi ve mevsimsel tahmin
        """
        print("\n" + "="*60)
        print("📈 PROBLEM 3: GELİR TAHMİNİ")
        print("="*60)
        
        # Günlük gelir analizi
        daily_revenue = self.df.groupby('date')['money'].sum().sort_index()
        
        # Trend analizi
        recent_30_days = daily_revenue.tail(30)
        avg_daily_revenue = recent_30_days.mean()
        revenue_trend = recent_30_days.pct_change().mean() * 100
        
        # Haftalık pattern analizi
        weekly_pattern = self.df.groupby('weekday_name')['money'].mean()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        weekly_pattern = weekly_pattern.reindex(day_order)
        
        # Aylık tahmin
        days_in_month = 30
        base_monthly_forecast = avg_daily_revenue * days_in_month
        
        # Trend düzeltmesi
        if revenue_trend > 0:
            trend_adjusted_forecast = base_monthly_forecast * (1 + revenue_trend/100)
        else:
            trend_adjusted_forecast = base_monthly_forecast * (1 + revenue_trend/100)
        
        # Güven aralığı (%10 sapma varsayımı)
        confidence_margin = trend_adjusted_forecast * 0.1
        forecast_low = trend_adjusted_forecast - confidence_margin
        forecast_high = trend_adjusted_forecast + confidence_margin
        
        print(f"📊 GELİR TAHMİN ANALİZİ:")
        print(f"   📅 Son 30 gün ortalama günlük gelir: {avg_daily_revenue:,.2f} TL")
        print(f"   📈 Gelir trendi: {'↗️ Artış' if revenue_trend > 0 else '↘️ Azalış'} %{abs(revenue_trend):.2f}")
        print(f"   🎯 Gelecek ay tahmin: {trend_adjusted_forecast:,.2f} TL")
        print(f"   📊 Güven aralığı: {forecast_low:,.2f} - {forecast_high:,.2f} TL")
        
        # Haftalık pattern
        print(f"\n📅 HAFTALIK GELİR PATTERN'İ:")
        best_day = weekly_pattern.idxmax()
        worst_day = weekly_pattern.idxmin()
        
        for day, revenue in weekly_pattern.items():
            emoji = "🔥" if day == best_day else "📉" if day == worst_day else "📊"
            print(f"   {emoji} {day}: {revenue:,.2f} TL")
        
        # Öneriler
        print(f"\n💡 İŞ GELİŞTİRME ÖNERİLERİ:")
        print(f"   🎯 En iyi gün ({best_day}): Özel kampanyalar düzenle")
        print(f"   📈 En düşük gün ({worst_day}): İndirim/promosyon yap")
        
        if revenue_trend > 2:
            print(f"   ✅ Pozitif trend: Yeni ürün/hizmet eklemeyi düşün")
        elif revenue_trend < -2:
            print(f"   ⚠️  Negatif trend: Müşteri memnuniyetini gözden geçir")
        
        # Grafik oluştur
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Günlük gelir trendi
        daily_revenue.tail(60).plot(ax=ax1, linewidth=2, color='blue')
        ax1.axhline(y=avg_daily_revenue, color='red', linestyle='--', label=f'30 gün ortalaması: {avg_daily_revenue:.0f} TL')
        ax1.set_title('Son 60 Gün Gelir Trendi')
        ax1.set_xlabel('Tarih')
        ax1.set_ylabel('Günlük Gelir (TL)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Haftalık pattern
        weekly_pattern.plot(kind='bar', ax=ax2, color='orange')
        ax2.set_title('Haftalık Gelir Paterni')
        ax2.set_xlabel('Gün')
        ax2.set_ylabel('Ortalama Günlük Gelir (TL)')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'revenue_forecasting.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Tahmin sonuçlarını kaydet
        forecast_data = {
            'metric': ['Günlük Ortalama', 'Aylık Tahmin', 'Alt Limit', 'Üst Limit', 'Trend %'],
            'value': [avg_daily_revenue, trend_adjusted_forecast, forecast_low, forecast_high, revenue_trend]
        }
        forecast_df = pd.DataFrame(forecast_data)
        forecast_df.to_csv(self.output_dir / 'revenue_forecast.csv', index=False)
        
        return {
            'daily_avg': avg_daily_revenue,
            'monthly_forecast': trend_adjusted_forecast,
            'confidence_interval': (forecast_low, forecast_high),
            'trend': revenue_trend
        }
    
    def problem_4_customer_behavior_analysis(self):
        """
        PROBLEM 4: MÜŞTERİ DAVRANIŞI ANALİZİ
        Problem: Müşterilerim nasıl davranıyor? Ne zaman geliyorlar?
        Çözüm: Zaman bazlı müşteri davranış analizi
        """
        print("\n" + "="*60)
        print("👥 PROBLEM 4: MÜŞTERİ DAVRANIŞI ANALİZİ")
        print("="*60)
        
        # Saat bazında müşteri yoğunluğu
        hourly_customers = self.df.groupby('hour').size()
        peak_hour = hourly_customers.idxmax()
        quiet_hour = hourly_customers.idxmin()
        
        # Ödeme tercihi analizi
        payment_preference = self.df['cash_type'].value_counts(normalize=True) * 100
        
        # Harcama alışkanlıkları
        spending_by_hour = self.df.groupby('hour')['money'].mean()
        spending_by_day = self.df.groupby('weekday_name')['money'].mean()
        
        # Ürün tercihi zamansal analizi
        morning_products = self.df[self.df['hour'] <= 11]['coffee_name'].value_counts().head(3)
        afternoon_products = self.df[(self.df['hour'] >= 12) & (self.df['hour'] <= 17)]['coffee_name'].value_counts().head(3)
        evening_products = self.df[self.df['hour'] >= 18]['coffee_name'].value_counts().head(3)
        
        print(f"📊 MÜŞTERİ DAVRANIŞI ANALİZİ:")
        print(f"   🔥 En yoğun saat: {peak_hour}:00 ({hourly_customers[peak_hour]} müşteri)")
        print(f"   😴 En sakin saat: {quiet_hour}:00 ({hourly_customers[quiet_hour]} müşteri)")
        print(f"   💳 Kart kullanımı: %{payment_preference['card']:.1f}")
        print(f"   💵 Nakit kullanımı: %{payment_preference['cash']:.1f}")
        
        print(f"\n⏰ ZAMAN DİLİMİ TERCİHLERİ:")
        print(f"   🌅 Sabah (06-11): En popüler → {morning_products.index[0]} ({morning_products.iloc[0]} satış)")
        print(f"   ☀️  Öğlen (12-17): En popüler → {afternoon_products.index[0]} ({afternoon_products.iloc[0]} satış)")
        print(f"   🌆 Akşam (18-23): En popüler → {evening_products.index[0]} ({evening_products.iloc[0]} satış)")
        
        # Müşteri segmentasyonu (harcama bazında)
        self.df['spending_category'] = pd.cut(
            self.df['money'], 
            bins=[0, 25, 35, float('inf')], 
            labels=['Ekonomik', 'Orta', 'Premium']
        )
        
        segment_analysis = self.df['spending_category'].value_counts(normalize=True) * 100
        
        print(f"\n🎯 MÜŞTERİ SEGMENTLERİ:")
        for segment, percentage in segment_analysis.items():
            print(f"   • {segment} müşteriler: %{percentage:.1f}")
        
        # İş geliştirme önerileri
        print(f"\n💡 MÜŞTERİ ODAKLI ÖNERİLER:")
        if payment_preference['card'] > 90:
            print(f"   💳 Yüksek kart kullanımı: Dijital sadakat programı başlat")
        
        if peak_hour <= 10:
            print(f"   ☕ Sabah yoğunluğu: Kahvaltı menüsü geliştir")
        
        if segment_analysis['Premium'] > 20:
            print(f"   ⭐ Premium müşteri oranı yüksek: Özel kahve çeşitleri ekle")
        
        # Grafik oluştur
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        
        # Saatlik müşteri yoğunluğu
        hourly_customers.plot(kind='bar', ax=ax1, color='skyblue')
        ax1.set_title('Saatlik Müşteri Sayısı')
        ax1.set_xlabel('Saat')
        ax1.set_ylabel('Müşteri Sayısı')
        
        # Ödeme tercihi
        payment_preference.plot(kind='pie', ax=ax2, autopct='%1.1f%%')
        ax2.set_title('Ödeme Tercihi')
        
        # Saatlik ortalama harcama
        spending_by_hour.plot(kind='line', ax=ax3, marker='o', color='green')
        ax3.set_title('Saatlik Ortalama Harcama')
        ax3.set_xlabel('Saat')
        ax3.set_ylabel('Ortalama Harcama (TL)')
        
        # Müşteri segmentleri
        segment_analysis.plot(kind='bar', ax=ax4, color='orange')
        ax4.set_title('Müşteri Segmentleri (Harcama)')
        ax4.set_xlabel('Segment')
        ax4.set_ylabel('Oran (%)')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'customer_behavior_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Analiz sonuçlarını kaydet
        behavior_data = {
            'peak_hour': peak_hour,
            'quiet_hour': quiet_hour,
            'card_preference': payment_preference['card'],
            'morning_top_product': morning_products.index[0],
            'afternoon_top_product': afternoon_products.index[0],
            'evening_top_product': evening_products.index[0]
        }
        
        behavior_df = pd.DataFrame([behavior_data])
        behavior_df.to_csv(self.output_dir / 'customer_behavior_insights.csv', index=False)
        
        return behavior_data
    
    def problem_5_pricing_strategy(self):
        """
        PROBLEM 5: FİYATLANDIRMA STRATEJİSİ
        Problem: Ürün fiyatlarımı nasıl optimize edebilirim?
        Çözüm: Fiyat-satış ilişkisi analizi ve optimizasyon
        """
        print("\n" + "="*60)
        print("💰 PROBLEM 5: FİYATLANDIRMA STRATEJİSİ")
        print("="*60)
        
        # Ürün fiyat analizi
        price_analysis = self.df.groupby('coffee_name').agg({
            'money': ['mean', 'std', 'min', 'max', 'count', 'sum']
        }).round(2)
        
        price_analysis.columns = ['avg_price', 'price_std', 'min_price', 'max_price', 'total_sales', 'total_revenue']
        price_analysis['price_coefficient_variation'] = (price_analysis['price_std'] / price_analysis['avg_price']).round(3)
        
        # Fiyat kategorileri
        price_analysis['price_category'] = pd.cut(
            price_analysis['avg_price'],
            bins=[0, 25, 35, float('inf')],
            labels=['Ekonomik', 'Orta', 'Premium']
        )
        
        # Fiyat-satış elastikiyeti tahmini
        price_analysis['revenue_per_sale'] = price_analysis['avg_price']
        price_analysis = price_analysis.sort_values('avg_price')
        
        # En karlı ürünler
        price_analysis['profit_score'] = price_analysis['total_revenue'] / price_analysis['avg_price']
        top_profit_products = price_analysis.sort_values('profit_score', ascending=False).head(5)
        
        print(f"📊 FİYATLANDIRMA ANALİZİ:")
        print(price_analysis[['avg_price', 'total_sales', 'total_revenue', 'price_category']].head(10))
        
        print(f"\n🏆 EN KARLI ÜRÜNLER:")
        for product, row in top_profit_products.iterrows():
            print(f"   • {product}: {row['avg_price']:.2f} TL - {row['total_sales']} satış - {row['total_revenue']:,.2f} TL gelir")
        
        # Fiyat optimizasyon önerileri
        print(f"\n💡 FİYATLANDIRMA ÖNERİLERİ:")
        
        # Düşük satış yüksek fiyat ürünler
        low_sales_high_price = price_analysis[
            (price_analysis['total_sales'] < price_analysis['total_sales'].median()) & 
            (price_analysis['avg_price'] > price_analysis['avg_price'].median())
        ]
        
        if len(low_sales_high_price) > 0:
            print(f"   📉 Fiyat düşürme adayları ({len(low_sales_high_price)} ürün):")
            for product in low_sales_high_price.head(3).index:
                current_price = low_sales_high_price.loc[product, 'avg_price']
                suggested_price = current_price * 0.9  # %10 indirim
                print(f"      • {product}: {current_price:.2f} TL → {suggested_price:.2f} TL önerisi")
        
        # Yüksek satış düşük fiyat ürünler  
        high_sales_low_price = price_analysis[
            (price_analysis['total_sales'] > price_analysis['total_sales'].median()) & 
            (price_analysis['avg_price'] < price_analysis['avg_price'].median())
        ]
        
        if len(high_sales_low_price) > 0:
            print(f"   📈 Fiyat artırma adayları ({len(high_sales_low_price)} ürün):")
            for product in high_sales_low_price.head(3).index:
                current_price = high_sales_low_price.loc[product, 'avg_price']
                suggested_price = current_price * 1.1  # %10 artış
                print(f"      • {product}: {current_price:.2f} TL → {suggested_price:.2f} TL önerisi")
        
        # Kategori bazında analiz
        category_analysis = price_analysis.groupby('price_category').agg({
            'total_sales': 'sum',
            'total_revenue': 'sum',
            'avg_price': 'mean'
        }).round(2)
        
        print(f"\n📊 FİYAT KATEGORİSİ ANALİZİ:")
        print(category_analysis)
        
        # Grafik oluştur
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        
        # Fiyat vs Satış scatter plot
        ax1.scatter(price_analysis['avg_price'], price_analysis['total_sales'], alpha=0.7, color='blue')
        ax1.set_title('Fiyat vs Satış İlişkisi')
        ax1.set_xlabel('Ortalama Fiyat (TL)')
        ax1.set_ylabel('Toplam Satış')
        
        # Fiyat kategorisi dağılımı
        price_analysis['price_category'].value_counts().plot(kind='pie', ax=ax2, autopct='%1.1f%%')
        ax2.set_title('Fiyat Kategorisi Dağılımı')
        
        # En karlı 10 ürün
        top_profit_products.head(10)['profit_score'].plot(kind='bar', ax=ax3, color='green')
        ax3.set_title('En Karlı 10 Ürün')
        ax3.set_xlabel('Ürün')
        ax3.set_ylabel('Karlılık Skoru')
        ax3.tick_params(axis='x', rotation=45)
        
        # Kategori bazında gelir
        category_analysis['total_revenue'].plot(kind='bar', ax=ax4, color='orange')
        ax4.set_title('Kategori Bazında Toplam Gelir')
        ax4.set_xlabel('Fiyat Kategorisi')
        ax4.set_ylabel('Toplam Gelir (TL)')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'pricing_strategy_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Sonuçları kaydet
        price_analysis.to_csv(self.output_dir / 'pricing_strategy_recommendations.csv')
        return price_analysis
    
    def generate_business_report(self):
        """Kapsamlı iş raporu oluştur."""
        print("\n" + "="*80)
        print("📋 KAHVE DÜKKANI İŞ RAPORU")
        print("="*80)
        
        # Tüm analizleri çalıştır
        staff_results = self.problem_1_staff_scheduling()
        inventory_results = self.problem_2_inventory_optimization()
        forecast_results = self.problem_3_revenue_forecasting()
        customer_results = self.problem_4_customer_behavior_analysis()
        pricing_results = self.problem_5_pricing_strategy()
        
        # Özet rapor
        print(f"\n📊 YÖNETİCİ ÖZET RAPORU:")
        print(f"   💰 Aylık gelir tahmini: {forecast_results['monthly_forecast']:,.2f} TL")
        print(f"   📈 Gelir trendi: {'Pozitif' if forecast_results['trend'] > 0 else 'Negatif'} %{abs(forecast_results['trend']):.1f}")
        print(f"   👥 Günlük personel ihtiyacı: {staff_results['required_staff'].sum()} kişi-saat")
        print(f"   📦 Kritik stok ürün sayısı: {len(inventory_results[inventory_results['ABC_category'] == 'A (Kritik)'])}")
        print(f"   ⭐ En değerli müşteri segmenti: Premium (%{(self.df['spending_category'] == 'Premium').mean() * 100:.1f})")
        
        # Acil eylem önerileri
        print(f"\n🚨 ACİL EYLEM ÖNERİLERİ:")
        print(f"   1. {customer_results['peak_hour']}:00'da ekstra personel çağır")
        print(f"   2. A kategorisi ürünlerden stok kontrolü yap")
        print(f"   3. {forecast_results['trend'] > 0 and 'Büyüme planları hazırla' or 'Maliyet optimizasyonu yap'}")
        print(f"   4. Kart ödeme sistemini güçlendir (%{customer_results['card_preference']:.0f} kullanım)")
        print(f"   5. {customer_results['morning_top_product']} sabah menüsünde öne çıkar")
        
        print(f"\n✅ Analiz tamamlandı! Tüm raporlar 'outputs' klasöründe.")


def main():
    """Ana çalıştırma fonksiyonu."""
    print("☕ KAHVE DÜKKANI İŞ PROBLEMLERİ ÇÖZÜM MERKEZİ")
    print("=" * 60)
    print("Bu araç gerçek kahve dükkanı problemlerini veriyle çözer!")
    print()
    
    solver = CoffeeShopBusinessSolver()
    
    if solver.df is None:
        print("❌ Veri yüklenemedi. Program sonlandırılıyor.")
        return
    
    print(f"📊 Veri özeti: {len(solver.df)} işlem, {solver.df['coffee_name'].nunique()} ürün")
    print()
    
    # Kullanıcı seçimi
    print("Hangi problemi çözmek istiyorsunuz?")
    print("1. 🕐 Personel çizelge optimizasyonu")
    print("2. 📦 Stok optimizasyonu") 
    print("3. 📈 Gelir tahmini")
    print("4. 👥 Müşteri davranışı analizi")
    print("5. 💰 Fiyatlandırma stratejisi")
    print("6. 📋 Tüm analizleri çalıştır")
    
    try:
        choice = input("\nSeçiminizi yapın (1-6): ").strip()
        
        if choice == "1":
            solver.problem_1_staff_scheduling()
        elif choice == "2":
            solver.problem_2_inventory_optimization()
        elif choice == "3":
            solver.problem_3_revenue_forecasting()
        elif choice == "4":
            solver.problem_4_customer_behavior_analysis()
        elif choice == "5":
            solver.problem_5_pricing_strategy()
        elif choice == "6":
            solver.generate_business_report()
        else:
            print("❌ Geçersiz seçim. Program sonlandırılıyor.")
            
    except KeyboardInterrupt:
        print("\n\n👋 Program kullanıcı tarafından sonlandırıldı.")
    except Exception as e:
        print(f"\n❌ Hata oluştu: {e}")


if __name__ == "__main__":
    main()
