-- International Shipping Performance Analytics SQL Queries
-- SQL Server compatible queries for route-level delivery analysis

-- 1. Average delivery times per country (destination)
SELECT 
    destination_country,
    COUNT(*) as total_shipments,
    AVG(transit_days) as avg_transit_days,
    AVG(customs_delay_days) as avg_customs_delay,
    AVG(weather_delay_days) as avg_weather_delay,
    MIN(transit_days) as min_transit_days,
    MAX(transit_days) as max_transit_days,
    STDEV(transit_days) as transit_std_dev
FROM shipping_data
GROUP BY destination_country
ORDER BY avg_transit_days DESC;

-- 2. Route-level performance analysis
SELECT 
    route_id,
    origin_country,
    destination_country,
    COUNT(*) as shipment_count,
    AVG(transit_days) as avg_transit_days,
    AVG(customs_delay_days) as avg_customs_delay,
    AVG(weather_delay_days) as avg_weather_delay,
    SUM(CASE WHEN delivery_status = 'Delivered' THEN 1 ELSE 0 END) as delivered_count,
    (SUM(CASE WHEN delivery_status = 'Delivered' THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as delivery_success_rate,
    AVG(DATEDIFF(day, estimated_delivery_date, delivery_date)) as avg_delay_vs_estimate
FROM shipping_data
GROUP BY route_id, origin_country, destination_country
ORDER BY avg_transit_days DESC;

-- 3. Customs delay analysis by region
SELECT 
    CASE 
        WHEN destination_country IN ('USA', 'Canada', 'Mexico') THEN 'North America'
        WHEN destination_country IN ('Germany', 'France', 'UK', 'Italy', 'Spain') THEN 'Europe'
        WHEN destination_country IN ('Japan', 'China', 'South Korea', 'India', 'Singapore') THEN 'Asia'
        WHEN destination_country IN ('Australia', 'New Zealand') THEN 'Oceania'
        WHEN destination_country IN ('Brazil', 'Argentina') THEN 'South America'
        ELSE 'Other'
    END as region,
    COUNT(*) as total_shipments,
    AVG(customs_delay_days) as avg_customs_delay,
    SUM(CASE WHEN customs_delay_days > 0 THEN 1 ELSE 0 END) as shipments_with_customs_delay,
    (SUM(CASE WHEN customs_delay_days > 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as customs_delay_percentage,
    MAX(customs_delay_days) as max_customs_delay
FROM shipping_data
GROUP BY CASE 
    WHEN destination_country IN ('USA', 'Canada', 'Mexico') THEN 'North America'
    WHEN destination_country IN ('Germany', 'France', 'UK', 'Italy', 'Spain') THEN 'Europe'
    WHEN destination_country IN ('Japan', 'China', 'South Korea', 'India', 'Singapore') THEN 'Oceania'
    WHEN destination_country IN ('Brazil', 'Argentina') THEN 'South America'
    ELSE 'Other'
END
ORDER BY avg_customs_delay DESC;

-- 4. Inconsistent transit times identification
WITH route_stats AS (
    SELECT 
        route_id,
        origin_country,
        destination_country,
        AVG(transit_days) as avg_transit,
        STDEV(transit_days) as std_transit,
        COUNT(*) as shipment_count
    FROM shipping_data
    GROUP BY route_id, origin_country, destination_country
)
SELECT 
    route_id,
    origin_country,
    destination_country,
    avg_transit,
    std_transit,
    shipment_count,
    (std_transit / avg_transit) as coefficient_of_variation,
    CASE 
        WHEN (std_transit / avg_transit) > 0.3 THEN 'High Variability'
        WHEN (std_transit / avg_transit) > 0.2 THEN 'Medium Variability'
        ELSE 'Low Variability'
    END as variability_level
FROM route_stats
WHERE shipment_count >= 3
ORDER BY coefficient_of_variation DESC;

-- 5. Carrier performance analysis
SELECT 
    carrier_id,
    COUNT(*) as total_shipments,
    AVG(transit_days) as avg_transit_days,
    AVG(customs_delay_days) as avg_customs_delay,
    SUM(CASE WHEN delivery_status = 'Delivered' THEN 1 ELSE 0 END) as delivered_count,
    (SUM(CASE WHEN delivery_status = 'Delivered' THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as delivery_success_rate,
    AVG(DATEDIFF(day, estimated_delivery_date, delivery_date)) as avg_delay_vs_estimate
FROM shipping_data
GROUP BY carrier_id
ORDER BY delivery_success_rate DESC, avg_transit_days ASC;

-- 6. Monthly performance trends
SELECT 
    YEAR(ship_date) as year,
    MONTH(ship_date) as month,
    COUNT(*) as total_shipments,
    AVG(transit_days) as avg_transit_days,
    AVG(customs_delay_days) as avg_customs_delay,
    AVG(weather_delay_days) as avg_weather_delay,
    SUM(CASE WHEN delivery_status = 'Delivered' THEN 1 ELSE 0 END) as delivered_count,
    (SUM(CASE WHEN delivery_status = 'Delivered' THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as delivery_success_rate
FROM shipping_data
GROUP BY YEAR(ship_date), MONTH(ship_date)
ORDER BY year, month;

-- 7. Shipping method performance comparison
SELECT 
    shipping_method,
    COUNT(*) as total_shipments,
    AVG(transit_days) as avg_transit_days,
    AVG(customs_delay_days) as avg_customs_delay,
    MIN(transit_days) as min_transit_days,
    MAX(transit_days) as max_transit_days,
    STDEV(transit_days) as transit_std_dev,
    SUM(CASE WHEN delivery_status = 'Delivered' THEN 1 ELSE 0 END) as delivered_count,
    (SUM(CASE WHEN delivery_status = 'Delivered' THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) as delivery_success_rate
FROM shipping_data
GROUP BY shipping_method
ORDER BY avg_transit_days ASC;

-- 8. Top problematic routes (high delays and variability)
WITH route_performance AS (
    SELECT 
        route_id,
        origin_country,
        destination_country,
        COUNT(*) as shipment_count,
        AVG(transit_days) as avg_transit,
        STDEV(transit_days) as std_transit,
        AVG(customs_delay_days) as avg_customs_delay,
        SUM(CASE WHEN customs_delay_days > 2 THEN 1 ELSE 0 END) as high_customs_delay_count
    FROM shipping_data
    GROUP BY route_id, origin_country, destination_country
)
SELECT 
    route_id,
    origin_country,
    destination_country,
    shipment_count,
    avg_transit,
    std_transit,
    avg_customs_delay,
    high_customs_delay_count,
    (high_customs_delay_count * 100.0 / shipment_count) as high_customs_delay_percentage,
    (std_transit / avg_transit) as coefficient_of_variation
FROM route_performance
WHERE shipment_count >= 2
    AND (avg_customs_delay > 2 OR (std_transit / avg_transit) > 0.25)
ORDER BY avg_customs_delay DESC, coefficient_of_variation DESC;
