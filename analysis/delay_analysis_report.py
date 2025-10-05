"""
International Shipping Delay Analysis
Comprehensive analysis of customs delays and inconsistent transit times
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DelayAnalysisReport:
    def __init__(self, data_path):
        """Initialize delay analysis with shipping data"""
        self.data = pd.read_csv(data_path)
        self.prepare_data()
        
    def prepare_data(self):
        """Prepare data for delay analysis"""
        # Convert dates
        self.data['ship_date'] = pd.to_datetime(self.data['ship_date'])
        self.data['delivery_date'] = pd.to_datetime(self.data['delivery_date'])
        self.data['estimated_delivery_date'] = pd.to_datetime(self.data['estimated_delivery_date'])
        
        # Calculate delay metrics
        self.data['delay_vs_estimate'] = (self.data['delivery_date'] - self.data['estimated_delivery_date']).dt.days
        self.data['total_delay_days'] = self.data['customs_delay_days'] + self.data['weather_delay_days']
        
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
        
    def identify_high_delay_regions(self):
        """Identify regions with significant customs delays"""
        regional_delays = self.data.groupby('destination_region').agg({
            'customs_delay_days': ['count', 'mean', 'std', 'max'],
            'weather_delay_days': 'mean',
            'transit_days': 'mean'
        }).round(2)
        
        regional_delays.columns = ['_'.join(col).strip() for col in regional_delays.columns]
        
        # Identify high delay regions
        high_delay_threshold = 2.0
        regional_delays['high_delay_flag'] = regional_delays['customs_delay_days_mean'] > high_delay_threshold
        regional_delays['delay_severity'] = pd.cut(
            regional_delays['customs_delay_days_mean'],
            bins=[0, 1, 2, 5, float('inf')],
            labels=['Low', 'Medium', 'High', 'Critical']
        )
        
        return regional_delays.sort_values('customs_delay_days_mean', ascending=False)
    
    def identify_inconsistent_routes(self):
        """Identify routes with high transit time variability"""
        route_analysis = self.data.groupby(['route_id', 'origin_country', 'destination_country']).agg({
            'transit_days': ['count', 'mean', 'std', 'min', 'max'],
            'customs_delay_days': 'mean',
            'weather_delay_days': 'mean'
        }).round(2)
        
        route_analysis.columns = ['_'.join(col).strip() for col in route_analysis.columns]
        
        # Calculate coefficient of variation
        route_analysis['coefficient_of_variation'] = (
            route_analysis['transit_days_std'] / route_analysis['transit_days_mean']
        )
        
        # Filter routes with sufficient data
        route_analysis = route_analysis[route_analysis['transit_days_count'] >= 2]
        
        # Identify inconsistent routes
        high_variability_threshold = 0.25
        route_analysis['high_variability_flag'] = (
            route_analysis['coefficient_of_variation'] > high_variability_threshold
        )
        
        # Categorize variability levels
        route_analysis['variability_level'] = pd.cut(
            route_analysis['coefficient_of_variation'],
            bins=[0, 0.15, 0.25, 0.4, float('inf')],
            labels=['Low', 'Medium', 'High', 'Critical']
        )
        
        return route_analysis.sort_values('coefficient_of_variation', ascending=False)
    
    def analyze_delay_patterns(self):
        """Analyze patterns in delays"""
        delay_patterns = {}
        
        # Monthly delay patterns
        monthly_delays = self.data.groupby(self.data['ship_date'].dt.to_period('M')).agg({
            'customs_delay_days': 'mean',
            'weather_delay_days': 'mean',
            'transit_days': 'mean'
        })
        
        delay_patterns['monthly'] = monthly_delays
        
        # Day of week patterns
        dow_delays = self.data.groupby(self.data['ship_date'].dt.day_name()).agg({
            'customs_delay_days': 'mean',
            'weather_delay_days': 'mean'
        })
        
        # Reorder by day of week
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow_delays = dow_delays.reindex(day_order)
        delay_patterns['day_of_week'] = dow_delays
        
        # Package weight vs delays
        weight_delay_correlation = self.data[['package_weight', 'customs_delay_days', 'transit_days']].corr()
        delay_patterns['weight_correlation'] = weight_delay_correlation
        
        return delay_patterns
    
    def create_delay_visualizations(self):
        """Create comprehensive delay analysis visualizations"""
        fig = plt.figure(figsize=(20, 16))
        
        # 1. Regional customs delay analysis
        plt.subplot(3, 4, 1)
        regional_delays = self.identify_high_delay_regions()
        colors = ['red' if x else 'lightblue' for x in regional_delays['high_delay_flag']]
        regional_delays['customs_delay_days_mean'].plot(kind='bar', color=colors)
        plt.title('Average Customs Delays by Region', fontsize=12, fontweight='bold')
        plt.ylabel('Average Customs Delay Days')
        plt.axhline(y=2, color='red', linestyle='--', alpha=0.7, label='High Delay Threshold')
        plt.legend()
        plt.xticks(rotation=45)
        
        # 2. Route variability analysis
        plt.subplot(3, 4, 2)
        route_variability = self.identify_inconsistent_routes()
        high_var_routes = route_variability[route_variability['high_variability_flag']]
        
        plt.scatter(route_variability['transit_days_mean'], 
                   route_variability['coefficient_of_variation'],
                   alpha=0.6, c='lightblue', s=50, label='Normal Routes')
        
        if len(high_var_routes) > 0:
            plt.scatter(high_var_routes['transit_days_mean'], 
                       high_var_routes['coefficient_of_variation'],
                       alpha=0.8, c='red', s=100, label='High Variability Routes')
        
        plt.axhline(y=0.25, color='red', linestyle='--', alpha=0.7, label='High Variability Threshold')
        plt.xlabel('Average Transit Days')
        plt.ylabel('Coefficient of Variation')
        plt.title('Route Variability Analysis', fontsize=12, fontweight='bold')
        plt.legend()
        
        # 3. Customs delay distribution
        plt.subplot(3, 4, 3)
        plt.hist(self.data['customs_delay_days'], bins=20, alpha=0.7, color='orange', edgecolor='black')
        plt.axvline(self.data['customs_delay_days'].mean(), color='red', linestyle='--', 
                   label=f'Mean: {self.data["customs_delay_days"].mean():.1f} days')
        plt.xlabel('Customs Delay Days')
        plt.ylabel('Frequency')
        plt.title('Distribution of Customs Delays', fontsize=12, fontweight='bold')
        plt.legend()
        
        # 4. Monthly delay trends
        plt.subplot(3, 4, 4)
        monthly_delays = self.data.groupby(self.data['ship_date'].dt.to_period('M')).agg({
            'customs_delay_days': 'mean',
            'weather_delay_days': 'mean'
        })
        
        ax1 = plt.gca()
        ax2 = ax1.twinx()
        
        line1 = ax1.plot(range(len(monthly_delays)), monthly_delays['customs_delay_days'], 
                        'b-o', label='Customs Delays', linewidth=2)
        line2 = ax2.plot(range(len(monthly_delays)), monthly_delays['weather_delay_days'], 
                        'r-s', label='Weather Delays', linewidth=2)
        
        ax1.set_xlabel('Month')
        ax1.set_ylabel('Customs Delay Days', color='b')
        ax2.set_ylabel('Weather Delay Days', color='r')
        ax1.set_title('Monthly Delay Trends', fontsize=12, fontweight='bold')
        ax1.set_xticks(range(len(monthly_delays)))
        ax1.set_xticklabels([str(period) for period in monthly_delays.index], rotation=45)
        
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc='upper left')
        
        # 5. Day of week delay patterns
        plt.subplot(3, 4, 5)
        dow_delays = self.data.groupby(self.data['ship_date'].dt.day_name()).agg({
            'customs_delay_days': 'mean',
            'weather_delay_days': 'mean'
        })
        
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow_delays = dow_delays.reindex(day_order)
        
        x = np.arange(len(dow_delays))
        width = 0.35
        plt.bar(x - width/2, dow_delays['customs_delay_days'], width, label='Customs Delays', alpha=0.8)
        plt.bar(x + width/2, dow_delays['weather_delay_days'], width, label='Weather Delays', alpha=0.8)
        plt.xlabel('Day of Week')
        plt.ylabel('Average Delay Days')
        plt.title('Delay Patterns by Day of Week', fontsize=12, fontweight='bold')
        plt.xticks(x, dow_delays.index, rotation=45)
        plt.legend()
        
        # 6. Package weight vs delays
        plt.subplot(3, 4, 6)
        plt.scatter(self.data['package_weight'], self.data['customs_delay_days'], 
                   alpha=0.6, c=self.data['transit_days'], cmap='viridis')
        plt.xlabel('Package Weight (kg)')
        plt.ylabel('Customs Delay Days')
        plt.title('Package Weight vs Customs Delays\n(Color = Transit Days)', fontsize=12, fontweight='bold')
        plt.colorbar(label='Transit Days')
        
        # 7. Carrier delay comparison
        plt.subplot(3, 4, 7)
        carrier_delays = self.data.groupby('carrier_id').agg({
            'customs_delay_days': 'mean',
            'weather_delay_days': 'mean',
            'transit_days': 'mean'
        }).sort_values('customs_delay_days', ascending=False)
        
        carrier_delays['customs_delay_days'].plot(kind='bar', color='lightcoral')
        plt.title('Average Customs Delays by Carrier', fontsize=12, fontweight='bold')
        plt.ylabel('Average Customs Delay Days')
        plt.xticks(rotation=45)
        
        # 8. Delay severity analysis
        plt.subplot(3, 4, 8)
        delay_severity = pd.cut(self.data['customs_delay_days'], 
                               bins=[0, 1, 3, 5, float('inf')],
                               labels=['Low (0-1)', 'Medium (1-3)', 'High (3-5)', 'Critical (>5)'])
        severity_counts = delay_severity.value_counts()
        
        colors = ['green', 'yellow', 'orange', 'red']
        plt.pie(severity_counts.values, labels=severity_counts.index, autopct='%1.1f%%', 
                colors=colors, startangle=90)
        plt.title('Customs Delay Severity Distribution', fontsize=12, fontweight='bold')
        
        # 9. Regional delay heatmap
        plt.subplot(3, 4, 9)
        regional_delay_matrix = self.data.pivot_table(
            values='customs_delay_days',
            index='origin_region',
            columns='destination_region',
            aggfunc='mean'
        )
        sns.heatmap(regional_delay_matrix, annot=True, cmap='Reds', fmt='.1f', 
                   cbar_kws={'label': 'Customs Delay Days'})
        plt.title('Regional Customs Delay Heatmap', fontsize=12, fontweight='bold')
        
        # 10. Shipping method delay comparison
        plt.subplot(3, 4, 10)
        method_delays = self.data.groupby('shipping_method').agg({
            'customs_delay_days': 'mean',
            'transit_days': 'mean'
        })
        
        x = np.arange(len(method_delays.index))
        width = 0.35
        plt.bar(x - width/2, method_delays['customs_delay_days'], width, 
                label='Customs Delays', alpha=0.8, color='orange')
        plt.bar(x + width/2, method_delays['transit_days'], width, 
                label='Transit Days', alpha=0.8, color='blue')
        plt.xlabel('Shipping Method')
        plt.ylabel('Days')
        plt.title('Delays by Shipping Method', fontsize=12, fontweight='bold')
        plt.xticks(x, method_delays.index)
        plt.legend()
        
        # 11. Weather vs customs delays correlation
        plt.subplot(3, 4, 11)
        plt.scatter(self.data['weather_delay_days'], self.data['customs_delay_days'], 
                   alpha=0.6, c=self.data['transit_days'], cmap='plasma')
        plt.xlabel('Weather Delay Days')
        plt.ylabel('Customs Delay Days')
        plt.title('Weather vs Customs Delays\n(Color = Total Transit Days)', fontsize=12, fontweight='bold')
        plt.colorbar(label='Transit Days')
        
        # 12. Delay impact on delivery performance
        plt.subplot(3, 4, 12)
        delay_impact = self.data.groupby(pd.cut(self.data['total_delay_days'], 
                                               bins=[0, 1, 3, 5, float('inf')],
                                               labels=['Low', 'Medium', 'High', 'Critical'])).agg({
            'delivery_status': lambda x: (x == 'Delivered').mean() * 100
        })
        
        delay_impact.plot(kind='bar', color='lightgreen', alpha=0.8)
        plt.title('Delivery Success Rate by Delay Level', fontsize=12, fontweight='bold')
        plt.ylabel('Delivery Success Rate (%)')
        plt.xlabel('Delay Level')
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.savefig('output/delay_analysis_report.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def generate_delay_report(self):
        """Generate comprehensive delay analysis report"""
        print("="*80)
        print("INTERNATIONAL SHIPPING DELAY ANALYSIS REPORT")
        print("="*80)
        
        # Overall delay statistics
        print(f"\n📊 OVERALL DELAY STATISTICS:")
        print(f"Average Customs Delay: {self.data['customs_delay_days'].mean():.1f} days")
        print(f"Average Weather Delay: {self.data['weather_delay_days'].mean():.1f} days")
        print(f"Total Delay Days: {self.data['total_delay_days'].sum():.0f} days")
        print(f"Shipments with Customs Delays: {(self.data['customs_delay_days'] > 0).sum()} ({(self.data['customs_delay_days'] > 0).mean()*100:.1f}%)")
        
        # High delay regions
        print(f"\n🚨 REGIONS WITH HIGH CUSTOMS DELAYS:")
        regional_delays = self.identify_high_delay_regions()
        high_delay_regions = regional_delays[regional_delays['high_delay_flag']]
        
        if len(high_delay_regions) > 0:
            for region, stats in high_delay_regions.iterrows():
                print(f"• {region}: {stats['customs_delay_days_mean']:.1f} days average delay ({stats['delay_severity']} severity)")
        else:
            print("• No regions identified with high customs delays")
        
        # Inconsistent routes
        print(f"\n📈 ROUTES WITH HIGH VARIABILITY:")
        route_variability = self.identify_inconsistent_routes()
        high_var_routes = route_variability[route_variability['high_variability_flag']]
        
        if len(high_var_routes) > 0:
            for (route_id, origin, dest), stats in high_var_routes.head(5).iterrows():
                print(f"• {origin} → {dest}: CV = {stats['coefficient_of_variation']:.3f} ({stats['variability_level']} variability)")
        else:
            print("• No routes identified with high variability")
        
        # Delay patterns
        print(f"\n📅 DELAY PATTERNS:")
        delay_patterns = self.analyze_delay_patterns()
        
        # Monthly patterns
        monthly_delays = delay_patterns['monthly']
        peak_month = monthly_delays['customs_delay_days'].idxmax()
        print(f"• Peak customs delay month: {peak_month} ({monthly_delays.loc[peak_month, 'customs_delay_days']:.1f} days)")
        
        # Day of week patterns
        dow_delays = delay_patterns['day_of_week']
        worst_day = dow_delays['customs_delay_days'].idxmax()
        print(f"• Worst day for customs delays: {worst_day} ({dow_delays.loc[worst_day, 'customs_delay_days']:.1f} days)")
        
        # Weight correlation
        weight_corr = delay_patterns['weight_correlation'].loc['package_weight', 'customs_delay_days']
        print(f"• Package weight vs customs delay correlation: {weight_corr:.3f}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        
        if len(high_delay_regions) > 0:
            print("1. Focus on customs optimization in high-delay regions:")
            for region in high_delay_regions.index:
                print(f"   • {region}: Implement pre-clearance programs")
        
        if len(high_var_routes) > 0:
            print("2. Address route variability issues:")
            for (route_id, origin, dest) in high_var_routes.head(3).index:
                print(f"   • {origin} → {dest}: Standardize carrier selection")
        
        print("3. General recommendations:")
        print("   • Implement predictive analytics for delay forecasting")
        print("   • Establish regional customs partnerships")
        print("   • Optimize package weight and documentation")
        print("   • Develop alternative routing strategies")
        
        return {
            'overall_stats': {
                'avg_customs_delay': self.data['customs_delay_days'].mean(),
                'avg_weather_delay': self.data['weather_delay_days'].mean(),
                'total_delays': self.data['total_delay_days'].sum(),
                'delay_percentage': (self.data['customs_delay_days'] > 0).mean() * 100
            },
            'high_delay_regions': high_delay_regions.to_dict(),
            'inconsistent_routes': high_var_routes.to_dict(),
            'delay_patterns': delay_patterns
        }

def main():
    """Main execution function for delay analysis"""
    print("Starting International Shipping Delay Analysis...")
    
    # Initialize analyzer
    analyzer = DelayAnalysisReport('data/sample_shipping_data.csv')
    
    # Generate delay visualizations
    print("\nCreating delay analysis visualizations...")
    analyzer.create_delay_visualizations()
    
    # Generate delay report
    print("\nGenerating delay analysis report...")
    report = analyzer.generate_delay_report()
    
    # Save detailed analysis
    print("\nSaving detailed delay analysis...")
    regional_delays = analyzer.identify_high_delay_regions()
    route_variability = analyzer.identify_inconsistent_routes()
    delay_patterns = analyzer.analyze_delay_patterns()
    
    # Save to Excel
    with pd.ExcelWriter('output/delay_analysis_results.xlsx') as writer:
        regional_delays.to_excel(writer, sheet_name='Regional_Delays')
        route_variability.to_excel(writer, sheet_name='Route_Variability')
        delay_patterns['monthly'].to_excel(writer, sheet_name='Monthly_Patterns')
        delay_patterns['day_of_week'].to_excel(writer, sheet_name='DayOfWeek_Patterns')
        delay_patterns['weight_correlation'].to_excel(writer, sheet_name='Weight_Correlation')
    
    print("\n✅ Delay analysis complete! Check the 'output' folder for results.")
    print("Files generated:")
    print("- delay_analysis_report.png (comprehensive visualizations)")
    print("- delay_analysis_results.xlsx (detailed analysis data)")

if __name__ == "__main__":
    main()
