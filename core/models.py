from datetime import datetime
from dataclasses import dataclass


@dataclass
class PriceBar:
    """Represents a single price bar (OHLCV data) for a trading symbol."""
    
    symbol: str
    time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    
    def __str__(self) -> str:
        return (
            f"PriceBar(symbol={self.symbol}, time={self.time}, "
            f"open={self.open}, high={self.high}, low={self.low}, "
            f"close={self.close}, volume={self.volume})"
        )
