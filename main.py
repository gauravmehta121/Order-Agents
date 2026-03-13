import asyncio
import csv
import os
from rich.console import Console
from rich.live import Live
from rich.table import Table
from config import config
from agent import OrderBookAgent
from analyzer import MarketMetrics

console = Console()
LOG_FILE = config.LOG_FILE

# Initialize CSV
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'mid_price', 'spread_bps', 'imbalance_score', 'signal'])

def generate_table(metrics: MarketMetrics) -> Table:
    table = Table(title="Order Book Live Feed")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="magenta")
    
    table.add_row("Symbol", config.SYMBOL.upper())
    table.add_row("Mid Price", f"${metrics.mid_price:.2f}")
    table.add_row("Spread (BPS)", f"{metrics.spread_bps:.2f}")
    table.add_row("Bid Vol", f"{metrics.bid_volume:.2f}")
    table.add_row("Ask Vol", f"{metrics.ask_volume:.2f}")
    
    # Color code imbalance
    imp_color = "green" if metrics.imbalance_score > 0 else "red"
    table.add_row("Imbalance", f"{metrics.imbalance_score:.4f}", style=imp_color)
    
    # Signal Highlight
    sig_style = "bold white on green" if "BUY" in metrics.signal else ("bold white on red" if "SELL" in metrics.signal else "white")
    table.add_row("Signal", metrics.signal, style=sig_style)
    
    return table

def log_to_csv(metrics: MarketMetrics):
    with open(LOG_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            metrics.timestamp, 
            metrics.mid_price, 
            metrics.spread_bps, 
            metrics.imbalance_score, 
            metrics.signal
        ])

async def main():
    def on_metric_update(metrics: MarketMetrics):
        log_to_csv(metrics)
        # Update Rich Live Table
        live.update(generate_table(metrics))
        
        # Console Alert for significant signals
        if "STRONG" in metrics.signal:
            console.bell() # Beep
            console.print(f"[bold blink red]ALERT: {metrics.signal}[/bold blink red]")

    agent = OrderBookAgent(callback=on_metric_update)
    
    # Start Rich Live Display
    with Live(generate_table(MarketMetrics(0,0,0,0,0,0,0,0,0, "INIT")), refresh_per_second=4) as live:
        await agent.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Agent stopped by user.[/bold yellow]")