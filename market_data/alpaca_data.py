# market_data/alpaca_data.py
import os
import json
import websocket
from datetime import datetime
from dotenv import load_dotenv

from core.models import PriceBar

load_dotenv()

# Get API credentials from environment variables
api_key = os.getenv('ALPACA_PAPER_API_KEY')
api_secret = os.getenv('ALPACA_PAPER_SECRET_KEY')

if not api_key or not api_secret:
    raise ValueError(
        "Missing API credentials. Please set ALPACA_PAPER_API_KEY and ALPACA_PAPER_SECRET_KEY in your .env file"
    )

# 15 well-known, well-traded stocks
STOCKS = [
    "AAPL",   # Apple
    "MSFT",   # Microsoft
    "GOOGL",  # Google
    "AMZN",   # Amazon
    "TSLA",   # Tesla
    "META",   # Meta (Facebook)
    "NVDA",   # NVIDIA
    "JPM",    # JPMorgan Chase
    "V",      # Visa
    "JNJ",    # Johnson & Johnson
    "WMT",    # Walmart
    "PG",     # Procter & Gamble
    "MA",     # Mastercard
    "DIS",    # Disney
    "BAC",    # Bank of America
]

# Market data WebSocket endpoint (same for paper and live)
MARKET_DATA_WS_URL = "wss://stream.data.alpaca.markets/v2/iex"


def on_message(ws, message):
    """Handle incoming WebSocket messages."""
    try:
        data = json.loads(message)
        
        # Handle different message types
        if isinstance(data, list):
            # Multiple updates in one message
            for update in data:
                process_market_data(update)
        else:
            # Single update
            process_market_data(data)
            
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
    except Exception as e:
        print(f"Error processing message: {e}")


def parse_timestamp(timestamp):
    """Convert Alpaca timestamp to datetime object."""
    if isinstance(timestamp, str):
        try:
            # Alpaca timestamps are in nanoseconds, convert to datetime
            ts_ns = int(timestamp)
            return datetime.fromtimestamp(ts_ns / 1_000_000_000)
        except (ValueError, TypeError):
            return datetime.now()
    elif isinstance(timestamp, (int, float)):
        try:
            # Handle both nanoseconds and seconds
            if timestamp > 1e12:  # Likely nanoseconds
                return datetime.fromtimestamp(timestamp / 1_000_000_000)
            else:  # Likely seconds
                return datetime.fromtimestamp(timestamp)
        except (ValueError, TypeError):
            return datetime.now()
    else:
        return datetime.now()


def process_market_data(data):
    """Process market data and create PriceBar objects for bar updates."""
    # Only process bar updates (OHLCV data) as PriceBar objects
    # Trades and quotes don't have full OHLCV data, so we skip them
    if data.get("T") == "b":  # Bar message type
        symbol = data.get("S", "UNKNOWN")
        open_price = float(data.get("o", 0))
        high_price = float(data.get("h", 0))
        low_price = float(data.get("l", 0))
        close_price = float(data.get("c", 0))
        volume = int(data.get("v", 0))
        timestamp = data.get("t", "")
        
        # Parse timestamp to datetime
        dt = parse_timestamp(timestamp)
        
        # Create PriceBar object
        price_bar = PriceBar(
            symbol=symbol,
            time=dt,
            open=open_price,
            high=high_price,
            low=low_price,
            close=close_price,
            volume=volume
        )
        
        # Print the PriceBar (this is how market_data layer passes data to strategy layer)
        print(price_bar)


def on_error(ws, error):
    """Handle WebSocket errors."""
    print(f"WebSocket error: {error}")


def on_close(ws, close_status_code, close_msg):
    """Handle WebSocket close."""
    print("WebSocket connection closed")
    if close_status_code:
        print(f"Close status code: {close_status_code}")
    if close_msg:
        print(f"Close message: {close_msg}")


def on_open(ws):
    """Handle WebSocket open - authenticate and subscribe."""
    print("WebSocket connection opened")
    
    # Authenticate
    auth_message = {
        "action": "auth",
        "key": api_key,
        "secret": api_secret
    }
    ws.send(json.dumps(auth_message))
    print("Authentication sent...")


def on_auth_response(ws, message):
    """Handle authentication response."""
    try:
        data = json.loads(message)
        if isinstance(data, list):
            for msg in data:
                if msg.get("T") == "success" and msg.get("msg") == "authenticated":
                    print("✓ Authentication successful!")
                    # Subscribe to bars for all stocks (bars contain OHLCV data for PriceBar)
                    subscribe_message = {
                        "action": "subscribe",
                        "bars": STOCKS
                    }
                    ws.send(json.dumps(subscribe_message))
                    print(f"Subscribed to {len(STOCKS)} stocks: {', '.join(STOCKS)}")
                    print("Waiting for market data updates...\n")
                    return
    except Exception as e:
        print(f"Error processing auth response: {e}")


def main():
    """Start the market data stream."""
    print(f"Connecting to Alpaca market data stream...")
    print(f"Streaming data for {len(STOCKS)} stocks\n")
    
    # Create WebSocket connection
    ws = websocket.WebSocketApp(
        MARKET_DATA_WS_URL,
        on_message=on_message,
        on_error=on_error,
        on_close=on_close,
        on_open=on_open
    )
    
    # Override on_message to handle auth separately
    original_on_message = ws.on_message
    
    def enhanced_on_message(ws, message):
        try:
            data = json.loads(message)
            # Check if this is an auth response
            if isinstance(data, list):
                for msg in data:
                    if msg.get("T") == "success" and msg.get("msg") == "authenticated":
                        on_auth_response(ws, message)
                        return
            elif isinstance(data, dict) and data.get("T") == "success" and data.get("msg") == "authenticated":
                on_auth_response(ws, message)
                return
        except:
            pass
        # Otherwise, process as regular market data
        original_on_message(ws, message)
    
    ws.on_message = enhanced_on_message
    
    # Run forever
    ws.run_forever()


if __name__ == "__main__":
    main()
