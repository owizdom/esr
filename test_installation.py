#!/usr/bin/env python3
"""
Test script to verify all required packages are properly installed.
Run this before running the main ESR curve script.
"""

def test_imports():
    """Test that all required packages can be imported."""
    try:
        import requests
        print("✓ requests imported successfully")
    except ImportError as e:
        print(f"✗ requests import failed: {e}")
        return False
    
    try:
        import pandas as pd
        print("✓ pandas imported successfully")
    except ImportError as e:
        print(f"✗ pandas import failed: {e}")
        return False
    
    try:
        import numpy as np
        print("✓ numpy imported successfully")
    except ImportError as e:
        print(f"✗ numpy import failed: {e}")
        return False
    
    try:
        from statsmodels.tsa.statespace.sarimax import SARIMAX
        print("✓ statsmodels SARIMAX imported successfully")
    except ImportError as e:
        print(f"✗ statsmodels SARIMAX import failed: {e}")
        return False
    
    try:
        from statsmodels.tsa.holtwinters import ExponentialSmoothing
        print("✓ statsmodels ExponentialSmoothing imported successfully")
    except ImportError as e:
        print(f"✗ statsmodels ExponentialSmoothing import failed: {e}")
        return False
    
    try:
        import matplotlib.pyplot as plt
        print("✓ matplotlib imported successfully")
    except ImportError as e:
        print(f"✗ matplotlib import failed: {e}")
        return False
    
    try:
        import seaborn as sns
        print("✓ seaborn imported successfully")
    except ImportError as e:
        print(f"✗ seaborn import failed: {e}")
        return False
    
    return True

def test_api_connection():
    """Test basic API connectivity to Beaconcha."""
    try:
        import requests
        url = "https://beaconcha.in/api/v1/epoch/latest"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            print("✓ Beaconcha API connection successful")
            return True
        else:
            print(f"✗ Beaconcha API returned status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Beaconcha API connection failed: {e}")
        return False

def main():
    """Run all tests."""
    print("Testing ESR Curve Script Dependencies")
    print("=" * 40)
    
    # Test imports
    print("\n1. Testing package imports...")
    imports_ok = test_imports()
    
    # Test API connection
    print("\n2. Testing API connectivity...")
    api_ok = test_api_connection()
    
    # Summary
    print("\n" + "=" * 40)
    if imports_ok and api_ok:
        print("✓ All tests passed! You can run the ESR curve script.")
        print("\nTo run the main script:")
        print("python ethereum_staking_esr_curve.py")
    else:
        print("✗ Some tests failed. Please fix the issues before running the main script.")
        if not imports_ok:
            print("\nTo install missing packages:")
            print("pip install -r requirements.txt")
        if not api_ok:
            print("\nCheck your internet connection and try again later.")

if __name__ == "__main__":
    main()












