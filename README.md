# 🚗 Car Usage Analytics Dashboard

A modern, interactive Streamlit application for comprehensive analysis and visualization of car usage data in your company.

## ✨ Features

### 📊 **Data Overview**
- **Real-time metrics**: Total records, columns, missing values, and data quality score
- **Data quality assessment**: Automatic detection of data issues and quality scoring
- **Structure analysis**: Complete breakdown of data types and null values
- **Visual quality indicators**: Color-coded status for data health

### 🔍 **Advanced Data Analysis**
- **Interactive column explorer**: Select any column for detailed analysis
- **Statistical summaries**: Comprehensive statistics for numerical and categorical data
- **Distribution analysis**: Histograms, box plots, and value frequency charts
- **Data profiling**: Automatic detection of data patterns and anomalies

### 📈 **Interactive Visualizations**
- **Time series analysis**: Daily, monthly, and hourly activity patterns
- **Correlation matrices**: Relationship analysis between numerical variables
- **Distribution plots**: Interactive histograms and box plots
- **Categorical analysis**: Bar charts for categorical data exploration

### ⏰ **Time Analysis**
- **Automatic date detection**: Smart identification of date/time columns
- **Trend analysis**: Daily and monthly usage patterns
- **Peak time identification**: Find busiest periods and usage patterns
- **Seasonal analysis**: Long-term trend visualization

### 📋 **Data Export & Management**
- **Raw data explorer**: Browse and search through your data
- **Export functionality**: Download data as CSV or Excel
- **Data statistics**: Comprehensive statistical summaries
- **Flexible row display**: Adjustable data preview

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application**:
   ```bash
   streamlit run car_usage_app.py
   ```

3. **Open your browser** and navigate to the URL shown (usually `http://localhost:8501`)

## 📁 File Structure

```
projekt imro/
├── last_mile_all.xlsx          # Your car usage data file
├── car_usage_app.py            # Main Streamlit application
├── requirements.txt            # Python dependencies
└── README.md                   # This documentation
```

## 🎯 Dashboard Sections

### 1. 📊 Overview Tab
- **Key Metrics Cards**: Beautiful gradient cards showing data statistics
- **Data Quality Insights**: Automatic assessment with color-coded indicators
- **Data Structure Table**: Complete column information and null value analysis

### 2. 🔍 Data Analysis Tab
- **Column Selector**: Choose any column from the sidebar for detailed analysis
- **Statistical Information**: Data type, null counts, and unique values
- **Visual Analysis**: Automatic charts based on data type (numerical vs categorical)

### 3. 📈 Visualizations Tab
- **Time Series Analysis**: Interactive line and bar charts for temporal data
- **Correlation Analysis**: Heatmap showing relationships between variables
- **Distribution Analysis**: Histograms and box plots for numerical data

### 4. ⏰ Time Analysis Tab
- **Multi-date Analysis**: Automatic analysis of all detected date columns
- **Trend Visualization**: Daily activity patterns and peak identification
- **Summary Statistics**: Date ranges, record counts, and peak days

### 5. 📋 Raw Data Tab
- **Data Browser**: Interactive table with adjustable row display
- **Export Options**: Download data in CSV or Excel format
- **Statistical Summary**: Complete descriptive statistics

## 🎨 Design Features

- **Modern UI**: Gradient backgrounds and modern styling
- **Responsive Layout**: Adapts to different screen sizes
- **Interactive Elements**: Hover effects and dynamic updates
- **Color-coded Status**: Visual indicators for data quality
- **Professional Charts**: High-quality Plotly visualizations

## 🔧 Customization

The app automatically adapts to your data:
- **Smart column detection**: Identifies numerical, categorical, and date columns
- **Dynamic visualizations**: Creates appropriate charts based on data types
- **Flexible analysis**: Works with any Excel file structure
- **Scalable design**: Handles large datasets efficiently

## 📊 What You'll Discover

### Usage Patterns
- **Peak usage times**: When cars are most/least utilized
- **Daily patterns**: Day-of-week usage trends
- **Seasonal trends**: Monthly and yearly patterns

### Data Quality Insights
- **Missing data**: Identify incomplete records
- **Data consistency**: Check for anomalies and outliers
- **Data completeness**: Assess overall data health

### Business Intelligence
- **Usage efficiency**: Identify underutilized or overutilized periods
- **Resource planning**: Data-driven insights for fleet management
- **Cost optimization**: Usage patterns for cost analysis

## 🚀 Performance Features

- **Caching**: Fast data loading with Streamlit caching
- **Optimized queries**: Efficient data processing
- **Memory management**: Handles large datasets gracefully
- **Responsive UI**: Smooth interactions and updates

## 🆘 Troubleshooting

### Common Issues

1. **"No module named 'streamlit'"**
   ```bash
   pip install streamlit
   ```

2. **"Error loading data"**
   - Ensure `last_mile_all.xlsx` is in the same directory
   - Check file permissions
   - Verify Excel file format

3. **"Port already in use"**
   ```bash
   streamlit run car_usage_app.py --server.port 8502
   ```

4. **Slow loading with large files**
   - The app uses caching for better performance
   - First load may be slower, subsequent loads will be faster

### Performance Tips

- **Large datasets**: The app handles large files efficiently with caching
- **Memory usage**: Close other applications if experiencing slowdowns
- **Browser**: Use modern browsers (Chrome, Firefox, Safari) for best experience

## 📈 Future Enhancements

Potential features for future versions:
- **Predictive analytics**: Usage forecasting
- **Geographic analysis**: Location-based insights
- **Cost analysis**: Fuel and maintenance tracking
- **User management**: Multi-user access control
- **Real-time updates**: Live data integration

## 🤝 Support

For questions or issues:
1. Check the troubleshooting section above
2. Verify your Python and package versions
3. Ensure your data file is properly formatted
4. Check the Streamlit documentation for additional help

## 📄 License

This project is open source and available under the MIT License.

---

**Ready to explore your car usage data?** 🚀

Run `streamlit run car_usage_app.py` and start discovering insights!
