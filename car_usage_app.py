import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="🚗 Car Usage Analytics Dashboard",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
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
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #f0f2f6;
        border-radius: 4px 4px 0px 0px;
        padding: 10px 16px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1f77b4;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and cache the car usage data"""
    try:
        df = pd.read_excel('last_mile_all.xlsx')
        return df
    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        return None

def create_metric_card(title, value, delta=None, delta_color="normal"):
    """Create a styled metric card"""
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{title}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

def analyze_data_quality(df):
    """Analyze data quality and return insights"""
    total_rows = len(df)
    total_cols = len(df.columns)
    missing_values = df.isnull().sum().sum()
    duplicate_rows = df.duplicated().sum()
    missing_percentage = (missing_values / (total_rows * total_cols)) * 100
    
    quality_score = max(0, 100 - missing_percentage - (duplicate_rows / total_rows) * 100)
    
    return {
        'total_rows': total_rows,
        'total_cols': total_cols,
        'missing_values': missing_values,
        'duplicate_rows': duplicate_rows,
        'missing_percentage': missing_percentage,
        'quality_score': quality_score
    }

def create_time_series_analysis(df, date_column):
    """Create time series analysis for date columns"""
    try:
        df_copy = df.copy()
        df_copy[date_column] = pd.to_datetime(df_copy[date_column], errors='coerce')
        df_clean = df_copy.dropna(subset=[date_column])
        
        if len(df_clean) == 0:
            return None, "No valid dates found"
        
        # Daily activity
        daily_counts = df_clean[date_column].dt.date.value_counts().sort_index()
        
        # Monthly activity
        monthly_counts = df_clean[date_column].dt.to_period('M').value_counts().sort_index()
        
        # Hourly activity (if time is available)
        hourly_counts = None
        if df_clean[date_column].dt.time.unique().size > 1:
            hourly_counts = df_clean[date_column].dt.hour.value_counts().sort_index()
        
        return {
            'daily': daily_counts,
            'monthly': monthly_counts,
            'hourly': hourly_counts
        }, None
        
    except Exception as e:
        return None, str(e)

def create_advanced_visualizations(df):
    """Create advanced visualizations based on data types"""
    visualizations = {}
    
    # Numerical columns analysis
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        # Correlation matrix
        corr_matrix = df[numeric_cols].corr()
        visualizations['correlation'] = corr_matrix
        
        # Distribution plots for each numerical column
        for col in numeric_cols[:5]:  # Limit to first 5
            visualizations[f'dist_{col}'] = df[col].dropna()
    
    # Categorical columns analysis
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns
    if len(categorical_cols) > 0:
        for col in categorical_cols[:5]:  # Limit to first 5
            value_counts = df[col].value_counts()
            visualizations[f'cat_{col}'] = value_counts
    
    return visualizations

def main():
    # Header
    st.markdown('<h1 class="main-header">🚗 Car Usage Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    # Load data
    with st.spinner("🔄 Loading car usage data..."):
        df = load_data()
    
    if df is None:
        st.error("❌ Failed to load data. Please check if 'last_mile_all.xlsx' is in the current directory.")
        return
    
    # Analyze data quality
    quality_metrics = analyze_data_quality(df)
    
    # Sidebar
    st.sidebar.header("📊 Dashboard Controls")
    
    # Data overview in sidebar
    st.sidebar.markdown("### 📋 Data Overview")
    st.sidebar.metric("📈 Total Records", f"{quality_metrics['total_rows']:,}")
    st.sidebar.metric("📊 Total Columns", quality_metrics['total_cols'])
    st.sidebar.metric("🎯 Data Quality Score", f"{quality_metrics['quality_score']:.1f}%")
    
    # Column selector
    st.sidebar.markdown("### 🔍 Column Explorer")
    selected_column = st.sidebar.selectbox("Select column to analyze:", df.columns)
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", "🔍 Data Analysis", "📈 Visualizations", "⏰ Time Analysis", "📋 Raw Data"
    ])
    
    with tab1:
        st.header("📊 Data Overview")
        
        # Key metrics in cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            create_metric_card("Total Records", f"{quality_metrics['total_rows']:,}")
        
        with col2:
            create_metric_card("Total Columns", quality_metrics['total_cols'])
        
        with col3:
            create_metric_card("Missing Values", f"{quality_metrics['missing_values']:,}")
        
        with col4:
            create_metric_card("Data Quality", f"{quality_metrics['quality_score']:.1f}%")
        
        # Data quality insights
        st.subheader("🔍 Data Quality Insights")
        
        if quality_metrics['missing_values'] > 0:
            st.warning(f"⚠️ Found {quality_metrics['missing_values']:,} missing values ({quality_metrics['missing_percentage']:.1f}% of data)")
        
        if quality_metrics['duplicate_rows'] > 0:
            st.warning(f"⚠️ Found {quality_metrics['duplicate_rows']:,} duplicate rows")
        
        if quality_metrics['quality_score'] >= 90:
            st.success("✅ Excellent data quality!")
        elif quality_metrics['quality_score'] >= 70:
            st.info("ℹ️ Good data quality with some issues")
        else:
            st.error("❌ Poor data quality - needs attention")
        
        # Data types summary
        st.subheader("📋 Data Structure")
        dtype_df = pd.DataFrame({
            'Column': df.columns,
            'Data Type': df.dtypes,
            'Non-Null Count': df.count(),
            'Null Count': df.isnull().sum(),
            'Null Percentage': (df.isnull().sum() / len(df) * 100).round(2)
        })
        st.dataframe(dtype_df, use_container_width=True)
    
    with tab2:
        st.header("🔍 Data Analysis")
        
        # Selected column analysis
        st.subheader(f"📊 Analysis of: {selected_column}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Column Information:**")
            st.write(f"- Data Type: {df[selected_column].dtype}")
            st.write(f"- Non-null values: {df[selected_column].count():,}")
            st.write(f"- Null values: {df[selected_column].isnull().sum():,}")
            
            if df[selected_column].dtype in ['object', 'category']:
                st.write(f"- Unique values: {df[selected_column].nunique():,}")
        
        with col2:
            if df[selected_column].dtype in ['int64', 'float64']:
                st.write("**Numerical Statistics:**")
                stats = df[selected_column].describe()
                st.dataframe(stats)
            else:
                st.write("**Categorical Statistics:**")
                value_counts = df[selected_column].value_counts()
                st.dataframe(value_counts.head(10))
        
        # Visual analysis of selected column
        st.subheader("📈 Visual Analysis")
        
        if df[selected_column].dtype in ['int64', 'float64']:
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.histogram(
                    df, 
                    x=selected_column,
                    title=f"Distribution of {selected_column}",
                    nbins=30,
                    color_discrete_sequence=['#1f77b4']
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.box(
                    df, 
                    y=selected_column,
                    title=f"Box Plot of {selected_column}",
                    color_discrete_sequence=['#ff7f0e']
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            # Categorical visualization
            value_counts = df[selected_column].value_counts().head(15)
            fig = px.bar(
                x=value_counts.index,
                y=value_counts.values,
                title=f"Top 15 values in {selected_column}",
                labels={'x': selected_column, 'y': 'Count'},
                color_discrete_sequence=['#2ca02c']
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.header("📈 Advanced Visualizations")
        
        # Auto-detect date columns
        date_cols = []
        for col in df.columns:
            if df[col].dtype == 'object':
                try:
                    pd.to_datetime(df[col].head(100))
                    date_cols.append(col)
                except:
                    continue
        
        # Time series analysis
        if date_cols:
            st.subheader("⏰ Time Series Analysis")
            selected_date_col = st.selectbox("Select date column for time analysis:", date_cols)
            
            if selected_date_col:
                time_data, error = create_time_series_analysis(df, selected_date_col)
                
                if time_data and not error:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Daily activity
                        fig = px.line(
                            x=time_data['daily'].index,
                            y=time_data['daily'].values,
                            title=f"Daily Activity - {selected_date_col}",
                            labels={'x': 'Date', 'y': 'Count'},
                            color_discrete_sequence=['#1f77b4']
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with col2:
                        # Monthly activity
                        fig = px.bar(
                            x=[str(x) for x in time_data['monthly'].index],
                            y=time_data['monthly'].values,
                            title=f"Monthly Activity - {selected_date_col}",
                            labels={'x': 'Month', 'y': 'Count'},
                            color_discrete_sequence=['#ff7f0e']
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Hourly activity if available
                    if time_data['hourly'] is not None:
                        fig = px.bar(
                            x=time_data['hourly'].index,
                            y=time_data['hourly'].values,
                            title=f"Hourly Activity - {selected_date_col}",
                            labels={'x': 'Hour', 'y': 'Count'},
                            color_discrete_sequence=['#2ca02c']
                        )
                        st.plotly_chart(fig, use_container_width=True)
                else:
                    st.error(f"Error in time series analysis: {error}")
        
        # Correlation analysis for numerical columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 1:
            st.subheader("🔗 Correlation Analysis")
            
            correlation_matrix = df[numeric_cols].corr()
            
            fig = px.imshow(
                correlation_matrix,
                title="Correlation Matrix",
                color_continuous_scale='RdBu',
                aspect='auto',
                text_auto=True
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Distribution plots for numerical columns
        if len(numeric_cols) > 0:
            st.subheader("📊 Distribution Analysis")
            
            selected_numeric = st.selectbox("Select numerical column for distribution:", numeric_cols)
            
            if selected_numeric:
                col1, col2 = st.columns(2)
                
                with col1:
                    fig = px.histogram(
                        df, 
                        x=selected_numeric,
                        title=f"Distribution of {selected_numeric}",
                        nbins=30,
                        color_discrete_sequence=['#1f77b4']
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    fig = px.box(
                        df, 
                        y=selected_numeric,
                        title=f"Box Plot of {selected_numeric}",
                        color_discrete_sequence=['#ff7f0e']
                    )
                    st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.header("⏰ Time Analysis")
        
        if date_cols:
            st.info(f"📅 Found {len(date_cols)} potential date columns: {', '.join(date_cols)}")
            
            for date_col in date_cols[:3]:  # Show analysis for first 3 date columns
                st.subheader(f"📊 Analysis for: {date_col}")
                
                time_data, error = create_time_series_analysis(df, date_col)
                
                if time_data and not error:
                    # Summary statistics
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Total Records", len(time_data['daily']))
                    
                    with col2:
                        st.metric("Date Range", f"{time_data['daily'].index.min()} to {time_data['daily'].index.max()}")
                    
                    with col3:
                        st.metric("Peak Day", time_data['daily'].idxmax())
                    
                    # Time series plot
                    fig = px.line(
                        x=time_data['daily'].index,
                        y=time_data['daily'].values,
                        title=f"Daily Activity Trend - {date_col}",
                        labels={'x': 'Date', 'y': 'Activity Count'},
                        color_discrete_sequence=['#1f77b4']
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.error(f"Could not analyze {date_col}: {error}")
        else:
            st.warning("⚠️ No date columns detected. Time analysis requires date/time columns.")
    
    with tab5:
        st.header("📋 Raw Data Explorer")
        
        # Data preview
        st.subheader("📊 Data Preview")
        
        # Row selector
        rows_to_show = st.slider("Number of rows to display:", 10, 1000, 100)
        st.dataframe(df.head(rows_to_show), use_container_width=True)
        
        # Data download
        st.subheader("💾 Export Data")
        
        col1, col2 = st.columns(2)
        
        with col1:
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download as CSV",
                data=csv,
                file_name="car_usage_data.csv",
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
                    file_name="car_usage_data.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            except Exception as e:
                st.error(f"Could not create Excel file: {e}")
        
        # Data statistics
        st.subheader("📈 Data Statistics")
        st.dataframe(df.describe(include='all'), use_container_width=True)

if __name__ == "__main__":
    main()
