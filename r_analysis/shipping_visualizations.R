# International Shipping Performance Analytics
# R Analysis using ggplot2 for Advanced Visualizations

# Load required libraries
library(ggplot2)
library(dplyr)
library(tidyr)
library(readr)
library(viridis)
library(RColorBrewer)
library(gridExtra)
library(scales)
library(lubridate)

# Set theme for consistent styling
theme_shipping <- theme_minimal() +
  theme(
    plot.title = element_text(size = 14, face = "bold", hjust = 0.5),
    plot.subtitle = element_text(size = 12, hjust = 0.5),
    axis.title = element_text(size = 11, face = "bold"),
    axis.text = element_text(size = 10),
    legend.title = element_text(size = 10, face = "bold"),
    legend.text = element_text(size = 9),
    strip.text = element_text(size = 10, face = "bold"),
    panel.grid.minor = element_blank(),
    panel.grid.major.x = element_line(color = "grey90", size = 0.5),
    panel.grid.major.y = element_line(color = "grey90", size = 0.5)
  )

# Load and prepare data
shipping_data <- read_csv("../data/sample_shipping_data.csv") %>%
  mutate(
    ship_date = as.Date(ship_date),
    delivery_date = as.Date(delivery_date),
    estimated_delivery_date = as.Date(estimated_delivery_date),
    delay_vs_estimate = as.numeric(delivery_date - estimated_delivery_date),
    total_delay_days = customs_delay_days + weather_delay_days,
    month_year = format(ship_date, "%Y-%m")
  )

# Create region mapping
region_mapping <- c(
  "USA" = "North America", "Canada" = "North America", "Mexico" = "North America",
  "Germany" = "Europe", "France" = "Europe", "UK" = "Europe", 
  "Italy" = "Europe", "Spain" = "Europe",
  "Japan" = "Asia", "China" = "Asia", "South Korea" = "Asia", 
  "India" = "Asia", "Singapore" = "Asia",
  "Australia" = "Oceania", "New Zealand" = "Oceania",
  "Brazil" = "South America", "Argentina" = "South America"
)

shipping_data$destination_region <- region_mapping[shipping_data$destination_country]
shipping_data$origin_region <- region_mapping[shipping_data$origin_country]

# Function to create comprehensive shipping dashboard
create_shipping_dashboard <- function() {
  
  # 1. Transit Time Distribution by Region
  p1 <- ggplot(shipping_data, aes(x = destination_region, y = transit_days, fill = destination_region)) +
    geom_violin(alpha = 0.7, trim = FALSE) +
    geom_boxplot(width = 0.1, alpha = 0.8, outlier.shape = NA) +
    scale_fill_viridis_d(option = "plasma") +
    labs(
      title = "Transit Time Distribution by Destination Region",
      subtitle = "Violin plots show distribution density, boxplots show quartiles",
      x = "Destination Region",
      y = "Transit Days",
      fill = "Region"
    ) +
    theme_shipping +
    theme(axis.text.x = element_text(angle = 45, hjust = 1))
  
  # 2. Customs Delays Heatmap by Route
  customs_heatmap_data <- shipping_data %>%
    group_by(origin_country, destination_country) %>%
    summarise(
      avg_customs_delay = mean(customs_delay_days, na.rm = TRUE),
      shipment_count = n(),
      .groups = 'drop'
    ) %>%
    filter(shipment_count >= 2) %>%
    mutate(
      route_label = paste(origin_country, "→", destination_country),
      delay_category = case_when(
        avg_customs_delay > 3 ~ "High (>3 days)",
        avg_customs_delay > 1 ~ "Medium (1-3 days)",
        TRUE ~ "Low (<1 day)"
      )
    )
  
  p2 <- ggplot(customs_heatmap_data, aes(x = origin_country, y = destination_country)) +
    geom_tile(aes(fill = avg_customs_delay), color = "white", size = 0.5) +
    geom_text(aes(label = round(avg_customs_delay, 1)), color = "black", size = 3) +
    scale_fill_gradient2(
      low = "green", mid = "yellow", high = "red",
      midpoint = 2, name = "Avg Customs\nDelay (Days)"
    ) +
    labs(
      title = "Customs Delays Heatmap by Route",
      subtitle = "Average customs delay days between origin and destination countries",
      x = "Origin Country",
      y = "Destination Country"
    ) +
    theme_shipping +
    theme(
      axis.text.x = element_text(angle = 45, hjust = 1, size = 8),
      axis.text.y = element_text(size = 8)
    )
  
  # 3. Performance Trends Over Time
  monthly_trends <- shipping_data %>%
    group_by(month_year) %>%
    summarise(
      avg_transit = mean(transit_days),
      avg_customs_delay = mean(customs_delay_days),
      total_shipments = n(),
      .groups = 'drop'
    ) %>%
    mutate(month_date = as.Date(paste0(month_year, "-01")))
  
  p3 <- ggplot(monthly_trends, aes(x = month_date)) +
    geom_line(aes(y = avg_transit, color = "Transit Days"), size = 1.2) +
    geom_line(aes(y = avg_customs_delay, color = "Customs Delays"), size = 1.2) +
    geom_point(aes(y = avg_transit), color = "steelblue", size = 2) +
    geom_point(aes(y = avg_customs_delay), color = "red", size = 2) +
    scale_color_manual(values = c("Transit Days" = "steelblue", "Customs Delays" = "red")) +
    scale_x_date(date_labels = "%b %Y", date_breaks = "1 month") +
    labs(
      title = "Shipping Performance Trends Over Time",
      subtitle = "Monthly average transit days and customs delays",
      x = "Month",
      y = "Days",
      color = "Metric"
    ) +
    theme_shipping +
    theme(axis.text.x = element_text(angle = 45, hjust = 1))
  
  # 4. Route Variability Analysis
  route_variability <- shipping_data %>%
    group_by(route_id, origin_country, destination_country) %>%
    summarise(
      avg_transit = mean(transit_days),
      std_transit = sd(transit_days),
      shipment_count = n(),
      .groups = 'drop'
    ) %>%
    filter(shipment_count >= 2) %>%
    mutate(
      coefficient_variation = std_transit / avg_transit,
      variability_level = case_when(
        coefficient_variation > 0.3 ~ "High",
        coefficient_variation > 0.2 ~ "Medium",
        TRUE ~ "Low"
      )
    )
  
  p4 <- ggplot(route_variability, aes(x = avg_transit, y = coefficient_variation)) +
    geom_point(aes(size = shipment_count, color = variability_level), alpha = 0.7) +
    geom_hline(yintercept = 0.25, linetype = "dashed", color = "red", alpha = 0.7) +
    scale_size_continuous(range = c(2, 8), name = "Shipments") +
    scale_color_manual(values = c("Low" = "green", "Medium" = "orange", "High" = "red")) +
    labs(
      title = "Route Variability Analysis",
      subtitle = "Coefficient of variation vs average transit time\n(Red line indicates high variability threshold)",
      x = "Average Transit Days",
      y = "Coefficient of Variation",
      color = "Variability\nLevel"
    ) +
    theme_shipping
  
  # 5. Shipping Method Performance Comparison
  method_comparison <- shipping_data %>%
    group_by(shipping_method) %>%
    summarise(
      avg_transit = mean(transit_days),
      avg_customs_delay = mean(customs_delay_days),
      delivery_success_rate = mean(delivery_status == "Delivered") * 100,
      shipment_count = n(),
      .groups = 'drop'
    )
  
  p5 <- ggplot(method_comparison, aes(x = shipping_method)) +
    geom_col(aes(y = avg_transit, fill = "Transit Days"), alpha = 0.8, width = 0.6) +
    geom_col(aes(y = avg_customs_delay, fill = "Customs Delays"), alpha = 0.8, width = 0.6, position = position_nudge(x = 0.3)) +
    scale_fill_manual(values = c("Transit Days" = "steelblue", "Customs Delays" = "red")) +
    labs(
      title = "Shipping Method Performance Comparison",
      subtitle = "Average transit days and customs delays by shipping method",
      x = "Shipping Method",
      y = "Days",
      fill = "Metric"
    ) +
    theme_shipping
  
  # 6. Package Weight vs Transit Time Analysis
  p6 <- ggplot(shipping_data, aes(x = package_weight, y = transit_days)) +
    geom_point(aes(color = total_delay_days), alpha = 0.7, size = 2) +
    geom_smooth(method = "lm", se = TRUE, color = "blue", alpha = 0.3) +
    scale_color_gradient2(low = "green", mid = "yellow", high = "red", midpoint = 2, name = "Total\nDelays") +
    labs(
      title = "Package Weight vs Transit Time",
      subtitle = "Relationship between package weight and delivery time\n(Color indicates total delay days)",
      x = "Package Weight (kg)",
      y = "Transit Days"
    ) +
    theme_shipping
  
  # 7. Regional Performance Radar-like Visualization
  regional_performance <- shipping_data %>%
    group_by(destination_region) %>%
    summarise(
      avg_transit = mean(transit_days),
      avg_customs_delay = mean(customs_delay_days),
      avg_weather_delay = mean(weather_delay_days),
      delivery_success_rate = mean(delivery_status == "Delivered") * 100,
      .groups = 'drop'
    ) %>%
    pivot_longer(cols = -destination_region, names_to = "metric", values_to = "value")
  
  p7 <- ggplot(regional_performance, aes(x = metric, y = value, fill = destination_region)) +
    geom_col(position = "dodge", alpha = 0.8) +
    scale_fill_viridis_d(option = "turbo") +
    labs(
      title = "Regional Performance Metrics Comparison",
      subtitle = "Comparative analysis across different performance indicators",
      x = "Performance Metric",
      y = "Value",
      fill = "Region"
    ) +
    theme_shipping +
    theme(axis.text.x = element_text(angle = 45, hjust = 1))
  
  # 8. Delivery Delay Analysis
  delay_analysis <- shipping_data %>%
    mutate(
      delay_category = case_when(
        delay_vs_estimate > 2 ~ "Significantly Late",
        delay_vs_estimate > 0 ~ "Slightly Late",
        delay_vs_estimate == 0 ~ "On Time",
        TRUE ~ "Early"
      )
    ) %>%
    count(delay_category, destination_region) %>%
    group_by(destination_region) %>%
    mutate(percentage = n / sum(n) * 100)
  
  p8 <- ggplot(delay_analysis, aes(x = destination_region, y = percentage, fill = delay_category)) +
    geom_col(position = "stack", alpha = 0.8) +
    scale_fill_manual(values = c("Early" = "darkgreen", "On Time" = "green", "Slightly Late" = "orange", "Significantly Late" = "red")) +
    labs(
      title = "Delivery Delay Analysis by Region",
      subtitle = "Percentage of shipments by delay category",
      x = "Destination Region",
      y = "Percentage (%)",
      fill = "Delay Category"
    ) +
    theme_shipping +
    theme(axis.text.x = element_text(angle = 45, hjust = 1))
  
  # Arrange all plots
  dashboard <- grid.arrange(p1, p2, p3, p4, p5, p6, p7, p8, ncol = 2, nrow = 4)
  
  return(dashboard)
}

# Function to create focused analysis for problematic routes
create_problematic_routes_analysis <- function() {
  
  # Identify routes with high delays and variability
  problematic_routes <- shipping_data %>%
    group_by(route_id, origin_country, destination_country) %>%
    summarise(
      shipment_count = n(),
      avg_transit = mean(transit_days),
      std_transit = sd(transit_days),
      avg_customs_delay = mean(customs_delay_days),
      max_customs_delay = max(customs_delay_days),
      .groups = 'drop'
    ) %>%
    filter(
      shipment_count >= 2,
      avg_customs_delay > 2 | (std_transit / avg_transit) > 0.25
    ) %>%
    arrange(desc(avg_customs_delay), desc(std_transit / avg_transit))
  
  # Create visualization for problematic routes
  p_problematic <- ggplot(problematic_routes, aes(x = avg_transit, y = avg_customs_delay)) +
    geom_point(aes(size = shipment_count, color = std_transit / avg_transit), alpha = 0.7) +
    geom_text(aes(label = paste(origin_country, "→", destination_country)), 
              size = 3, hjust = -0.1, vjust = 0.5) +
    scale_size_continuous(range = c(3, 10), name = "Shipments") +
    scale_color_gradient2(low = "green", mid = "yellow", high = "red", midpoint = 0.3, name = "Variability") +
    labs(
      title = "Problematic Routes Analysis",
      subtitle = "Routes with high customs delays or high variability\n(Labeled routes need attention)",
      x = "Average Transit Days",
      y = "Average Customs Delay Days"
    ) +
    theme_shipping
  
  return(list(plot = p_problematic, data = problematic_routes))
}

# Function to generate performance summary statistics
generate_performance_summary <- function() {
  
  summary_stats <- list()
  
  # Overall performance
  summary_stats$overall <- shipping_data %>%
    summarise(
      total_shipments = n(),
      avg_transit_days = mean(transit_days),
      avg_customs_delay = mean(customs_delay_days),
      avg_weather_delay = mean(weather_delay_days),
      delivery_success_rate = mean(delivery_status == "Delivered") * 100,
      on_time_delivery_rate = mean(delay_vs_estimate <= 0, na.rm = TRUE) * 100
    )
  
  # Regional performance
  summary_stats$regional <- shipping_data %>%
    group_by(destination_region) %>%
    summarise(
      avg_transit_days = mean(transit_days),
      avg_customs_delay = mean(customs_delay_days),
      delivery_success_rate = mean(delivery_status == "Delivered") * 100,
      .groups = 'drop'
    )
  
  # Top and bottom performers
  summary_stats$country_performance <- shipping_data %>%
    group_by(destination_country) %>%
    summarise(
      avg_transit_days = mean(transit_days),
      avg_customs_delay = mean(customs_delay_days),
      shipment_count = n(),
      .groups = 'drop'
    ) %>%
    arrange(avg_transit_days)
  
  return(summary_stats)
}

# Main execution function
main <- function() {
  cat("Starting International Shipping Performance Analysis with R...\n")
  
  # Create comprehensive dashboard
  cat("Creating comprehensive shipping dashboard...\n")
  dashboard <- create_shipping_dashboard()
  
  # Save dashboard
  ggsave("../output/r_shipping_dashboard.png", dashboard, width = 16, height = 20, dpi = 300)
  
  # Create problematic routes analysis
  cat("Analyzing problematic routes...\n")
  problematic_analysis <- create_problematic_routes_analysis()
  
  # Save problematic routes plot
  ggsave("../output/r_problematic_routes.png", problematic_analysis$plot, width = 12, height = 8, dpi = 300)
  
  # Generate summary statistics
  cat("Generating performance summary...\n")
  summary_stats <- generate_performance_summary()
  
  # Print summary
  cat("\n" , "="*60, "\n")
  cat("INTERNATIONAL SHIPPING PERFORMANCE SUMMARY\n")
  cat("="*60, "\n")
  
  cat("\n📊 OVERALL PERFORMANCE:\n")
  print(summary_stats$overall)
  
  cat("\n🌍 REGIONAL PERFORMANCE:\n")
  print(summary_stats$regional)
  
  cat("\n🏆 TOP 5 FASTEST DESTINATIONS:\n")
  print(head(summary_stats$country_performance, 5))
  
  cat("\n⚠️  TOP 5 SLOWEST DESTINATIONS:\n")
  print(tail(summary_stats$country_performance, 5))
  
  cat("\n🚨 PROBLEMATIC ROUTES IDENTIFIED:\n")
  print(problematic_analysis$data)
  
  # Save summary data
  write_csv(summary_stats$overall, "../output/r_overall_summary.csv")
  write_csv(summary_stats$regional, "../output/r_regional_summary.csv")
  write_csv(summary_stats$country_performance, "../output/r_country_performance.csv")
  write_csv(problematic_analysis$data, "../output/r_problematic_routes.csv")
  
  cat("\n✅ R Analysis complete! Check the 'output' folder for results.\n")
  cat("Files generated:\n")
  cat("- r_shipping_dashboard.png (comprehensive visualizations)\n")
  cat("- r_problematic_routes.png (problematic routes analysis)\n")
  cat("- r_overall_summary.csv (overall statistics)\n")
  cat("- r_regional_summary.csv (regional performance)\n")
  cat("- r_country_performance.csv (country-level performance)\n")
  cat("- r_problematic_routes.csv (problematic routes data)\n")
}

# Run the analysis
if (interactive()) {
  main()
}
