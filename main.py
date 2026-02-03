from datetime import datetime
from core.models import PriceBar

paper_endpoint = "https://paper-api.alpaca.markets/v2"

bar = PriceBar(
symbol="AAPL",
time=datetime.now(),
open=100,
high=105,
low=99,
close=104,
volume=100000,
)


print(bar)