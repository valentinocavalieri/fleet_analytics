import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Car Usage Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 1rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin: 0.5rem 0;
    }
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load the car usage data"""
    try:
        df = pd.read_excel('last_mile_all.xlsx')
        return df
    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        return None

def convert_time_to_minutes(time_obj):
    """Convert datetime.time object to minutes"""
    if pd.isna(time_obj):
        return 0
    if isinstance(time_obj, str):
        try:
            # Try to parse time string
            time_parts = time_obj.split(':')
            if len(time_parts) >= 2:
                hours = int(time_parts[0])
                minutes = int(time_parts[1])
                seconds = int(time_parts[2]) if len(time_parts) > 2 else 0
                return hours * 60 + minutes + seconds / 60
        except:
            return 0
    elif hasattr(time_obj, 'hour') and hasattr(time_obj, 'minute'):
        return time_obj.hour * 60 + time_obj.minute + (time_obj.second / 60 if hasattr(time_obj, 'second') else 0)
    return 0

def calculate_daily_metrics(df):
    """Calculate daily usage metrics for each car using actual date ranges"""
    try:
        # Ensure date column is datetime
        if 'Dátum' in df.columns:
            df['Dátum'] = pd.to_datetime(df['Dátum'])
        
        # Get date range
        min_date = df['Dátum'].min()
        max_date = df['Dátum'].max()
        total_days = (max_date - min_date).days + 1
        
        # Calculate last month and last year periods
        last_month_start = max_date - timedelta(days=30)
        last_year_start = max_date - timedelta(days=365)
        
        st.info(f"Data period: {min_date.date()} to {max_date.date()} ({total_days} days)")
        st.info(f"Last month: {last_month_start.date()} to {max_date.date()}")
        st.info(f"Last year: {last_year_start.date()} to {max_date.date()}")
        
        # Get unique cars
        cars = df['EČV'].unique()
        
        # Initialize results
        results = []
        
        for car in cars:
            car_data = df[df['EČV'] == car]
            
            # Basic stats
            total_rides = len(car_data)
            
            # Filter data for last month and last year
            last_month_data = car_data[car_data['Dátum'] >= last_month_start]
            last_year_data = car_data[car_data['Dátum'] >= last_year_start]
            
            # Calculate rides per day for actual periods
            rides_per_day_last_month = len(last_month_data) / 30
            rides_per_day_last_year = len(last_year_data) / 365
            
            # Calculate driving time (convert time objects to minutes)
            total_driving_minutes = 0
            last_month_driving_minutes = 0
            last_year_driving_minutes = 0
            
            # Use 'Dĺžka jazdy' (trip length) if available, otherwise convert 'Čas jazdy'
            if 'Dĺžka jazdy' in car_data.columns:
                # This is already in minutes
                total_driving_minutes = car_data['Dĺžka jazdy'].sum()
                last_month_driving_minutes = last_month_data['Dĺžka jazdy'].sum()
                last_year_driving_minutes = last_year_data['Dĺžka jazdy'].sum()
            elif 'Čas jazdy' in car_data.columns:
                # Convert time objects to minutes
                total_driving_minutes = sum(convert_time_to_minutes(t) for t in car_data['Čas jazdy'])
                last_month_driving_minutes = sum(convert_time_to_minutes(t) for t in last_month_data['Čas jazdy'])
                last_year_driving_minutes = sum(convert_time_to_minutes(t) for t in last_year_data['Čas jazdy'])
            
            # Calculate minutes per day
            minutes_per_day_last_month = last_month_driving_minutes / 30
            minutes_per_day_last_year = last_year_driving_minutes / 365
            
            results.append({
                'Car_ID': car,
                'Total_Rides': total_rides,
                'Driven_Time_LastMonth': last_month_driving_minutes,
                'Rides_Per_Day_LastMonth': rides_per_day_last_month,
                'Rides_Per_Day_LastYear': rides_per_day_last_year,
                'Minutes_Per_Day_LastMonth': minutes_per_day_last_month,
                'Minutes_Per_Day_LastYear': minutes_per_day_last_year
            })
        
        return pd.DataFrame(results)
        
    except Exception as e:
        st.error(f"Error calculating metrics: {e}")
        return None

def create_heatmap(data):
    """Create a comprehensive heatmap with cars as rows and metrics as columns"""
    if len(data) == 0:
        return None
    
    # Select metrics for the heatmap
    metrics = [
        'Total_Rides',
        'Driven_Time_LastMonth',
        'Rides_Per_Day_LastMonth', 
        'Rides_Per_Day_LastYear',
        'Minutes_Per_Day_LastMonth',
        'Minutes_Per_Day_LastYear'
    ]
    
    # Filter data to only include available metrics
    available_metrics = [m for m in metrics if m in data.columns]
    
    if not available_metrics:
        st.error("No metrics available for heatmap")
        return None
    
    # Normalize data by column (each metric is normalized independently)
    normalized_data = data[available_metrics].copy()
    for col in available_metrics:
        col_data = normalized_data[col]
        min_val = col_data.min()
        max_val = col_data.max()
        if max_val > min_val:
            normalized_data[col] = (col_data - min_val) / (max_val - min_val)
        else:
            normalized_data[col] = 0.5  # If all values are the same
    
    # Prepare data for heatmap
    heatmap_data = normalized_data.values
    car_ids = data['Car_ID'].tolist()
    
    # Create the heatmap
    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data,
        x=available_metrics,
        y=car_ids,
        colorscale='Viridis',
        showscale=True,
        text=[[f"{data[available_metrics].iloc[i, j]:.2f}" for j in range(len(available_metrics))] for i in range(len(data))],
        texttemplate="%{text}",
        textfont={"size": 10},
        hoverongaps=False,
        colorbar=dict(
            title="Normalized Value (0-1)"
        )
    ))
    
    fig.update_layout(
        title="Car Usage Metrics Heatmap<br><sub>Each column normalized independently (0=min, 1=max)</sub>",
        xaxis_title="Metrics",
        yaxis_title="Car ID (EČV)",
        height=max(400, len(car_ids) * 25),  # Dynamic height based on number of cars
        margin=dict(l=50, r=50, t=100, b=100),
        xaxis=dict(
            tickangle=45,
            tickmode='array',
            ticktext=available_metrics,
            tickvals=list(range(len(available_metrics)))
        )
    )
    
    return fig

def prepare_time_series_data(df):
    """Prepare time series data for monthly analysis"""
    try:
        # Ensure date column is datetime
        if 'Dátum' in df.columns:
            df['Dátum'] = pd.to_datetime(df['Dátum'])
        
        # Create monthly data
        df['Year_Month'] = df['Dátum'].dt.to_period('M')
        
        # Calculate metrics by car and month
        monthly_data = []
        
        for car in df['EČV'].unique():
            car_data = df[df['EČV'] == car]
            
            for month in car_data['Year_Month'].unique():
                month_data = car_data[car_data['Year_Month'] == month]
                
                # Calculate metrics for this month
                rides_count = len(month_data)
                
                # Calculate driving time
                driving_minutes = 0
                if 'Dĺžka jazdy' in month_data.columns:
                    driving_minutes = month_data['Dĺžka jazdy'].sum()
                elif 'Čas jazdy' in month_data.columns:
                    driving_minutes = sum(convert_time_to_minutes(t) for t in month_data['Čas jazdy'])
                
                # Calculate rides per day (assuming 30 days per month)
                rides_per_day = rides_count / 30
                minutes_per_day = driving_minutes / 30
                
                monthly_data.append({
                    'Car_ID': car,
                    'Year_Month': month,
                    'Month_Date': month.to_timestamp(),
                    'Total_Rides': rides_count,
                    'Driving_Minutes': driving_minutes,
                    'Rides_Per_Day': rides_per_day,
                    'Minutes_Per_Day': minutes_per_day
                })
        
        return pd.DataFrame(monthly_data)
        
    except Exception as e:
        st.error(f"Error preparing time series data: {e}")
        return None

def create_time_series_plot(monthly_data, selected_cars, selected_metrics):
    """Create time series plot with double y-axis if needed"""
    if len(monthly_data) == 0 or len(selected_cars) == 0 or len(selected_metrics) == 0:
        return None
    
    # Filter data for selected cars
    filtered_data = monthly_data[monthly_data['Car_ID'].isin(selected_cars)]
    
    if len(filtered_data) == 0:
        return None
    
    # Define colors for metrics
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    
    # Separate data for y1 and y2 axes
    y1_metric = selected_metrics[0] if len(selected_metrics) > 0 else None
    y2_metric = selected_metrics[1] if len(selected_metrics) > 1 else None
    
    # Create plots for each car
    plots = []
    
    for car in selected_cars:
        car_data = filtered_data[filtered_data['Car_ID'] == car]
        
        # Create figure for this car
        fig = go.Figure()
        
        # Get y-axis limits for this car
        y1_min, y1_max = float('inf'), float('-inf')
        y2_min, y2_max = float('inf'), float('-inf')
        
        # Add trace for first metric (y1 axis)
        if y1_metric and y1_metric in car_data.columns:
            y_values = car_data[y1_metric]
            y1_min = min(y1_min, y_values.min())
            y1_max = max(y1_max, y_values.max())
            
            fig.add_trace(go.Scatter(
                x=car_data['Month_Date'],
                y=car_data[y1_metric],
                mode='lines+markers',
                name=f"{y1_metric}",
                line=dict(color=colors[0], width=2),
                marker=dict(size=4),
                yaxis='y',
                hovertemplate=f"<b>{car}</b><br>{y1_metric}: %{{y:.2f}}<br>Month: %{{x|%B %Y}}<extra></extra>"
            ))
        
        # Add trace for second metric (y2 axis) if exists
        if y2_metric and y2_metric in car_data.columns:
            y_values = car_data[y2_metric]
            y2_min = min(y2_min, y_values.min())
            y2_max = max(y2_max, y_values.max())
            
            fig.add_trace(go.Scatter(
                x=car_data['Month_Date'],
                y=car_data[y2_metric],
                mode='lines+markers',
                name=f"{y2_metric}",
                line=dict(color=colors[1], dash='dash', width=2),
                marker=dict(size=4, symbol='diamond'),
                yaxis='y2',
                hovertemplate=f"<b>{car}</b><br>{y2_metric}: %{{y:.2f}}<br>Month: %{{x|%B %Y}}<extra></extra>"
            ))
        
        # Update layout with double y-axis
        layout_updates = {
            'title': f"{car} - Monthly Time Series Analysis",
            'xaxis': dict(title="Month"),
            'yaxis': dict(
                title=dict(text=y1_metric if y1_metric else "Value", font=dict(color=colors[0])),
                tickfont=dict(color=colors[0]),
                side='left'
            ),
            'height': 250,  # Reduced height
            'showlegend': True,
            'hovermode': 'x unified',
            'margin': dict(l=50, r=50, t=50, b=50)  # Compact margins
        }
        
        # Add second y-axis if we have 2 metrics
        if y2_metric:
            layout_updates['yaxis2'] = dict(
                title=dict(text=y2_metric, font=dict(color=colors[1])),
                tickfont=dict(color=colors[1]),
                anchor='x',
                overlaying='y',
                side='right'
            )
        
        fig.update_layout(**layout_updates)
        
        # Set y-axis limits for this car
        if y1_max > y1_min:
            y1_margin = (y1_max - y1_min) * 0.1
            fig.update_yaxes(range=[y1_min - y1_margin, y1_max + y1_margin])
        
        # Update second y-axis limits if it exists
        if y2_max > y2_min and y2_metric:
            y2_margin = (y2_max - y2_min) * 0.1
            fig.layout.yaxis2.update(range=[y2_min - y2_margin, y2_max + y2_margin])
        
        plots.append(fig)
    
    return plots

def main():
    # Header
    st.markdown('<h1 class="main-header">Car Usage Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    # Load data
    with st.spinner("🔄 Loading car usage data..."):
        df = load_data()
    
    if df is None:
        st.error("Failed to load data. Please check if 'last_mile_all.xlsx' is in the current directory.")
        return
    
    # Analyze data quality
    total_rows = len(df)
    total_cols = len(df.columns)
    missing_values = df.isnull().sum().sum()
    
    # Sidebar with tab selection
    st.sidebar.header("Dashboard Navigation")
    
    # Data overview in sidebar
    st.sidebar.markdown("### Data Overview")
    st.sidebar.metric("Total Records", f"{total_rows:,}")
    st.sidebar.metric("Total Columns", total_cols)
    st.sidebar.metric("Missing Values", f"{missing_values:,}")
    
    # Tab selection
    tab_selection = st.sidebar.selectbox(
        "Choose Analysis View:",
        [
            "Overview",
                    "Heatmap",
        "Metrics Table",
        "Top Performers",
        "Data Analysis",
        "Time Analysis",
        "Raw Data"
        ]
    )
    
    # Main content based on tab selection
    if tab_selection == "Overview":
        st.header("Data Overview")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Records", f"{total_rows:,}")
        
        with col2:
            st.metric("Total Columns", total_cols)
        
        with col3:
            st.metric("Missing Values", f"{missing_values:,}")
        
        with col4:
            unique_cars = df['EČV'].nunique() if 'EČV' in df.columns else 0
            st.metric("Unique Cars", unique_cars)
        
        # Data structure
        st.subheader("🔍 Data Structure Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**All Columns:**")
            for i, col in enumerate(df.columns, 1):
                st.write(f"{i}. {col}")
        
        with col2:
            st.write("**🎯 Identified Columns:**")
            if 'EČV' in df.columns:
                st.success(f"✅ Car ID: EČV")
            else:
                st.error("❌ Car ID column not found")
            
            if 'Dátum' in df.columns:
                st.info(f"📅 Date column: Dátum")
            else:
                st.warning("⚠️ No date column found")
            
            duration_cols = []
            for col in ['Dĺžka jazdy', 'Čas jazdy', 'Čas státia']:
                if col in df.columns:
                    duration_cols.append(col)
            
            if duration_cols:
                st.info(f"⏱️ Duration columns: {', '.join(duration_cols)}")
            else:
                st.warning("⚠️ No duration columns found")
        
        # Data quality insights
        st.subheader("🔍 Data Quality Insights")
        if missing_values > 0:
            missing_percentage = (missing_values / (total_rows * total_cols)) * 100
            st.warning(f"⚠️ Found {missing_values:,} missing values ({missing_percentage:.1f}% of data)")
        else:
            st.success("✅ No missing values found")
    
    elif tab_selection == "Heatmap":
        st.header("Car Usage Heatmap")
        st.markdown("### Comprehensive Daily Usage Analysis")
        
        # Calculate metrics
        car_metrics = calculate_daily_metrics(df)
        
        if car_metrics is not None:
            # Create heatmap
            fig = create_heatmap(car_metrics)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            
            # Heatmap explanation
            st.info("""
            **Heatmap Interpretation:**
            - **Rows**: Car IDs (EČV)
            - **Columns**: Different usage metrics
            - **Colors**: Normalized by column (0=min, 1=max)
            - **Darker colors** = Higher values
            - **Lighter colors** = Lower values
            """)
        else:
            st.error("Could not calculate metrics for heatmap")
    
    elif tab_selection == "Metrics Table":
        st.header("Car Usage Metrics Table")
        st.markdown("### Daily Usage Metrics by Car")
        
        # Calculate metrics
        car_metrics = calculate_daily_metrics(df)
        
        if car_metrics is not None:
            # Display metrics table
            st.dataframe(car_metrics, use_container_width=True)
            
            # Summary statistics
            st.subheader("Summary Statistics")
            numeric_metrics = car_metrics.select_dtypes(include=[np.number])
            summary_stats = numeric_metrics.describe()
            st.dataframe(summary_stats, use_container_width=True)
            
            # Download option
            st.subheader("💾 Export Data")
            csv = car_metrics.to_csv(index=False)
            st.download_button(
                label="📥 Download metrics as CSV",
                data=csv,
                file_name="car_usage_metrics.csv",
                mime="text/csv"
            )
        else:
            st.error("Could not calculate metrics")
    
    elif tab_selection == "Top Performers":
        st.header("Top Performing Cars")
        
        # Calculate metrics
        car_metrics = calculate_daily_metrics(df)
        
        if car_metrics is not None:
            # Top performers in different categories
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Most Active Cars")
                top_rides = car_metrics.nlargest(10, 'Total_Rides')[['Car_ID', 'Total_Rides']]
                st.dataframe(top_rides, use_container_width=True)
                
                # Bar chart for top rides
                fig = px.bar(
                    top_rides,
                    x='Car_ID',
                    y='Total_Rides',
                    title="Top 10 Cars by Total Rides"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("⚡ Highest Daily Usage")
                top_daily = car_metrics.nlargest(10, 'Rides_Per_Day_LastMonth')[['Car_ID', 'Rides_Per_Day_LastMonth']]
                st.dataframe(top_daily, use_container_width=True)
                
                # Bar chart for top daily usage
                fig = px.bar(
                    top_daily,
                    x='Car_ID',
                    y='Rides_Per_Day_LastMonth',
                    title="Top 10 Cars by Daily Rides (Last Month)"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Comparison chart
            st.subheader("Performance Comparison")
            comparison_data = car_metrics.head(15)  # Top 15 cars
            fig = px.bar(
                comparison_data,
                x='Car_ID',
                y=['Rides_Per_Day_LastMonth', 'Rides_Per_Day_LastYear'],
                title="Daily Rides Comparison - Top 15 Cars",
                barmode='group',
                labels={'value': 'Rides per Day', 'variable': 'Period'}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.error("Could not calculate metrics")
    
    elif tab_selection == "Time Analysis":
        st.header("Time Series Analysis")
        st.markdown("### Monthly Trends by Car and Metric")
        
        # Prepare time series data
        with st.spinner("Preparing time series data..."):
            monthly_data = prepare_time_series_data(df)
        
        if monthly_data is not None:
            # Sidebar controls for time analysis
            st.sidebar.markdown("### Time Analysis Controls")
            
            # Car selection (max 5)
            available_cars = sorted(monthly_data['Car_ID'].unique())
            selected_cars = st.sidebar.multiselect(
                "Select Cars (max 5):",
                available_cars,
                default=available_cars[:3] if len(available_cars) >= 3 else available_cars,
                max_selections=5
            )
            
            # Metric selection (max 2)
            available_metrics = ['Total_Rides', 'Driving_Minutes', 'Rides_Per_Day', 'Minutes_Per_Day']
            selected_metrics = st.sidebar.multiselect(
                "Select Metrics (max 2):",
                available_metrics,
                default=available_metrics[:2],
                max_selections=2
            )
            
            if selected_cars and selected_metrics:
                # Create time series plots
                plots = create_time_series_plot(monthly_data, selected_cars, selected_metrics)
                
                if plots and len(plots) > 0:
                    # Display each plot
                    for i, fig in enumerate(plots):
                        if fig is not None:
                            st.plotly_chart(fig, use_container_width=True)
                            
                            # Add minimal spacing between plots (except for the last one)
                            if i < len(plots) - 1:
                                st.markdown("<br>", unsafe_allow_html=True)
                    
                    # Show compact data summary
                    with st.expander("Monthly Data Summary (Last 6 months)", expanded=False):
                        summary_data = monthly_data[
                            (monthly_data['Car_ID'].isin(selected_cars)) & 
                            (monthly_data['Year_Month'].isin(monthly_data['Year_Month'].unique()[-6:]))  # Last 6 months
                        ]
                        st.dataframe(summary_data, use_container_width=True, height=200)
                else:
                    st.error("Could not create time series plots")
            else:
                st.info("Please select at least one car and one metric to view the time series analysis.")
        else:
            st.error("Could not prepare time series data")
    
    elif tab_selection == "Data Analysis":
        st.header("Advanced Data Analysis")
        
        # Data types and quality
        st.subheader("🔧 Data Types Information")
        dtype_info = pd.DataFrame({
            'Column': df.columns,
            'Data Type': df.dtypes,
            'Non-Null Count': df.count(),
            'Null Count': df.isnull().sum(),
            'Null Percentage': (df.isnull().sum() / len(df) * 100).round(2)
        })
        st.dataframe(dtype_info, use_container_width=True)
        
        # Missing values visualization
        if df.isnull().sum().sum() > 0:
            st.subheader("❌ Missing Values Analysis")
            missing_data = df.isnull().sum()
            missing_data = missing_data[missing_data > 0]
            
            if len(missing_data) > 0:
                fig = px.bar(
                    x=missing_data.index,
                    y=missing_data.values,
                    title="Missing Values by Column",
                    labels={'x': 'Columns', 'y': 'Missing Count'}
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Basic statistics for numerical columns
        st.subheader("Numerical Data Statistics")
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            st.dataframe(df[numeric_cols].describe(), use_container_width=True)
        else:
            st.info("No numerical columns found in the dataset.")
    
    elif tab_selection == "Raw Data":
        st.header("Raw Data Explorer")
        
        # Data preview
        st.subheader("Data Preview")
        
        # Row selector
        rows_to_show = st.slider("Number of rows to display:", 10, 1000, 100)
        st.dataframe(df.head(rows_to_show), use_container_width=True)
        
        # Data download
        st.subheader("💾 Export Raw Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download as CSV",
                data=csv,
                file_name="car_usage_raw_data.csv",
                mime="text/csv"
            )
        
        with col2:
            # Excel download
            try:
                output = pd.ExcelWriter('temp_data.xlsx', engine='openpyxl')
                df.to_excel(output, index=False, sheet_name='Car Usage Data')
                output.close()
                
                with open('temp_data.xlsx', 'rb') as f:
                    excel_data = f.read()
                
                st.download_button(
                    label="📥 Download as Excel",
                    data=excel_data,
                    file_name="car_usage_raw_data.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            except Exception as e:
                st.error(f"Could not create Excel file: {e}")

if __name__ == "__main__":
    main()
