import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime

data = pd.read_csv('nas_data.csv', index_col=0, parse_dates=True)
data.dropna(inplace=True)
print (data.tail())


# Indicator calculations
# RSI calculation
def indicators(data, window=21):
    # rsi calculations
    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    data['rsi'] = 100 - (100 / (1 + rs))
    # vwap calculation
    data['vwap'] = (data['Close'] * data['Volume']).cumsum() / data['Volume'].cumsum()
    std_dev = np.sqrt(((data['Close'] - data['vwap'])**2 * data['Volume']).cumsum())
    data['Upper2'] = data['vwap'] + (2 * std_dev)
    data['Lower2'] = data['vwap'] - (2 * std_dev)
    return data

data.to_csv('nas_indicators.csv')
print ('saved to csv')
