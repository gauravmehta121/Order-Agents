import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass

@dataclass
class MarketMetrics:
    timestamp: int
    bid_price: float
    ask_price: float
    spread: float
    spread_bps: float
    mid_price: float
    bid_volume: float
    ask_volume: float
    imbalance_score: float  # -1 (Strong Sell) to 1 (Strong Buy)
    signal: str

class OrderBookAnalyzer:
    def __init__(self, imbalance_threshold: float, spread_warning_bps: int):
        self.imbalance_threshold = imbalance_threshold
        self.spread_warning_bps = spread_warning_bps

    def process_orderbook(self, bids: List[List], asks: List[List], timestamp: int) -> MarketMetrics:
        """
        Calculate metrics from raw order book data.
        bids/asks format: [[price, quantity], ...]
        """
        if not bids or not asks:
            return None

        # Convert to numpy for faster calculation
        bids_np = np.array(bids, dtype=float)
        asks_np = np.array(asks, dtype=float)

        best_bid = bids_np[0, 0]
        best_ask = asks_np[0, 0]
        
        # 1. Spread Calculation
        spread = best_ask - best_bid
        mid_price = (best_bid + best_ask) / 2
        spread_bps = (spread / mid_price) * 10000

        # 2. Volume Analysis (Top 20 levels)
        total_bid_vol = np.sum(bids_np[:, 1])
        total_ask_vol = np.sum(asks_np[:, 1])

        # 3. Order Flow Imbalance (OFI)
        # Formula: (BidVol - AskVol) / (BidVol + AskVol)
        # Range: -1 (All Ask) to +1 (All Bid)
        total_vol = total_bid_vol + total_ask_vol
        imbalance_score = (total_bid_vol - total_ask_vol) / total_vol if total_vol > 0 else 0

        # 4. Signal Generation
        signal = "NEUTRAL"
        if imbalance_score > self.imbalance_threshold:
            signal = "STRONG_BUY_PRESSURE"
        elif imbalance_score < -self.imbalance_threshold:
            signal = "STRONG_SELL_PRESSURE"
        
        if spread_bps > self.spread_warning_bps:
            signal += " | WIDE_SPREAD"

        return MarketMetrics(
            timestamp=timestamp,
            bid_price=best_bid,
            ask_price=best_ask,
            spread=spread,
            spread_bps=spread_bps,
            mid_price=mid_price,
            bid_volume=total_bid_vol,
            ask_volume=total_ask_vol,
            imbalance_score=imbalance_score,
            signal=signal
        )