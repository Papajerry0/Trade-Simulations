import pandas as pd
import numpy as np
from datetime import datetime

data = pd.read_csv('nas_indicators.csv', index_col=0)

for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
    data[col] = pd.to_numeric(data[col], errors='coerce')

data.index = pd.to_datetime(data.index, errors='coerce')
data.dropna(inplace=True)

def add_indicators(df):

    delta = df['Close'].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))

    ma = df['Close'].rolling(20).mean()
    std = df['Close'].rolling(20).std()
    df['Upper2'] = ma + (2 * std)
    df['Lower2'] = ma - (2 * std)

    df.dropna(inplace=True)
    return df


data = add_indicators(data)


def signals(df):
    trades = []

    for i in range(1, len(df)):
        if df['Close'].iloc[i] > df['Upper2'].iloc[i] and df['rsi'].iloc[i] > 70:
            trades.append(('Sell', df.index[i], df['Close'].iloc[i]))

        elif df['Close'].iloc[i] < df['Lower2'].iloc[i] and df['rsi'].iloc[i] < 30:
            trades.append(('Buy', df.index[i], df['Close'].iloc[i]))

    return trades


def simulation(trades):

    wins = 0
    total_time = pd.Timedelta(0)
    print("What is your trading capital? \nIn USD: $5,000: $10,000: $20,000: $50,000: \nEnter in whole numbers Ex: 5000, 10000 ")
    equity = float(input())
    starting_equity = equity
    leverage = 15

    returns = []
    in_position = False

    df = data.copy()

    i = 0

    pip_size = 1
    stop_distance = 25 * pip_size

    while i < len(trades):

        if in_position:
            i += 1
            continue

        trade = trades[i]
        in_position = True

        entry_time = trade[1]
        entry_price = trade[2]
        trade_type = trade[0].lower()

        entry_index = df.index.get_loc(entry_time)

        hold_period = 2
        exit_index = entry_index + hold_period

        if exit_index >= len(df):
            exit_index = len(df) - 1

        for j in range(entry_index + 1, exit_index + 1):

            price = df['Close'].iloc[j]

            if trade_type == 'buy' and price <= entry_price - stop_distance:
                exit_index = j
                break

            if trade_type == 'sell' and price >= entry_price + stop_distance:
                exit_index = j
                break

        exit_price = df['Close'].iloc[exit_index]
        exit_time = df.index[exit_index]

        total_time += (exit_time - entry_time)

        position_size = equity * leverage

        if trade_type == 'buy':
            pnl = position_size * ((exit_price - entry_price) / entry_price)
        else:
            pnl = position_size * ((entry_price - exit_price) / entry_price)

        equity += pnl

        returns.append({
            "type": trade_type,
            "entry_time": entry_time,
            "exit_time": exit_time,
            "entry_price": entry_price,
            "exit_price": exit_price,
            "pnl": pnl,
            "return_pct": (pnl / position_size) * 100
        })
        wins += 1 if pnl > 0 else 0

        in_position = False
        i += 1

    win_rate = (wins / len(trades)) * 100 if trades else 0
    avg_hold_time = total_time / len(trades) if trades else pd.Timedelta(0)
    final_equity = equity

    return win_rate, avg_hold_time, returns, starting_equity, final_equity


def calculate_backtest_summary(df, trades, returns, final_equity):
    start_time = df.index[0]
    end_time = df.index[-1]
    duration = end_time - start_time
    returns_df = pd.DataFrame(returns)

    if len(returns_df) > 0:
        equity_curve = (1 + returns_df["return_pct"] / 100).cumprod()
        peak = equity_curve.cummax()
        drawdown = equity_curve - peak
        max_drawdown = drawdown.min()
    else:
        max_drawdown = 0

    buy_hold_return = ((df['Close'].iloc[-1] - df['Close'].iloc[0]) /
                       df['Close'].iloc[0]) * 100
    return {
        "duration": duration,
        "max_drawdown": max_drawdown,
        "buy_hold_return": buy_hold_return,
        "final_equity": final_equity
    }

print("\nRunning backtest...")
trades = signals(data)

win_rate, avg_hold_time, returns, starting_equity, final_equity = simulation(trades)

print("\n---------- BACKTEST RESULTS ----------")
print("Win Rate:", win_rate)
print("Avg Hold Time:", avg_hold_time)
print("Starting Equity:", starting_equity)
print("Final Equity:", final_equity)
print("Total Trades:", len(trades))
