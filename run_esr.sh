#!/bin/bash

# Ethereum Staking ESR Curve Launcher
# This script runs the ESR curve builder with proper error handling

echo "🚀 Launching Ethereum Staking ESR Curve Builder..."
echo "=================================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed or not in PATH"
    echo "Please install Python 3 and try again"
    exit 1
fi

# Check if required packages are installed
echo "🔍 Checking dependencies..."
python3 test_installation.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Dependencies verified. Starting ESR curve generation..."
    echo ""
    
    # Run the main script
    python3 ethereum_staking_esr_curve.py
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "🎉 ESR curve generation completed successfully!"
        echo "📊 Check the generated files:"
        echo "   - esr_curve_comprehensive.png"
        echo "   - esr_comparison.png"
        echo "   - esr_summary_ethereum_staking.csv"
        echo "   - forecast_ethereum_staking.csv"
    else
        echo ""
        echo "❌ ESR curve generation failed. Check the error messages above."
        exit 1
    fi
else
    echo ""
    echo "❌ Dependency check failed. Please install missing packages:"
    echo "   pip install -r requirements.txt"
    exit 1
fi
