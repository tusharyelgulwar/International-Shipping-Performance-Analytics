"""
International Shipping Performance Analytics
Python Analysis using Pandas and Matplotlib
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class ShippingPerformanceAnalyzer:
    def __init__(self, data_path):
        """Initialize the analyzer with shipping data"""
        self.data = pd.read_csv(data_path)
        self.prepare_data()
        
    def prepare_data(self):
        """Prepare and clean the shipping data"""
        # Convert date columns
        self.data['ship_date'] = pd.to_datetime(self.data['ship_date'])
        self.data['delivery_date'] = pd.to_datetime(self.data['delivery_date'])
        self.data['estimated_delivery_date'] = pd.to_datetime(self.data['estimated_delivery_date'])
        
        # Calculate actual vs estimated delivery performance
        self.data['delay_vs_estimate'] = (self.data['delivery_date'] - self.data['estimated_delivery_date']).dt.days
        
        # Create region mapping
        region_mapping = {
            'USA': 'North America', 'Canada': 'North America', 'Mexico': 'North America',
            'Germany': 'Europe', 'France': 'Europe', 'UK': 'Europe', 
            'Italy': 'Europe', 'Spain': 'Europe',
            'Japan': 'Asia', 'China': 'Asia', 'South Korea': 'Asia', 
            'India': 'Asia', 'Singapore': 'Asia',
            'Australia': 'Oceania', 'New Zealand': 'Oceania',
            'Brazil': 'South America', 'Argentina': 'South America'
        }
        
        self.data['destination_region'] = self.data['destination_country'].map(region_mapping)
        self.data['origin_region'] = self.data['origin_country'].map(region_mapping)
        
        # Calculate total delays
        self.data['total_delay_days'] = self.data['customs_delay_days'] + self.data['weather_delay_days']
        
    def analyze_delivery_times_by_country(self):
        """Analyze average delivery times per destination country"""
        country_stats = self.data.groupby('destination_country').agg({
            'transit_days': ['count', 'mean', 'std', 'min', 'max'],
            'customs_delay_days': 'mean',
            'weather_delay_days': 'mean',
            'total_delay_days': 'mean'
        }).round(2)
        
        country_stats.columns = ['_'.join(col).strip() for col in country_stats.columns]
        country_stats = country_stats.sort_values('transit_days_mean', ascending=False)
        
        return country_stats
    
    def analyze_route_performance(self):
        """Analyze route-level performance"""
        route_stats = self.data.groupby(['route_id', 'origin_country', 'destination_country']).agg({
            'transit_days': ['count', 'mean', 'std'],
            'customs_delay_days': 'mean',
            'weather_delay_days': 'mean',
            'delivery_status': lambda x: (x == 'Delivered').sum() / len(x) * 100,
            'delay_vs_estimate': 'mean'
        }).round(2)
        
        route_stats.columns = ['_'.join(col).strip() for col in route_stats.columns]
        route_stats = route_stats.sort_values('transit_days_mean', ascending=False)
        
        return route_stats
    
    def identify_problematic_routes(self):
        """Identify routes with high delays and variability"""
        route_analysis = self.data.groupby(['route_id', 'origin_country', 'destination_country']).agg({
            'transit_days': ['count', 'mean', 'std'],
            'customs_delay_days': ['mean', lambda x: (x > 2).sum()],
            'delay_vs_estimate': 'mean'
        }).round(2)
        
        route_analysis.columns = ['_'.join(col).strip() for col in route_analysis.columns]
        
        # Calculate coefficient of variation
        route_analysis['coefficient_of_variation'] = (
            route_analysis['transit_days_std'] / route_analysis['transit_days_mean']
        )
        
        # Filter problematic routes
        problematic_routes = route_analysis[
            (route_analysis['transit_days_count'] >= 2) & 
            ((route_analysis['customs_delay_days_mean'] > 2) | 
             (route_analysis['coefficient_of_variation'] > 0.25))
        ].sort_values(['customs_delay_days_mean', 'coefficient_of_variation'], 
                     ascending=[False, False])
        
        return problematic_routes
    
    def create_performance_visualizations(self):
        """Create comprehensive performance visualizations"""
        fig = plt.figure(figsize=(20, 16))
        
        # 1. Average transit times by destination country
        plt.subplot(3, 3, 1)
        country_avg = self.data.groupby('destination_country')['transit_days'].mean().sort_values(ascending=True)
        country_avg.plot(kind='barh', color='skyblue')
        plt.title('Average Transit Days by Destination Country', fontsize=12, fontweight='bold')
        plt.xlabel('Average Transit Days')
        plt.tight_layout()
        
        # 2. Customs delays by region
        plt.subplot(3, 3, 2)
        region_customs = self.data.groupby('destination_region')['customs_delay_days'].mean().sort_values(ascending=False)
        colors = ['red' if x > 2 else 'orange' if x > 1 else 'green' for x in region_customs.values]
        region_customs.plot(kind='bar', color=colors)
        plt.title('Average Customs Delay Days by Region', fontsize=12, fontweight='bold')
        plt.ylabel('Average Customs Delay Days')
        plt.xticks(rotation=45)
        plt.axhline(y=2, color='red', linestyle='--', alpha=0.7, label='High Delay Threshold')
        plt.legend()
        
        # 3. Transit time distribution
        plt.subplot(3, 3, 3)
        plt.hist(self.data['transit_days'], bins=15, alpha=0.7, color='lightblue', edgecolor='black')
        plt.axvline(self.data['transit_days'].mean(), color='red', linestyle='--', 
                   label=f'Mean: {self.data["transit_days"].mean():.1f} days')
        plt.title('Distribution of Transit Days', fontsize=12, fontweight='bold')
        plt.xlabel('Transit Days')
        plt.ylabel('Frequency')
        plt.legend()
        
        # 4. Shipping method comparison
        plt.subplot(3, 3, 4)
        method_stats = self.data.groupby('shipping_method').agg({
            'transit_days': 'mean',
            'customs_delay_days': 'mean'
        })
        x = np.arange(len(method_stats.index))
        width = 0.35
        plt.bar(x - width/2, method_stats['transit_days'], width, label='Transit Days', alpha=0.8)
        plt.bar(x + width/2, method_stats['customs_delay_days'], width, label='Customs Delay Days', alpha=0.8)
        plt.title('Transit Days vs Customs Delays by Shipping Method', fontsize=12, fontweight='bold')
        plt.ylabel('Days')
        plt.xticks(x, method_stats.index)
        plt.legend()
        
        # 5. Monthly performance trends
        plt.subplot(3, 3, 5)
        monthly_stats = self.data.groupby(self.data['ship_date'].dt.to_period('M')).agg({
            'transit_days': 'mean',
            'customs_delay_days': 'mean'
        })
        ax1 = plt.gca()
        ax2 = ax1.twinx()
        
        line1 = ax1.plot(range(len(monthly_stats)), monthly_stats['transit_days'], 
                        'b-o', label='Transit Days', linewidth=2)
        line2 = ax2.plot(range(len(monthly_stats)), monthly_stats['customs_delay_days'], 
                        'r-s', label='Customs Delays', linewidth=2)
        
        ax1.set_xlabel('Month')
        ax1.set_ylabel('Transit Days', color='b')
        ax2.set_ylabel('Customs Delay Days', color='r')
        ax1.set_title('Monthly Performance Trends', fontsize=12, fontweight='bold')
        ax1.set_xticks(range(len(monthly_stats)))
        ax1.set_xticklabels([str(period) for period in monthly_stats.index], rotation=45)
        
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc='upper left')
        
        # 6. Route variability analysis
        plt.subplot(3, 3, 6)
        route_variability = self.data.groupby('route_id')['transit_days'].agg(['mean', 'std', 'count'])
        route_variability = route_variability[route_variability['count'] >= 2]
        route_variability['cv'] = route_variability['std'] / route_variability['mean']
        
        plt.scatter(route_variability['mean'], route_variability['cv'], 
                   alpha=0.7, s=route_variability['count']*20, c='purple')
        plt.xlabel('Average Transit Days')
        plt.ylabel('Coefficient of Variation')
        plt.title('Route Variability Analysis\n(Bubble size = Number of shipments)', fontsize=12, fontweight='bold')
        plt.axhline(y=0.25, color='red', linestyle='--', alpha=0.7, label='High Variability Threshold')
        plt.legend()
        
        # 7. Delay vs Estimate scatter plot
        plt.subplot(3, 3, 7)
        plt.scatter(self.data['transit_days'], self.data['delay_vs_estimate'], 
                   alpha=0.6, c=self.data['customs_delay_days'], cmap='Reds')
        plt.xlabel('Transit Days')
        plt.ylabel('Delay vs Estimate (Days)')
        plt.title('Transit Days vs Delivery Delay\n(Color = Customs Delay Days)', fontsize=12, fontweight='bold')
        plt.colorbar(label='Customs Delay Days')
        plt.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        
        # 8. Package weight vs transit time
        plt.subplot(3, 3, 8)
        plt.scatter(self.data['package_weight'], self.data['transit_days'], 
                   alpha=0.6, c=self.data['total_delay_days'], cmap='viridis')
        plt.xlabel('Package Weight (kg)')
        plt.ylabel('Transit Days')
        plt.title('Package Weight vs Transit Time\n(Color = Total Delay Days)', fontsize=12, fontweight='bold')
        plt.colorbar(label='Total Delay Days')
        
        # 9. Regional performance heatmap
        plt.subplot(3, 3, 9)
        regional_pivot = self.data.pivot_table(
            values='transit_days', 
            index='origin_region', 
            columns='destination_region', 
            aggfunc='mean'
        )
        sns.heatmap(regional_pivot, annot=True, cmap='YlOrRd', fmt='.1f', cbar_kws={'label': 'Transit Days'})
        plt.title('Regional Transit Time Heatmap', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('output/shipping_performance_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
    def generate_performance_report(self):
        """Generate comprehensive performance report"""
        print("="*80)
        print("INTERNATIONAL SHIPPING PERFORMANCE ANALYTICS REPORT")
        print("="*80)
        
        # Overall statistics
        print(f"\n📊 OVERALL STATISTICS:")
        print(f"Total Shipments: {len(self.data):,}")
        print(f"Average Transit Time: {self.data['transit_days'].mean():.1f} days")
        print(f"Average Customs Delay: {self.data['customs_delay_days'].mean():.1f} days")
        print(f"Delivery Success Rate: {(self.data['delivery_status'] == 'Delivered').mean()*100:.1f}%")
        
        # Top performing countries
        print(f"\n🏆 TOP PERFORMING DESTINATIONS (Fastest Delivery):")
        fastest_countries = self.data.groupby('destination_country')['transit_days'].mean().nsmallest(5)
        for i, (country, days) in enumerate(fastest_countries.items(), 1):
            print(f"{i}. {country}: {days:.1f} days")
        
        # Countries with most customs delays
        print(f"\n⚠️  DESTINATIONS WITH MOST CUSTOMS DELAYS:")
        delay_countries = self.data.groupby('destination_country')['customs_delay_days'].mean().nlargest(5)
        for i, (country, days) in enumerate(delay_countries.items(), 1):
            print(f"{i}. {country}: {days:.1f} days average delay")
        
        # Most inconsistent routes
        print(f"\n📈 MOST INCONSISTENT ROUTES (High Variability):")
        route_variability = self.data.groupby(['origin_country', 'destination_country'])['transit_days'].agg(['mean', 'std', 'count'])
        route_variability = route_variability[route_variability['count'] >= 2]
        route_variability['cv'] = route_variability['std'] / route_variability['mean']
        inconsistent_routes = route_variability.nlargest(5, 'cv')
        
        for i, ((origin, dest), row) in enumerate(inconsistent_routes.iterrows(), 1):
            print(f"{i}. {origin} → {dest}: CV = {row['cv']:.3f} (Mean: {row['mean']:.1f} days)")
        
        # Regional analysis
        print(f"\n🌍 REGIONAL PERFORMANCE:")
        regional_stats = self.data.groupby('destination_region').agg({
            'transit_days': 'mean',
            'customs_delay_days': 'mean',
            'delivery_status': lambda x: (x == 'Delivered').sum() / len(x) * 100
        })
        
        for region, stats in regional_stats.iterrows():
            print(f"{region}: {stats['transit_days']:.1f} days transit, {stats['customs_delay_days']:.1f} days customs delay, {stats['delivery_status']:.1f}% success rate")
        
        return {
            'overall_stats': {
                'total_shipments': len(self.data),
                'avg_transit_days': self.data['transit_days'].mean(),
                'avg_customs_delay': self.data['customs_delay_days'].mean(),
                'delivery_success_rate': (self.data['delivery_status'] == 'Delivered').mean() * 100
            },
            'fastest_countries': fastest_countries.to_dict(),
            'delay_prone_countries': delay_countries.to_dict(),
            'inconsistent_routes': inconsistent_routes.to_dict(),
            'regional_stats': regional_stats.to_dict()
        }

def main():
    """Main execution function"""
    print("Starting International Shipping Performance Analysis...")
    
    # Initialize analyzer
    analyzer = ShippingPerformanceAnalyzer('data/sample_shipping_data.csv')
    
    # Generate analysis
    print("\nGenerating performance visualizations...")
    analyzer.create_performance_visualizations()
    
    print("\nGenerating performance report...")
    report = analyzer.generate_performance_report()
    
    # Save detailed analysis
    print("\nSaving detailed analysis...")
    country_stats = analyzer.analyze_delivery_times_by_country()
    route_stats = analyzer.analyze_route_performance()
    problematic_routes = analyzer.identify_problematic_routes()
    
    # Save to Excel
    with pd.ExcelWriter('output/shipping_analysis_results.xlsx') as writer:
        country_stats.to_excel(writer, sheet_name='Country_Stats')
        route_stats.to_excel(writer, sheet_name='Route_Stats')
        problematic_routes.to_excel(writer, sheet_name='Problematic_Routes')
        analyzer.data.to_excel(writer, sheet_name='Raw_Data')
    
    print("\n✅ Analysis complete! Check the 'output' folder for results.")
    print("Files generated:")
    print("- shipping_performance_analysis.png (visualizations)")
    print("- shipping_analysis_results.xlsx (detailed data)")

if __name__ == "__main__":
    main()
