"""
E-commerce Analytics End-to-End Project
---------------------------------------
This script performs complete data analysis on an e-commerce dataset using Python.
It also prepares **dashboard-ready datasets** for Power BI and Tableau.

Steps:
1. Data loading (synthetic or from CSV/Excel).
2. Data cleaning and preprocessing.
3. Exploratory Data Analysis (KPIs, trends, segmentation).
4. Visualization (Matplotlib, Seaborn).
5. Advanced analytics: RFM Segmentation, CLV estimation, simple forecasting.
6. Export of results and **dashboard datasets** for Power BI/Tableau.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import argparse
import os
from datetime import datetime, timedelta

# ----------------------------
# Synthetic Data Generator
# ----------------------------
def generate_synthetic_data(n=5000):
    np.random.seed(42)
    start_date = datetime(2022, 1, 1)
    data = {
        'OrderID': np.arange(1, n+1),
        'CustomerID': np.random.randint(1000, 2000, n),
        'OrderDate': [start_date + timedelta(days=np.random.randint(0, 730)) for _ in range(n)],
        'Category': np.random.choice(['Electronics', 'Clothing', 'Home', 'Books'], n),
        'Region': np.random.choice(['North', 'South', 'East', 'West'], n),
        'Quantity': np.random.randint(1, 5, n),
        'UnitPrice': np.random.randint(10, 500, n)
    }
    df = pd.DataFrame(data)
    df['Sales'] = df['Quantity'] * df['UnitPrice']
    return df

# ----------------------------
# Data Cleaning
# ----------------------------
def clean_data(df):
    df = df.drop_duplicates()
    df = df.dropna()
    df['OrderDate'] = pd.to_datetime(df['OrderDate'])
    return df

# ----------------------------
# KPIs Calculation
# ----------------------------
def calculate_kpis(df):
    kpis = {
        'TotalRevenue': df['Sales'].sum(),
        'TotalOrders': df['OrderID'].nunique(),
        'TotalCustomers': df['CustomerID'].nunique(),
        'AvgOrderValue': df.groupby('OrderID')['Sales'].sum().mean(),
    }
    return kpis

# ----------------------------
# RFM Segmentation
# ----------------------------
def rfm_segmentation(df):
    snapshot_date = df['OrderDate'].max() + timedelta(days=1)
    rfm = df.groupby('CustomerID').agg({
        'OrderDate': lambda x: (snapshot_date - x.max()).days,
        'OrderID': 'count',
        'Sales': 'sum'}).reset_index()
    rfm.columns = ['CustomerID', 'Recency', 'Frequency', 'Monetary']
    return rfm

# ----------------------------
# CLV Estimation
# ----------------------------
def calculate_clv(rfm):
    rfm['CLV'] = rfm['Frequency'] * rfm['Monetary'] / (rfm['Recency']+1)
    return rfm

# ----------------------------
# Forecasting (Simple)
# ----------------------------
def simple_forecast(df):
    monthly = df.set_index('OrderDate').resample('ME')['Sales'].sum()
    forecast = pd.DataFrame({
        'Month': monthly.index,
        'Sales': monthly.values
    })
    forecast['Forecast'] = forecast['Sales'].rolling(3, min_periods=1).mean()
    return forecast

# ----------------------------
# Visualizations
# ----------------------------
def create_plots(df, output_dir):
    plt.figure(figsize=(10,6))
    df.groupby(df['OrderDate'].dt.to_period('M'))['Sales'].sum().plot()
    plt.title('Monthly Revenue Trend')
    plt.ylabel('Revenue')
    plt.savefig(os.path.join(output_dir, 'monthly_revenue.png'))
    plt.close()

    plt.figure(figsize=(8,6))
    sns.barplot(x='Category', y='Sales', data=df, estimator=sum)
    plt.title('Sales by Category')
    plt.savefig(os.path.join(output_dir, 'category_sales.png'))
    plt.close()

# ----------------------------
# Main
# ----------------------------
def main(input_file=None):
    output_dir = "outputs"
    os.makedirs(output_dir, exist_ok=True)

    if input_file:
        df = pd.read_csv(input_file) if input_file.endswith('.csv') else pd.read_excel(input_file)
    else:
        df = generate_synthetic_data()

    df = clean_data(df)

    # KPIs
    kpis = calculate_kpis(df)
    pd.DataFrame([kpis]).to_csv(os.path.join(output_dir, 'kpis.csv'), index=False)

    # RFM + CLV
    rfm = rfm_segmentation(df)
    rfm = calculate_clv(rfm)
    rfm.to_csv(os.path.join(output_dir, 'rfm_clv.csv'), index=False)

    # Forecast
    forecast = simple_forecast(df)
    forecast.to_csv(os.path.join(output_dir, 'forecast.csv'), index=False)

    # Plots
    create_plots(df, output_dir)

    # Dashboard-ready datasets for Power BI/Tableau
    df.to_csv(os.path.join(output_dir, 'cleaned_data.csv'), index=False)
    df.groupby(['Region','Category']).agg({'Sales':'sum'}).reset_index().to_csv(os.path.join(output_dir, 'sales_by_region_category.csv'), index=False)
    df.groupby(['OrderDate']).agg({'Sales':'sum'}).reset_index().to_csv(os.path.join(output_dir, 'sales_trend.csv'), index=False)

    print("Analysis complete. Results and dashboard datasets saved in 'outputs/' folder.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=str, help='Path to input CSV/Excel file', default=None)
    args = parser.parse_args()
    main(args.input)
