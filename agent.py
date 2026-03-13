import asyncio
import websockets
import json
import time
from typing import Callable
from config import config
from analyzer import OrderBookAnalyzer, MarketMetrics
from rich.console import Console
from rich.table import Table
from rich.live import Live
import csv
from llmanalyst import LLMAnalyst
import asyncio

console = Console()

class OrderBookAgent:
    def __init__(self, callback: Callable[[MarketMetrics], None]):
        self.uri = f"{config.STREAM_URL}{config.SYMBOL}{config.STREAM_PATH}"
        self.analyzer = OrderBookAnalyzer(
            config.IMBALANCE_THRESHOLD, 
            config.SPREAD_WARNING_BPS
        )
        self.callback = callback
        self.running = False
        self.metrics_history = []
        self.llm = LLMAnalyst()
        self.llm_commentary = "Waiting for analysis..."
        self.llm_task = None

    async def start(self):
        console.print(f"[bold blue]Connecting to {self.uri}...[/bold blue]")
        self.running = True
        self.llm_task = asyncio.create_task(self.llm_loop())

        
        while self.running:
            try:
                async with websockets.connect(self.uri, ping_interval=30) as ws:
                    console.print("[green]Connected![/green]")
                    while self.running:
                        message = await ws.recv()
                        data = json.loads(message)
                        self.process_update(data)
            except websockets.exceptions.ConnectionClosed:
                console.print("[yellow]Connection closed. Reconnecting...[/yellow]")
                await asyncio.sleep(5)
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
                await asyncio.sleep(5)

    async def llm_loop(self):
        """Runs independently every 30 seconds to query LLM"""
        while self.running:
            await asyncio.sleep(30) # Wait 30 seconds
            if len(self.metrics_history) > 5:
                console.print("[dim]Asking LLM for strategic analysis...[/dim]")
                commentary = await self.llm.analyze_market_context(self.metrics_history)
                self.llm_commentary = commentary
                console.print(f"[bold cyan]AI Insight: {commentary}[/bold cyan]")
                
                # Save to file for Dashboard to read
                with open('llm_insight.json', 'w') as f:
                    json.dump({"commentary": commentary, "time": time.time()}, f)

    def stop(self):
        self.running = False
        if self.llm_task:
            self.llm_task.cancel()

    def process_update(self, data: dict):
        """Parse WS message and run analysis"""
        # Binance depth stream structure
        bids = data.get('bids', [])
        asks = data.get('asks', [])
        timestamp = data.get('E', int(time.time() * 1000)) # Event time

        metrics = self.analyzer.process_orderbook(bids, asks, timestamp)
        
        if metrics:
            self.callback(metrics)
            self.metrics_history.append(metrics)
            # Keep only last 100 for memory management
            if len(self.metrics_history) > 100:
                self.metrics_history.pop(0)

    def stop(self):
        self.running = False