from dataclasses import dataclass

@dataclass
class Config:
    # Market Data
    SYMBOL: str = "btcusdt"
    STREAM_URL: str = f"wss://stream.binance.com:9443/ws/"
    STREAM_PATH: str = "@depth20@100ms"  
    
    # Analysis Settings
    IMBALANCE_THRESHOLD: float = 0.6  
    SPREAD_WARNING_BPS: int = 10      
    # Logging
    LOG_FILE: str = "signals.csv"

config = Config()