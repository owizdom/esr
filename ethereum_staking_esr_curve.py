#!/usr/bin/env python3
"""
Ethereum Staking ESR Curve Builder (Beaconcha API)
-------------------------------------------------
Fetches network-wide ETH staking APR from Beaconcha API and builds ESR curve.

This script solves the DeFi problem of converting variable staking rates to fixed rates
by creating a complete yield curve for Ethereum staking through DOR (Decentralized
Oracle Rate) predictions.

Requirements:
    pip install requests pandas statsmodels matplotlib seaborn numpy
"""

import requests
import pandas as pd
import numpy as np
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import matplotlib.pyplot as plt
import seaborn as sns
import time
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set style for better-looking plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

# -----------------------
# Configuration
# -----------------------
BEACONCHA_BASE_URL = "https://beaconcha.in/api/v1"
EPOCHS_PER_DAY = 225  # Approximate number of epochs per day
RATE_LIMIT_DELAY = 1  # Seconds between API calls to avoid rate limits
DEFAULT_FORECAST_DAYS = 365
DEFAULT_HISTORY_DAYS = 90

# -----------------------
# Fetch Beaconcha Epoch Balances and Compute APR
# -----------------------
def fetch_beacon_apr_history(days: int = DEFAULT_HISTORY_DAYS):
    """
    Fetches total validator balances for approximately the last `days` days by sampling one epoch per day.
    Calculates approximate APR per day based on balance differences.
    Returns a Pandas Series indexed by date.
    """
    try:
        # Get latest epoch
        latest_epoch_url = f"{BEACONCHA_BASE_URL}/epoch/latest"
        resp = requests.get(latest_epoch_url, timeout=15)
        resp.raise_for_status()
        latest_epoch = resp.json()["data"]["epoch"]
        
        print(f"Latest epoch: {latest_epoch}")
        print(f"Fetching balances for last {days} days from Beaconcha API...")
        
        balances = []
        dates = []
        successful_fetches = 0
        
        for i in range(days):
            epoch = latest_epoch - i * EPOCHS_PER_DAY
            if epoch < 0:
                break
                
            url = f"{BEACONCHA_BASE_URL}/epoch/{epoch}"
            
            try:
                r = requests.get(url, timeout=15)
                r.raise_for_status()
                data = r.json()["data"]
                
                # Convert balance from Gwei to ETH (1 ETH = 10^9 Gwei)
                balance_eth = int(data["totalvalidatorbalance"]) / 1e9
                balances.append(balance_eth)
                dates.append(pd.to_datetime(data["ts"]))
                successful_fetches += 1
                
                if successful_fetches % 10 == 0:
                    print(f"  Fetched {successful_fetches} epochs...")
                
                time.sleep(RATE_LIMIT_DELAY)
                
            except Exception as e:
                print(f"  Warning: Failed to fetch epoch {epoch}: {e}")
                continue
        
        if successful_fetches < 7:
            raise ValueError("Insufficient data fetched to build reliable model")
        
        print(f"Successfully fetched {successful_fetches} epochs")
        
        # Create series and sort by date
        balances_series = pd.Series(balances, index=dates).sort_index()
        
        # Compute approximate per-day rewards as difference in total balance
        rewards = balances_series.diff().fillna(0)
        
        # Calculate APR: (daily_reward * 365) / total_balance
        apr_series = (rewards * 365) / balances_series
        apr_series = apr_series.clip(lower=0.0)
        
        # Ensure frequency is set to daily and forward fill any missing values
        apr_series = apr_series.asfreq('D').fillna(method='ffill')
        
        # Remove outliers (values beyond 3 standard deviations)
        mean_apr = apr_series.mean()
        std_apr = apr_series.std()
        apr_series = apr_series.clip(
            lower=mean_apr - 3*std_apr,
            upper=mean_apr + 3*std_apr
        )
        
        return apr_series
        
    except Exception as e:
        print(f"Error fetching data: {e}")
        raise

# -----------------------
# Build ESR Curve Using Multiple Forecasting Models
# -----------------------
def build_esr_curve(series: pd.Series, forecast_days: int = DEFAULT_FORECAST_DAYS):
    """
    Fit multiple models to APR series and forecast future rates.
    Returns forecast series and ESR points for various horizons.
    """
    print("Building ESR curve using multiple forecasting models...")
    
    # Model 1: SARIMAX
    try:
        print("  Fitting SARIMAX model...")
        sarimax_model = SARIMAX(
            series, 
            order=(1, 1, 1), 
            seasonal_order=(1, 1, 1, 7),  # Weekly seasonality
            trend="c", 
            enforce_stationarity=False, 
            enforce_invertibility=False
        )
        sarimax_res = sarimax_model.fit(disp=False)
        sarimax_forecast = sarimax_res.get_forecast(steps=forecast_days)
        sarimax_mean = pd.Series(
            sarimax_forecast.predicted_mean,
            index=pd.date_range(
                series.index[-1] + pd.Timedelta(days=1),
                periods=forecast_days, 
                freq="D"
            )
        )
        sarimax_mean = sarimax_mean.clip(lower=0.0)
    except Exception as e:
        print(f"  SARIMAX failed: {e}, using fallback")
        sarimax_mean = pd.Series([series.mean()] * forecast_days, 
                                index=pd.date_range(
                                    series.index[-1] + pd.Timedelta(days=1),
                                    periods=forecast_days, 
                                    freq="D"
                                ))
    
    # Model 2: Exponential Smoothing
    try:
        print("  Fitting Exponential Smoothing model...")
        es_model = ExponentialSmoothing(
            series, 
            trend='add', 
            seasonal='add', 
            seasonal_periods=7
        )
        es_fitted = es_model.fit()
        es_forecast = es_fitted.forecast(forecast_days)
        es_forecast = es_forecast.clip(lower=0.0)
    except Exception as e:
        print(f"  Exponential Smoothing failed: {e}, using fallback")
        es_forecast = pd.Series([series.mean()] * forecast_days)
    
    # Combine models (ensemble approach)
    combined_forecast = (sarimax_mean + es_forecast) / 2
    combined_forecast = combined_forecast.clip(lower=0.0)
    
    # Calculate ESR points for various horizons
    horizons = [1, 7, 30, 90, 180, 365]
    esr_points = {}
    
    for horizon in horizons:
        if horizon <= forecast_days:
            # Use actual forecasted values
            horizon_data = combined_forecast.iloc[:horizon]
        else:
            # For horizons beyond forecast, use the last forecasted value
            horizon_data = pd.Series([combined_forecast.iloc[-1]] * horizon)
        
        esr_points[horizon] = float(horizon_data.mean())
    
    return combined_forecast, esr_points, sarimax_mean, es_forecast

# -----------------------
# Plotting Functions
# -----------------------
def plot_esr_curve(historical_series, forecast_series, esr_points, 
                   sarimax_forecast, es_forecast, save_path="esr_curve.png"):
    """
    Create comprehensive visualization of the ESR curve.
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 12))
    
    # Plot 1: Historical and Forecasted APR
    ax1.plot(historical_series.index, historical_series.values * 100, 
             label="Historical APR", linewidth=2, color='blue', alpha=0.8)
    ax1.plot(forecast_series.index, forecast_series.values * 100, 
             label="Combined Forecast", linewidth=2, color='red')
    ax1.plot(sarimax_forecast.index, sarimax_forecast.values * 100, 
             label="SARIMAX Forecast", linewidth=1, color='orange', alpha=0.7)
    ax1.plot(es_forecast.index, es_forecast.values * 100, 
             label="Exponential Smoothing", linewidth=1, color='green', alpha=0.7)
    
    # Add ESR horizon lines
    colors = ['green', 'blue', 'red', 'purple', 'brown', 'black']
    for i, (horizon, rate) in enumerate(esr_points.items()):
        color = colors[i % len(colors)]
        ax1.axhline(rate * 100, color=color, linestyle='--', alpha=0.8,
                    label=f"{horizon}d ESR: {rate:.4%}")
    
    ax1.set_title("Ethereum Staking ESR Curve - Historical and Forecasted APR", 
                   fontsize=16, fontweight='bold')
    ax1.set_ylabel("Expected Staking APR (%)", fontsize=12)
    ax1.set_xlabel("Date", fontsize=12)
    ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(bottom=0)
    
    # Plot 2: ESR Curve (Term Structure)
    horizons = list(esr_points.keys())
    rates = [esr_points[h] * 100 for h in horizons]
    
    bars = ax2.bar(horizons, rates, color=colors[:len(horizons)], alpha=0.7)
    ax2.set_title("ESR Term Structure - Fixed Rate for Different Maturities", 
                   fontsize=16, fontweight='bold')
    ax2.set_xlabel("Maturity (Days)", fontsize=12)
    ax2.set_ylabel("Fixed Rate (%)", fontsize=12)
    ax2.grid(True, alpha=0.3)
    
    # Add value labels on bars
    for bar, rate in zip(bars, rates):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{rate:.3f}%', ha='center', va='bottom', fontweight='bold')
    
    # Add current market context
    current_apr = historical_series.iloc[-1] * 100
    ax2.axhline(current_apr, color='red', linestyle='-', alpha=0.8, 
                label=f'Current Variable Rate: {current_apr:.3f}%')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    print(f"\nSaved ESR curve chart as {save_path}")
    
    return fig

def plot_esr_comparison(esr_points, save_path="esr_comparison.png"):
    """
    Create a focused comparison of ESR rates vs traditional fixed income.
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    horizons = list(esr_points.keys())
    rates = [esr_points[h] * 100 for h in horizons]
    
    # Create bar chart
    bars = ax.bar(horizons, rates, color='skyblue', alpha=0.8, edgecolor='navy')
    
    # Add value labels
    for bar, rate in zip(bars, rates):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{rate:.3f}%', ha='center', va='bottom', fontweight='bold')
    
    ax.set_title("Ethereum Staking ESR Curve - Fixed Rate Maturities", 
                 fontsize=16, fontweight='bold')
    ax.set_xlabel("Maturity (Days)", fontsize=12)
    ax.set_ylabel("Fixed Rate (%)", fontsize=12)
    ax.grid(True, alpha=0.3)
    
    # Add context about DeFi vs TradFi
    ax.text(0.02, 0.98, 
            "ESR converts variable staking yields to fixed rates,\n"
            "enabling DeFi derivatives similar to traditional bonds",
            transform=ax.transAxes, fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.7))
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    print(f"Saved ESR comparison chart as {save_path}")
    
    return fig

# -----------------------
# Data Export Functions
# -----------------------
def export_esr_data(esr_points, forecast_series, filename="esr_data.csv"):
    """
    Export ESR data to CSV for further analysis.
    """
    # Create ESR summary
    esr_summary = pd.DataFrame([
        {"Maturity_Days": horizon, "Fixed_Rate": rate, "Fixed_Rate_Percent": rate * 100}
        for horizon, rate in esr_points.items()
    ])
    
    # Create forecast data
    forecast_df = pd.DataFrame({
        "Date": forecast_series.index,
        "Forecasted_APR": forecast_series.values,
        "Forecasted_APR_Percent": forecast_series.values * 100
    })
    
    # Export both to CSV
    esr_summary.to_csv(f"esr_summary_{filename}", index=False)
    forecast_df.to_csv(f"forecast_{filename}", index=False)
    
    print(f"Exported ESR summary to esr_summary_{filename}")
    print(f"Exported forecast data to forecast_{filename}")
    
    return esr_summary, forecast_df

# -----------------------
# Main Execution
# -----------------------
def main():
    """
    Main function to execute the ESR curve building process.
    """
    print("=" * 60)
    print("ETHEREUM STAKING ESR CURVE BUILDER")
    print("=" * 60)
    print("Building yield curve for Ethereum staking rates...")
    print("This enables DeFi derivatives similar to traditional fixed income.\n")
    
    try:
        # Fetch historical APR data
        print("Step 1: Fetching historical staking APR data...")
        apr_series = fetch_beacon_apr_history(days=DEFAULT_HISTORY_DAYS)
        
        print(f"Historical data range: {apr_series.index[0].date()} to {apr_series.index[-1].date()}")
        print(f"Current APR: {apr_series.iloc[-1]:.4%}")
        print(f"Average APR: {apr_series.mean():.4%}")
        print(f"APR volatility: {apr_series.std():.4%}")
        
        # Build ESR curve
        print("\nStep 2: Building ESR curve...")
        forecast_series, esr_points, sarimax_forecast, es_forecast = build_esr_curve(apr_series)
        
        # Display ESR results
        print("\n" + "=" * 50)
        print("ESR HEADLINE RATES")
        print("=" * 50)
        for horizon in sorted(esr_points.keys()):
            rate = esr_points[horizon]
            print(f"ESR {horizon:3d}d: {rate:.4%} ({rate*100:.3f}%)")
        
        # Calculate key metrics
        current_apr = apr_series.iloc[-1]
        esr_1d = esr_points[1]
        esr_30d = esr_points[30]
        esr_365d = esr_points[365]
        
        print(f"\nKey Metrics:")
        print(f"Current Variable Rate: {current_apr:.4%}")
        print(f"1-day Fixed Rate:     {esr_1d:.4%}")
        print(f"30-day Fixed Rate:    {esr_30d:.4%}")
        print(f"1-year Fixed Rate:    {esr_365d:.4%}")
        
        # Create visualizations
        print("\nStep 3: Creating visualizations...")
        plot_esr_curve(apr_series, forecast_series, esr_points, 
                       sarimax_forecast, es_forecast, "esr_curve_comprehensive.png")
        plot_esr_comparison(esr_points, "esr_comparison.png")
        
        # Export data
        print("\nStep 4: Exporting data...")
        export_esr_data(esr_points, forecast_series, "ethereum_staking.csv")
        
        print("\n" + "=" * 60)
        print("ESR CURVE BUILDING COMPLETE!")
        print("=" * 60)
        print("The ESR curve enables:")
        print("• Fixed-rate staking derivatives")
        print("• Yield curve trading strategies")
        print("• Risk management for stakers")
        print("• DeFi products similar to traditional bonds")
        print("\nFiles generated:")
        print("• esr_curve_comprehensive.png - Full analysis")
        print("• esr_comparison.png - Term structure")
        print("• esr_summary_ethereum_staking.csv - ESR rates")
        print("• forecast_ethereum_staking.csv - Forecast data")
        
    except Exception as e:
        print(f"\nError in main execution: {e}")
        raise

if __name__ == "__main__":
    main()
