import pandas as pd
import datetime

class TradingEngine:
    def __init__(self):
        self.is_running = False
        self.balance = 10000.0
        self.pnl = 0.0
        self.daily_goal = 500.0
        self.max_loss = -200.0
        self.positions = []  # List of active positions
        self.trade_log = []
        
    def start(self):
        self.is_running = True
        print("Bot Started")
        
    def stop(self):
        self.is_running = False
        print("Bot Stopped")
        
    def check_risk_management(self):
        """Checks if daily goal or max loss is hit."""
        if self.pnl >= self.daily_goal:
            self.stop()
            return "Daily Goal Hit! Bot Stopped."
        if self.pnl <= self.max_loss:
            self.stop()
            return "Max Loss Hit! Bot Stopped."
        return "Running"

    def calculate_indicators(self, df, fast_period=9, slow_period=21):
        """Calculates indicators for the strategy."""
        df['EMA_Fast'] = df['price'].ewm(span=fast_period, adjust=False).mean()
        df['EMA_Slow'] = df['price'].ewm(span=slow_period, adjust=False).mean()
        return df

    def check_strategy_signal(self, df):
        """Checks for Buy/Sell signals based on EMA Crossover."""
        if len(df) < 2:
            return None
            
        last_row = df.iloc[-1]
        prev_row = df.iloc[-2]
        
        # Crossover Logic
        crossover_up = (prev_row['EMA_Fast'] <= prev_row['EMA_Slow']) and (last_row['EMA_Fast'] > last_row['EMA_Slow'])
        crossover_down = (prev_row['EMA_Fast'] >= prev_row['EMA_Slow']) and (last_row['EMA_Fast'] < last_row['EMA_Slow'])
        
        if crossover_up:
            return "BUY"
        elif crossover_down:
            return "SELL"
        return None

    def place_trade(self, symbol, action, price, quantity=1):
        """Simulates placing a trade."""
        if not self.is_running and action != "MANUAL": 
            return "Bot is not running."
            
        trade = {
            "time": datetime.datetime.now(),
            "symbol": symbol,
            "action": action,
            "price": price,
            "quantity": quantity
        }
        self.positions.append(trade)
        
        # Simple PnL simulation (real PnL requires exit logic)
        # For demo: random small gain/loss if we were to close previous positions
        # This is just a placeholder for the log
        
        self.trade_log.append(trade)
        return f"Order Placed: {action} {symbol} @ {price:.2f}"

    def get_status(self):
        return {
            "is_running": self.is_running,
            "pnl": self.pnl,
            "balance": self.balance,
            "active_positions": len(self.positions)
        }
