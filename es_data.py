import pandas as pd
import yfinance as yf 
from datetime import datetime

def get_stock_data(symbol = 'ES=F', interval = '15m', start_date = '2026-04-20' , end_date = datetime.now()):
    
    data = yf.download(symbol, interval=interval, start=start_date, end=end_date)
    
    data.index = data.index.tz_convert('America/Chicago')
    
    print(data.tail())
    return data
data = get_stock_data()
data.to_csv('es_data.csv')