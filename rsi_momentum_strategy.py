#!/usr/bin/env python3
"""
RSI-Based Momentum Trading Strategy

Strategy:
- Buy when RSI < 30 (oversold)
- Sell when RSI > 70 (overbought)
- Backtest using backtrader
- Data: yfinance (SPY, 2-year history)
"""

import yfinance as yf
import backtrader as bt
import matplotlib.pyplot as plt
import pandas as pd
import os

# Ensure output directory exists
os.makedirs("/home/maxlovinger/trading/output", exist_ok=True)

# Fetch data
class DataFetcher:
    @staticmethod
    def fetch_data(ticker="SPY", period="2y"):
        # Download data
        data = yf.download(ticker, period=period)
        # Reset index to make Date a column
        data.reset_index(inplace=True)
        # Ensure we have the required columns
        data = data[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
        # Rename columns to match backtrader expectations (case-sensitive)
        data.columns = ['date', 'open', 'high', 'low', 'close', 'volume']
        # Set date as index for backtrader
        data.set_index('date', inplace=True)
        return data

# RSI Strategy
class RSIStrategy(bt.Strategy):
    params = (
        ("rsi_period", 14),
        ("overbought", 70),
        ("oversold", 30),
    )

    def __init__(self):
        self.rsi = bt.indicators.RSI(period=self.p.rsi_period)

    def next(self):
        if not self.position:
            if self.rsi < self.p.oversold:
                self.buy()
        else:
            if self.rsi > self.p.overbought:
                self.sell()

# Backtest
class Backtest:
    @staticmethod
    def run_backtest(data):
        cerebro = bt.Cerebro()
        cerebro.addstrategy(RSIStrategy)
        
        # Convert DataFrame to backtrader format
        feed = bt.feeds.PandasData(dataname=data)
        cerebro.adddata(feed)
        
        # Set initial capital
        cerebro.broker.set_cash(10000.0)
        
        # Add analyzers for performance metrics
        cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
        cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
        cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
        
        # Run backtest
        print("Starting Portfolio Value: %.2f" % cerebro.broker.getvalue())
        results = cerebro.run()
        print("Final Portfolio Value: %.2f" % cerebro.broker.getvalue())
        
        # Get analyzer results
        strat = results[0]
        sharpe_ratio = strat.analyzers.sharpe.get_analysis()
        drawdown = strat.analyzers.drawdown.get_analysis()
        returns = strat.analyzers.returns.get_analysis()
        
        # Save plot
        cerebro.plot(style="candlestick", iplot=False)
        plt.savefig("/home/maxlovinger/trading/output/rsi_momentum_results.png")
        plt.close()
        
        return cerebro, {
            'sharpe': sharpe_ratio,
            'drawdown': drawdown,
            'returns': returns
        }

# Performance Metrics
class Metrics:
    @staticmethod
    def calculate_metrics(cerebro, analyzer_results):
        portfolio_value = cerebro.broker.getvalue()
        total_return = (portfolio_value / 10000 - 1) * 100
        
        sharpe_ratio = analyzer_results['sharpe'].get('sharperatio', 0)
        max_drawdown = analyzer_results['drawdown'].get('max', {}).get('drawdown', 0)
        
        return {
            "final_value": portfolio_value,
            "total_return": total_return,
            "sharpe_ratio": sharpe_ratio,
            "max_drawdown": max_drawdown
        }

# Main
if __name__ == "__main__":
    print("Fetching data...")
    data = DataFetcher.fetch_data()
    print(f"Data shape: {data.shape}")
    print(f"Data columns: {data.columns.tolist()}")
    
    print("Running backtest...")
    cerebro, analyzer_results = Backtest.run_backtest(data)
    
    print("Calculating metrics...")
    metrics = Metrics.calculate_metrics(cerebro, analyzer_results)
    
    print("\n--- Results ---")
    print(f"Final Portfolio Value: ${metrics['final_value']:.2f}")
    print(f"Total Return: {metrics['total_return']:.2f}%")
    print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
    print(f"Max Drawdown: {metrics['max_drawdown']:.2f}%")
    
    # Save results to log
    log_path = "/home/maxlovinger/trading/strategy_log.md"
    with open(log_path, "a") as f:
        f.write("## RSI Momentum Strategy\n")
        f.write(f"- **Source**: [AutoTradingCode](https://autotradingcode.com/article/momentum-trading-strategy-an-algorithmic-approach)\n")
        f.write(f"- **Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}\n")
        f.write(f"- **Final Value**: ${metrics['final_value']:.2f}\n")
        f.write(f"- **Total Return**: {metrics['total_return']:.2f}%\n")
        f.write(f"- **Sharpe Ratio**: {metrics['sharpe_ratio']:.2f}\n")
        f.write(f"- **Max Drawdown**: {metrics['max_drawdown']:.2f}%\n")
        f.write("\n")
    
    print(f"Results saved to {log_path}")