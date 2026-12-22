import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import yfinance as yf
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

data = pd.read_csv('nas_data.csv', index_col=0, parse_dates=True)
data.dropna(inplace=True)

fig, ax = plt.subplots(figsize=(15, 8))

ax.plot(data.index, data['Close'], linewidth=1)

ax.set_title('NASDAQ Futures (NQ)')
ax.set_xlabel('Date')
ax.set_ylabel('Price')

ax.xaxis.set_major_locator(mdates.AutoDateLocator(minticks=6, maxticks=12))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))

ax.grid(True, alpha=0.3)

fig.autofmt_xdate()
plt.tight_layout()
plt.show()