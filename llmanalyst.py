import os
import json
from openai import AsyncOpenAI
from dotenv import load_dotenv
from typing import List, Dict
from analyzer import MarketMetrics

load_dotenv()

class LLMAnalyst:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "gpt-4o-mini" # Cost-effective and fast

    async def analyze_market_context(self, metrics_history: List[MarketMetrics]) -> str:
        """
        Sends the last 10 data points to the LLM for strategic analysis.
        """
        if len(metrics_history) < 5:
            return "Waiting for enough data..."

        # Prepare data summary (don't send raw objects, send text summary)
        recent_data = []
        for m in metrics_history[-10:]:
            recent_data.append({
                "time": m.timestamp,
                "imbalance": round(m.imbalance_score, 4),
                "spread_bps": round(m.spread_bps, 2),
                "signal": m.signal
            })

        prompt = f"""
        You are a quantitative trading analyst. 
        Analyze the following recent market microstructure data for BTCUSDT.
        
        Data Points (Newest last):
        {json.dumps(recent_data, indent=2)}
        
        Task:
        1. Identify if there is a persistent buy or sell pressure.
        2. Check if spreads are widening (indicating volatility).
        3. Provide a short 1-sentence strategic recommendation.
        
        Output Format: Just the commentary text.
        """

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.3 # Low temperature for factual analysis
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"LLM Error: {str(e)}"