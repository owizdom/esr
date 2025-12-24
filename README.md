# Ethereum Staking ESR Curve Builder

This script builds the Ethereum Staking ESR (Expected Staking Rate) curve by fetching network-wide staking APR data from the Beaconcha API and applying advanced forecasting models to convert variable staking yields into fixed rates for various maturities.

## What is the ESR Curve?

The **ESR (Expected Staking Rate) curve** solves a critical DeFi problem: converting variable Ethereum staking yields into fixed rates. Currently, Ethereum staking has over $100 billion in deposits but lacks derivatives to convert variable rates to fixed rates, similar to traditional finance's variable rate bonds.

The ESR curve creates a complete yield curve for Ethereum staking by:
- Synthesizing rate predictions for various maturities
- Enabling fixed-rate staking derivatives
- Creating DeFi products similar to traditional fixed income
- Providing risk management tools for stakers

## Features

- **Real-time Data**: Fetches live staking data from Beaconcha API
- **Advanced Forecasting**: Uses SARIMAX and Exponential Smoothing models
- **Multiple Maturities**: Provides fixed rates for 1, 7, 30, 90, 180, and 365 days
- **Professional Visualizations**: Creates comprehensive charts and term structure plots
- **Data Export**: Exports results to CSV for further analysis
- **Robust Error Handling**: Gracefully handles API failures and data issues

## Installation

1. **Clone or download** the script files
2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

Run the script directly:
```bash
python ethereum_staking_esr_curve.py
```

### What the Script Does

1. **Fetches Historical Data**: Retrieves 90 days of Ethereum staking APR data from Beaconcha
2. **Builds Forecasting Models**: Applies SARIMAX and Exponential Smoothing to predict future rates
3. **Generates ESR Curve**: Creates fixed rates for various maturities (1d, 7d, 30d, 90d, 180d, 365d)
4. **Creates Visualizations**: Generates comprehensive charts showing historical data, forecasts, and term structure
5. **Exports Data**: Saves results to CSV files for further analysis

### Output Files

The script generates several output files:

- **`esr_curve_comprehensive.png`**: Full analysis showing historical APR, forecasts, and ESR rates
- **`esr_comparison.png`**: Term structure comparison of fixed rates vs current variable rate
- **`esr_summary_ethereum_staking.csv`**: Summary of ESR rates for all maturities
- **`forecast_ethereum_staking.csv`**: Detailed forecast data for further analysis

## Configuration

You can modify these parameters in the script:

```python
DEFAULT_FORECAST_DAYS = 365    # How many days to forecast
DEFAULT_HISTORY_DAYS = 90      # How many days of historical data to fetch
RATE_LIMIT_DELAY = 1           # Seconds between API calls
```

## API Rate Limits

The script respects Beaconcha API rate limits by:
- Adding 1-second delays between requests
- Handling API failures gracefully
- Continuing with partial data if some epochs fail to fetch

## Understanding the Results

### ESR Rates
- **1-day ESR**: Short-term fixed rate for immediate staking
- **7-day ESR**: Weekly fixed rate for short-term strategies
- **30-day ESR**: Monthly fixed rate for medium-term planning
- **90-day ESR**: Quarterly fixed rate for longer strategies
- **180-day ESR**: Semi-annual fixed rate
- **365-day ESR**: Annual fixed rate for long-term planning

### Key Metrics
- **Current Variable Rate**: Today's actual staking APR
- **Fixed Rates**: Predicted fixed rates for each maturity
- **Volatility**: Historical APR standard deviation
- **Trend**: Direction of rate changes over time

## Use Cases

### For Stakers
- **Risk Management**: Lock in rates before they potentially decrease
- **Yield Optimization**: Choose optimal staking duration
- **Portfolio Planning**: Balance variable vs fixed rate exposure

### For DeFi Protocols
- **Derivative Products**: Create fixed-rate staking instruments
- **Yield Farming**: Optimize strategies based on rate predictions
- **Risk Hedging**: Offer products that hedge rate volatility

### For Traders
- **Yield Curve Trading**: Trade based on rate differentials
- **Arbitrage Opportunities**: Exploit rate discrepancies
- **Market Making**: Provide liquidity for rate-based products

## Technical Details

### Forecasting Models

1. **SARIMAX**: Seasonal AutoRegressive Integrated Moving Average with eXogenous factors
   - Handles seasonality and trends
   - Accounts for weekly patterns in staking behavior

2. **Exponential Smoothing**: Holt-Winters method
   - Captures trend and seasonal components
   - Provides robust baseline forecasts

3. **Ensemble Approach**: Combines both models for better accuracy

### Data Processing

- **Outlier Removal**: Filters extreme values beyond 3 standard deviations
- **Missing Data Handling**: Forward-fills gaps in time series
- **Balance Conversion**: Converts Gwei balances to ETH for accurate calculations

## Troubleshooting

### Common Issues

1. **API Rate Limits**: If you get rate limit errors, increase `RATE_LIMIT_DELAY`
2. **Insufficient Data**: Ensure you have at least 7 days of historical data
3. **Model Fitting Errors**: The script includes fallback methods if models fail

### Performance Tips

- Use fewer historical days for faster execution
- Reduce forecast days for quicker results
- Run during off-peak hours to avoid API congestion

## Contributing

Feel free to improve the script by:
- Adding new forecasting models
- Improving error handling
- Enhancing visualizations
- Adding new data sources

## License

This script is provided as-is for educational and research purposes.

## Disclaimer

This script provides predictions based on historical data and statistical models. Past performance does not guarantee future results. Always conduct your own research and consider multiple data sources before making financial decisions.












