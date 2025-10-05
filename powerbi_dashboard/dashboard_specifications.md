# International Shipping Performance Analytics - Power BI Dashboard Specifications

## Dashboard Overview
The Power BI dashboard provides executive-level insights into international shipping performance, focusing on operational efficiency, cost optimization, and customer satisfaction metrics.

## Dashboard Pages

### 1. Executive Summary Page
**Purpose**: High-level KPIs and performance overview for executives

**Key Visualizations**:
- **KPI Cards**:
  - Total Shipments (with month-over-month growth)
  - Average Transit Time (with target comparison)
  - Delivery Success Rate (with benchmark)
  - Total Customs Delays (with trend indicator)

- **Performance Scorecard**:
  - Regional performance comparison (radar chart)
  - On-time delivery rates by region (horizontal bar chart)
  - Monthly performance trends (line chart)

- **Critical Alerts**:
  - Routes with >3 day average customs delays
  - Routes with >30% variability in transit times
  - Countries with declining performance trends

### 2. Route Performance Page
**Purpose**: Detailed route-level analysis for operations managers

**Key Visualizations**:
- **Route Performance Matrix**:
  - Heatmap showing origin vs destination countries
  - Color coding based on average transit time
  - Size coding based on shipment volume

- **Top/Bottom Performers**:
  - Top 10 fastest routes (table with metrics)
  - Bottom 10 slowest routes (table with metrics)
  - Most inconsistent routes (coefficient of variation analysis)

- **Route Drill-down Analysis**:
  - Monthly performance trends for selected route
  - Carrier performance comparison
  - Package weight vs transit time correlation

### 3. Customs & Delays Analysis Page
**Purpose**: Focus on delay patterns and customs bottlenecks

**Key Visualizations**:
- **Customs Delay Heatmap**:
  - Origin vs destination customs delay matrix
  - Red/yellow/green color scheme for delay severity
  - Interactive filtering by region

- **Delay Pattern Analysis**:
  - Customs delay trends over time (line chart)
  - Weather delay impact analysis (scatter plot)
  - Delay category distribution (pie chart)

- **Problem Route Identification**:
  - Routes with consistent customs delays (top 20)
  - Routes with high variability (coefficient of variation > 0.25)
  - Seasonal delay patterns

### 4. Regional Analysis Page
**Purpose**: Geographic performance insights

**Key Visualizations**:
- **World Map Visualization**:
  - Color-coded countries by average transit time
  - Click-through to country-specific metrics
  - Regional performance comparison

- **Regional Performance Metrics**:
  - Bar chart: Average transit time by region
  - Bar chart: Average customs delay by region
  - Bar chart: Delivery success rate by region

- **Cross-Regional Routes**:
  - Performance analysis for inter-regional shipments
  - Transit time comparison for similar routes
  - Regional partnership performance

### 5. Carrier Performance Page
**Purpose**: Carrier evaluation and optimization

**Key Visualizations**:
- **Carrier Scorecard**:
  - Overall performance ranking (table)
  - Transit time consistency analysis
  - Customs delay frequency comparison

- **Carrier Route Analysis**:
  - Performance by route for each carrier
  - Cost vs performance analysis
  - Carrier specialization insights

- **Carrier Trends**:
  - Monthly performance trends by carrier
  - Capacity utilization analysis
  - Service level agreement compliance

### 6. Operational Insights Page
**Purpose**: Operational efficiency and optimization opportunities

**Key Visualizations**:
- **Package Characteristics Analysis**:
  - Package weight vs transit time correlation
  - Shipping method performance comparison
  - Package size optimization opportunities

- **Seasonal Analysis**:
  - Monthly performance patterns
  - Holiday season impact analysis
  - Weather delay patterns

- **Cost Optimization**:
  - Route efficiency analysis
  - Shipping method optimization
  - Carrier cost-performance analysis

## Data Model Structure

### Fact Tables
- **Shipments**: Core shipping data with route, timing, and performance metrics
- **Delays**: Delay-specific data with categorization and impact analysis

### Dimension Tables
- **Countries**: Country details with region mapping
- **Routes**: Route definitions with distance and characteristics
- **Carriers**: Carrier information and service levels
- **Dates**: Time dimension for trend analysis
- **Shipping Methods**: Service level definitions

### Key Relationships
- Shipments → Countries (Origin & Destination)
- Shipments → Routes
- Shipments → Carriers
- Shipments → Dates
- Shipments → Shipping Methods

## Calculated Measures

### Performance Metrics
```
Avg Transit Time = AVERAGE(Shipments[transit_days])
Avg Customs Delay = AVERAGE(Shipments[customs_delay_days])
Delivery Success Rate = DIVIDE(
    COUNTROWS(FILTER(Shipments, Shipments[delivery_status] = "Delivered")),
    COUNTROWS(Shipments),
    0
)
```

### Variability Metrics
```
Transit Time Std Dev = STDEV.P(Shipments[transit_days])
Coefficient of Variation = DIVIDE([Transit Time Std Dev], [Avg Transit Time])
```

### Trend Analysis
```
MoM Growth = DIVIDE(
    [Current Month Value] - [Previous Month Value],
    [Previous Month Value],
    0
)
```

## Filters and Interactions

### Global Filters
- Date Range (Ship Date)
- Region Selection
- Carrier Selection
- Shipping Method

### Cross-Page Interactions
- Route selection on Route Performance page filters all other pages
- Country selection on Regional Analysis filters route and carrier data
- Date range selection affects all trend visualizations

## Alert System

### Performance Alerts
- Routes with >3 day average customs delays (Red)
- Routes with >30% coefficient of variation (Orange)
- Countries with >20% month-over-month performance decline (Yellow)

### Data Quality Alerts
- Missing delivery dates
- Inconsistent route definitions
- Outlier transit times (>3 standard deviations)

## Mobile Optimization
- Responsive design for tablet and mobile viewing
- Key KPIs prominently displayed on mobile
- Touch-friendly navigation and filtering

## Refresh Schedule
- Daily refresh for operational dashboards
- Weekly refresh for strategic analysis
- Real-time alerts for critical performance issues

## Security and Access
- Role-based access control
- Executive level: All pages and data
- Operations level: Pages 2-6 with detailed drill-downs
- Analyst level: Full access with export capabilities
